"""Durable checkpoints and one local inference queue. A model call is an atomic step."""
import datetime, hashlib, json, os, secrets, threading, traceback
from copy import deepcopy as clone
from pathlib import Path
if __package__:
    from . import game
else:
    import game

def require(ok,reason):
    if not ok:raise ValueError(reason)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='milliseconds')
def encoded(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
def digest(x):return hashlib.sha256(encoded(x)).hexdigest()
def prefix(r,n,k=None):
    changes=[x for x in r['changes'] if x['at']<=n] if k is None else r['changes'][:k]
    return {'config':r['config'],'changes':changes,'events':r['events'][:n]}
def clean(s,length,name):
    require(isinstance(s,str) and 1<=len(s.strip())<=length and all(c.isprintable() or c=='　' for c in s.strip()),f'{name}须为 1 至 {length} 字的单行文字')
    return s.strip()
def apply(c,patch):
    c=clone(c)
    for k in ('news','rate','fund'):
        if k in patch:c[k]=patch[k]
    for a in c['agents']:a.update(patch.get('agents',{}).get(a['id'],{}))
    return c
def current(r,n=None):
    config=r['config']
    for x in r['changes']:
        if n is None or x['at']<=n:config=apply(config,x['patch'])
    return config
def scope(plan,n):
    if n>=len(plan) or plan[n]['stage']=='settle':return []
    stage=plan[n]['stage']
    allowed=['model','temperature','top_p']
    if n and (stage,plan[n]['round'])==(plan[n-1]['stage'],plan[n-1]['round']):return allowed
    allowed+=['news','rate','cash','value','demand','goal']
    if stage in ('voice','quote'):allowed+=['cost','capacity']
    if stage!='order':allowed+=['fund']
    return allowed
def intervention(r,patch,reason):
    require(type(patch) is dict and set(patch)<=set(('agents','news','rate','fund')),'只允许改变公开信息、税率、预算与指定角色参数')
    c=current(r);n=len(r['events']);keys=scope(game.plan(c),n)
    require(all(k in keys for k in patch if k!='agents'),'本阶段不能再改变该公共条件')
    changes=patch.get('agents',{})
    require(type(changes) is dict,'角色修改格式错误')
    roles={a['id']:a for a in c['agents']}
    for code,values in changes.items():
        require(code in roles and type(values) is dict,'未知角色或角色字段不完整')
        fields={'model','temperature','top_p','goal'}
        fields.update({'S':{'cost','capacity'},'B':{'cash','demand','value'}}.get(code[0],set()))
        require(set(values)<=fields.intersection(keys),'该角色或阶段不能修改这些条件')
    updated=apply(c,patch);game.validate(updated)
    require(c!=updated,'请至少修改一个条件')
    r['changes'].append(dict(at=n,time=now(),patch=clone(patch),reason=clean(reason,100,'干预说明')))
def summary(r,total=None):
    return {**{k:r[k] for k in ('id','name','phase','parent','root','cut','updated','version')},
            'protocol':r['config'].get('protocol','v7'),
            'count':len(r['events']),'total':len(game.plan(r['config'])) if total is None else total,'product':r['config']['product'],'rounds':r['config']['rounds']}
def next_task(r):
    c=current(r);p=game.plan(c);n=len(r['events'])
    if n==len(p):return c,None,None
    return c,p[n],game.task(c,r['events'])

def observation(r,i):
    """返回指定动作之前的观测。模型使用归档输入，接管和下一步仅重建规则视图。"""
    require(type(i) is int and 0<=i<=len(r['events']),'请指定已提交步骤或下一步')
    c=current(r,i)
    steps=game.plan(c)
    require(i<len(steps) and steps[i]['actor'],'该位置没有角色决策')
    event=r['events'][i] if i<len(r['events']) else None
    task=game.task(c,r['events'][:i])
    source=event['source'] if event else 'pending'
    if source=='model':
        require(event['call']['messages']==task['messages'],'当时的角色输入与重建记录不一致，请先复核档案')
        task['messages']=event['call']['messages']
    return dict(index=i, actor=steps[i]['actor'],source=source,version=r['version'],
                messages=task['messages'],fields=task['fields'])
def event_for(r,action,source,call=None,reason=''):
    c=current(r);ev=r['events'];entry=game.plan(c)[len(ev)]
    game.check(c,ev,action)
    title=game.describe(c,ev,action)
    out=dict(**entry,action=clone(action),summary=title,source=source,time=now())
    if call is not None:out['call']=call
    if reason:out['reason']=reason
    if entry['stage']=='settle':
        require(source=='engine','结算仅由环境执行')
        out['ledger']=game.settle(c,ev)
    return out
def common(a,b):
    require(a['root']==b['root'] and a['config']==b['config'],'请选择同一场景产生的分支')
    n=0
    for ea,eb in zip(a['events'],b['events']):
        if ea!=eb:break
        n+=1
    k=0
    for ca,cb in zip(a['changes'],b['changes']):
        if ca!=cb or ca['at']>n:break
        k+=1
    proof=digest(prefix(a,n,k))
    require(proof==digest(prefix(b,n,k)),'共同前缀校验未通过')
    return dict(count=n,changes=k,digest=proof)
def validate_parent(r,parent):
    n=r['cut'];k=r['inherited']
    return n<=min(len(parent['events']),len(r['events'])) and k<=min(len(r['changes']),len(parent['changes'])) and r['stamp']==digest(prefix(parent,n,k))==digest(prefix(r,n,k))
def document(r):
    return {'format':1,'sha256':digest(r),'session':r}
def decode(blob):
    require(blob['format']==1 and blob['sha256']==digest(blob['session']),'档案摘要不符')
    return blob['session']

class Studio:
    def __init__(self,directory,pool):
        self.root=Path(directory);self.root.mkdir(mode=0o700,parents=True,exist_ok=True)
        self.pool=pool;self.lock=threading.RLock();self.changed=threading.Condition(self.lock)
        self.running=None;self.stopping=False;self.serial=1;self.sessions={};self.warnings=[];self._plan_sizes={}
        for path in sorted(self.root.glob('*.json')):
            try:
                item=decode(json.loads(path.read_text(encoding='utf8')))
                require(path.stem==item['id'],'编号与文件不一致')
                game.validate(item['config']);game.validate(current(item))
                self.sessions[item['id']]=item
            except Exception:self.warnings.append(path.name+' 无法验证，保留原文件')
        for item in self.sessions.values():
            if item['parent'] and (item['parent'] not in self.sessions or not validate_parent(item,self.sessions[item['parent']])):
                self.warnings.append(item['name']+' 原分支不可核验')
            if item['phase'] in ('running','pausing'):
                item['phase']='paused';item['error']='上次推演中断，从最后完整动作恢复。'
                with self.lock:self.save(item)
    def save(self,r):
        x=clone(r);x['version']+=1;x['updated']=now()
        target=self.root/(x['id']+'.json')
        tmp=target.with_suffix('.tmp-'+secrets.token_hex(4))
        try:
            with tmp.open('xb') as f:
                f.write(encoded(document(x)));f.flush();os.fsync(f.fileno())
            tmp.replace(target)
        finally:
            if tmp.exists():tmp.unlink()
        self.sessions[x['id']]=x;self.serial+=1;self.changed.notify_all()
        return x
    def get(self,key):
        require(type(key) is str and key in self.sessions,'找不到该场推演')
        return self.sessions[key]
    def list(self):
        # The base config is immutable for each session ID. Interventions
        # are stored separately and never change rounds or role membership.
        rows=[]
        for r in sorted(self.sessions.values(),key=lambda r:r['updated'],reverse=True):
            key=r['id']
            if key not in self._plan_sizes:
                self._plan_sizes[key]=len(game.plan(r['config']))
            rows.append(summary(r,self._plan_sizes[key]))
        return rows
    def state(self,key=None):
        with self.lock:
            d=dict(sessions=self.list(),busy=self.running,serial=self.serial,warnings=self.warnings)
            if not key:return d
            r=self.get(key);c,s,t=next_task(r)
            d.update(session=r,current=c,plan=game.plan(c),next=s,task=t,allowed=scope(game.plan(c),len(r['events'])))
            if r['parent']:d['verified']=r['parent'] in self.sessions and validate_parent(r,self.sessions[r['parent']])
            return d
    def make(self,name,config):
        game.validate(config);key=secrets.token_hex(8)
        return dict(id=key,config=clone(config),name=clean(name,60,'场次名'),events=[],changes=[],created=now(),
               root=key,cut=0,stamp='',parent=None,inherited=0,phase='paused',error='',version=0,mode='',breaks=[])
    def command(self,op,d):
        with self.lock:
            require(not self.stopping,'服务正在关闭')
            if op=='create':
                c=d['config'];r=self.make(c['name'],c)
                return self.save(r)['id']
            r=clone(self.get(d['id']));key=r['id']
            if op=='pause':
                if r['phase']=='running':
                    r['phase']='pausing';self.save(r)
                return key
            require(r['phase'] not in ('running','pausing'),'先暂停，等待当前动作提交。')
            require(type(d.get('version')) is int and r['version']==d['version'],'状态已更新，请刷新当前场次')
            n=len(r['events']);c=current(r);p=game.plan(c)
            if op=='fork':
                cut=d['cut'];require(type(cut) is int and 0<=cut<=n and cut<len(p),'请选择可继续决策的历史位置')
                child=self.make(d['name'],r['config']);snapshot=prefix(r,cut)
                child.update(snapshot,parent=key,root=r['root'],cut=cut,inherited=len(snapshot['changes']),stamp=digest(snapshot))
                if d.get('patch'):intervention(child,d['patch'],d.get('reason'))
                return self.save(child)['id']
            require(n<len(p),'本局已完成，请从历史节点新建分支')
            r['error']='';r['phase']='paused'
            if op=='change':
                intervention(r,d['patch'],d.get('reason'))
            elif op=='manual':
                require(p[n]['actor'],'账本由系统计算')
                a=d['action'];require(type(a) is dict,'动作须为对象')
                r['events'].append(event_for(r,a,'human',reason=clean(d['reason'],100,'接管说明')))
            elif op=='start':
                require(self.running is None,'已有任务正在运行，请等待或暂停该任务')
                mode=d['mode'];breaks=d.get('breaks',[])
                require(mode in ['step','stage','round','auto'],'未知的推进方式')
                require(type(breaks) is list and all(s in ('voice','quote','press','policy','order','settle') for s in breaks),'未知暂停点')
                r.update(phase='running',mode=mode,breaks=breaks)
                self.save(r);self.running=key
                try:
                    self.worker=threading.Thread(target=self.drive,args=(key,n),daemon=True)
                    self.worker.start()
                except (RuntimeError,OSError) as exc:
                    # 启动失败发生在 drive 之外，释放占位并保留上一次完整动作。
                    self.running=None
                    self.worker=None
                    msg='无法启动推演线程，请检查系统资源后重试。'
                    updated={**self.get(key),'phase':'error','error':msg}
                    try:self.save(updated)
                    except OSError:
                        updated['error']=msg+' 错误状态未能写入磁盘。'
                        self.sessions[key]=updated;self.serial+=1;self.changed.notify_all()
                    raise ValueError(updated['error']) from exc
                return key
            else:raise ValueError('未知操作')
            self.save(r);return key
    def drive(self,key,start):
        try:
            while True:
                with self.lock:
                    r=self.get(key)
                    if r['phase']=='pausing' or self.stopping:
                        self.save({**r,'phase':'paused'});self.running=None;return
                # Capture a committed snapshot. Neither an in-flight response nor a partial action is visible.
                c,s,t=next_task(r);n=len(r['events'])
                if s['actor']:
                    actor=next(a for a in c['agents'] if a['id']==s['actor'])
                    call=self.pool.ask(actor,t,c['seed']*1000+n)
                    action=json.loads(call['raw'])
                    event=event_for(r,action,'model',call=call)
                else:event=event_for(r,{},'engine')
                with self.lock:
                    updated=clone(self.get(key));updated['events'].append(event)
                    p=game.plan(c);k=n+1;mode=updated['mode']
                    if k==len(p):updated['phase']='finished'
                    else:
                        boundary=p[k]['round']!=s['round'] or p[k]['stage']!=s['stage']
                        stop=(mode=='step' or (mode=='stage' and boundary) or (mode=='round' and p[k]['round']!=s['round']) or
                              (mode in ('auto','round') and boundary and p[k]['stage'] in updated['breaks']))
                        if stop or updated['phase']=='pausing' or self.stopping:updated['phase']='paused'
                    self.save(updated)
                    if updated['phase']!='running':self.running=None;return
        except Exception as e:
            with self.lock:
                self.running=None
                msg=str(e) if isinstance(e,(ValueError,RuntimeError)) else '内部错误 '+type(e).__name__
                if not isinstance(e,(ValueError,RuntimeError)):traceback.print_exc()
                updated={**self.get(key),'phase':'error','error':msg[:350]}
                try:self.save(updated)
                except OSError:
                    updated['error']='保存失败，请检查磁盘空间和权限。'
                    self.sessions[key]=updated;self.serial+=1;self.changed.notify_all()
    def close(self):
        with self.lock:
            self.stopping=True;self.changed.notify_all()
            worker=getattr(self,'worker',None)
            if worker is not None and worker.ident is None:worker=None
        if worker:worker.join(timeout=4)
        self.pool.close()
        if worker:worker.join()
