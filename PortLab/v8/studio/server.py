"""Loopback-only, single operator, with revision notifications for live views."""
import argparse,json,os,signal,threading,webbrowser,urllib.request,time,sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs
from pathlib import Path
if __package__:
    from .studio import Studio,encoded,document,common,require,digest,observation
    from .scenarios import templates
    from . import inference,game,counter,audit
else:
    from studio import Studio,encoded,document,common,require,digest,observation
    from scenarios import templates
    import inference,game,counter,audit
import base64,hashlib,re
HERE=Path(__file__).resolve().parent
EXAMPLES=HERE/'examples'
RESEARCH=HERE.parent/'research'
PAGES={'/research','/research/','/research/index.html'}

EVAL=HERE.parents[1]/'web'/'evaluation'
EVAL_TYPES={'index.html':'text/html','style.css':'text/css',**dict.fromkeys(('core.js','route.js','market.js','system.js','dataset.js'),'text/javascript')}

# A finite list of projection assets. No arbitrary filesystem paths.
REPORTS={'/evaluation/'+key:('evaluation/'+key,mime) for key,mime in EVAL_TYPES.items()}
REPORTS['/evaluation/']=REPORTS['/evaluation/index.html']
for f in ('evidence/index.html','evidence/evidence.js','evidence/evidence.css','evidence/dataset.js',
          'deviation/index.html','deviation/engine.js','deviation/style.css','deviation/page.js',
          'port.js','port.css','index.html'):
    REPORTS['/'+f if f!='index.html' else '/trial.html']=(f,{'html':'text/html','js':'text/javascript','css':'text/css'}[f.split('.')[-1]])

def local_asset(name):
    raw=(EVAL.parent/name).read_bytes()
    if name.endswith('dataset.js') or name.endswith('.css'):
        return raw
    # All three reports link to the running model-backed local studio.
    s=raw.decode('utf-8').replace('../studio/mark.svg','/mark.svg').replace('../studio/index.html','/')
    s=s.replace('../index.html','/trial.html').replace('../research/index.html','/research')
    if name=='index.html':
        s=s.replace('studio/index.html','/').replace('studio/mark.svg','/mark.svg').replace('./index.html','/trial.html').replace('research/index.html','/research')
    return s.encode()

def review_lineage(st,key,version):
    # Capture the exact saved revision under the lock, then replay off-lock.
    with st.lock:
        require(st.get(key)['version']==version,'场次已更新，请重新核验')
        snapshots=[];seen=set();current=key
        while current is not None:
            require(current not in seen and re.fullmatch('[a-f0-9]{16}',current),'父子关系无效')
            seen.add(current)
            r=st.get(current)
            data=(st.root/(current+'.json')).read_bytes()
            snapshots.append((data,r))
            current=r['parent']
    docs=[]
    for data,item in snapshots:
        doc=json.loads(data)
        require(encoded(doc['session'])==encoded(item),'磁盘归档与工作台已加载的版本不一致')
        docs.append(doc)
    try:
        report=audit.verify(docs)
    except (RuntimeError,StopIteration,AssertionError) as exc:
        raise ValueError('无法重放，请检查归档') from exc
    return dict(version=version,records=report['records'],totals=report['totals'])

def inline_hashes(page):
    """为固定研究报告的内联脚本生成内容摘要，保留原文及其首尾空白。"""
    html=page.decode('utf-8').replace('\r\n','\n').replace('\r','\n')
    tags=re.findall(r'<script\b[^>]*>(.*?)</script\s*>',html,re.S|re.I)
    return ' '.join("'sha256-"+base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()+"'"
                    for body in tags if body.strip())
def check_shape(c):
    game.validate(c)
    ref=templates()[0]
    require(set(c)-{'protocol'}==set(ref)-{'protocol'} and
            all(set(a)==set(ref['agents'][0]) for a in c['agents']),'请使用本工作台的场景配置字段')
def seed_examples(where):
    for src in sorted(EXAMPLES.glob('*.json')):
        dst=where/src.name
        if not dst.exists():
            tmp=where/(src.stem+'.seed')
            tmp.write_bytes(src.read_bytes())
            tmp.replace(dst)

MEDIA={'index.html':'text/html','app.js':'text/javascript','arena.js':'text/javascript',
       'app.css':'text/css','arena.css':'text/css','mark.svg':'image/svg+xml',
       'counter.css':'text/css','counter.js':'text/javascript'}
class Site(ThreadingHTTPServer):
    daemon_threads=True
    allow_reuse_address=True
    def __init__(self,port,studio):
        super().__init__(('127.0.0.1',port),Handler)
        self.studio=studio;self.example_ids={p.stem for p in EXAMPLES.glob('*.json')}
        self.host='127.0.0.1:'+str(self.server_port)
        self.url='http://'+self.host

class Handler(BaseHTTPRequestHandler):
    server_version="TradeStudio/8"
    def log_message(self,*args):pass
    def headers_out(self,code,kind,hashes=''):
        self.send_response(code);self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',f"default-src 'self'; script-src 'self' {hashes}; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
    def reply(self,body,code=200,kind='application/json',hashes=''):
        data=body if isinstance(body,bytes) else encoded(body)
        self.headers_out(code,kind,hashes);self.send_header('Content-Length',str(len(data)))
        self.end_headers();self.wfile.write(data)
    def changes(self):
        st=self.server.studio;revision=-1
        self.headers_out(200,'text/event-stream');self.end_headers()
        while True:
            with st.lock:
                st.changed.wait_for(lambda:st.serial!=revision or st.stopping,timeout=10)
                if st.stopping:return
                msg=': ping\n\n' if st.serial==revision else f'data: {st.serial}\n\n'
                revision=st.serial
            self.wfile.write(msg.encode());self.wfile.flush()
    def dispatch(self,post=False):
        if (self.headers.get('Host')!=self.server.host or self.headers.get('Origin',self.server.url)!=self.server.url
                or self.headers.get('Sec-Fetch-Site','none') not in ('none','same-origin')):
            return self.reply({'error':'只接受本机工作台的请求。'},403)
        u=urlsplit(self.path);path=u.path;args=parse_qs(u.query)
        st=self.server.studio
        if post:
            if self.headers.get('X-Studio')!='v8' or self.headers.get_content_type()!='application/json':
                return self.reply({'error':'请求须从工作台发起。'},403)
            length=int(self.headers.get('Content-Length','0'))
            require(0<length<=131072,'请求大小超出限制')
            body=json.loads(self.rfile.read(length),parse_constant=lambda x:None)
            require(type(body) is dict,'请求数据格式错误')
            if path in ('/api/create','/api/validate'):
                check_shape(body['config'])
                if path=='/api/validate':return self.reply({'ok':True})
            if path in ('/api/create','/api/change','/api/manual','/api/start','/api/pause','/api/fork'):
                key=st.command(path[5:],body)
                return self.reply({'id':key})
        else:
            if path in REPORTS:
                name,mime=REPORTS[path]
                data=local_asset(name)
                return self.reply(data,kind=mime,hashes=inline_hashes(data) if mime=='text/html' else '')
            if path in PAGES:
                report=RESEARCH/'index.html'
                if not report.is_file():
                    return self.reply('<meta charset="utf-8"><h2>缺少研究对照页面</h2><p>请核对 v8/research/index.html。</p><a href="/">返回工作台</a>'.encode(),404,'text/html')
                page=report.read_bytes()
                return self.reply(page,kind='text/html',hashes=inline_hashes(page))
            if path in ('/research/app.css','/research/app.js'):
                name=path.rsplit('/',1)[-1]
                if (RESEARCH/name).is_file():
                    return self.reply((RESEARCH/name).read_bytes(),kind=MEDIA[name])
            asset=path[1:] if path!='/' else 'index.html'
            if asset in MEDIA:return self.reply((HERE/'web'/asset).read_bytes(),kind=MEDIA[asset])
            if path=='/api/hello':
                return self.reply(dict(service='trade-studio-8',location=digest(str(st.root.resolve())),models=inference.catalog(),templates=templates()))
            if path=='/api/updates':return self.changes()
            key=args.get('id',[None])[0]
            if path=='/api/review':
                return self.reply(review_lineage(st,key,int(args['version'][0])))
            if path=='/api/observation':
                with st.lock:
                    r=st.get(key)
                    require(r['version']==int(args['version'][0]),'场次已更新，请刷新角色输入')
                    result=observation(r,int(args['index'][0]))
                return self.reply(result)
            if path=='/api/state':
                state=st.state(key)
                for entry in state['sessions']:entry['example']=entry['id'] in self.server.example_ids
                return self.reply(state)
            if path=='/api/compare':
                with st.lock:
                    a=st.get(key);b=st.get(args.get('other',[None])[0])
                    require(a['id']!=b['id'],'请指定不同的场次')
                    out=dict(common=common(a,b),a=a,b=b)
                out['diagnosis']=counter.diagnose(a,b,out['common'])
                return self.reply(out)
            if path=='/api/export':
                with st.lock:r=st.get(key)
                return self.reply(document(r))
        self.reply({'error':'地址不存在'},404)
    def handle_api(self,post):
        self.connection.settimeout(20)
        try:self.dispatch(post)
        except (BrokenPipeError,ConnectionResetError,TimeoutError):pass
        except (TypeError,KeyError,IndexError,RecursionError,AttributeError,OverflowError):self.reply({'error':'请检查场景结构与字段类型。'},400)
        except ValueError as e:self.reply({'error':str(e)[:400]},400)
        except OSError:self.reply({'error':'读写失败，请检查本地文件及目录。'},500)
    def do_GET(self):self.handle_api(False)
    def do_POST(self):self.handle_api(True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8742)
    parser.add_argument('--data',type=Path,default=HERE/'local')
    parser.add_argument('--no-browser',action='store_true')
    a=parser.parse_args();os.umask(0o077)
    if a.port:
        url='http://127.0.0.1:'+str(a.port)
        try:
            http=urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with http.open(url+'/api/hello',timeout=1) as f:
                info=json.loads(f.read(65536))
                if info.get('service')=='trade-studio-8' and info.get('location')==digest(str(a.data.resolve())):
                    print('本地推演工作台已运行',url,flush=True)
                    if not a.no_browser:webbrowser.open(url)
                    return
        except (OSError,ValueError,AttributeError):pass
    # Lock each data directory across instances, including launches on another port.
    a.data.mkdir(exist_ok=True,parents=True)
    guard=(a.data/'.studio.lock').open('a+b')
    if os.name=='posix':
        import fcntl
        try:fcntl.flock(guard.fileno(),fcntl.LOCK_NB|fcntl.LOCK_EX)
        except BlockingIOError:sys.exit('同一档案目录已由另一个进程使用。')
    seed_examples(a.data)
    st=Studio(a.data,inference.Pool())
    try:site=Site(a.port,st)
    except OSError as e:
        if e.errno not in (48,98,10048):raise
        site=Site(0,st)
    print('多智能体博弈推演室',site.url,flush=True)
    print('仅本机访问。按 Control+C 停止，新局自动保存在',a.data,flush=True)
    def stop(*unused):
        threading.Thread(target=site.shutdown,daemon=True).start()
    signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
    if not a.no_browser:threading.Timer(.35,lambda:webbrowser.open(site.url)).start()
    try:site.serve_forever(poll_interval=.2)
    finally:site.server_close();st.close();guard.close()
if __name__=='__main__':main()
