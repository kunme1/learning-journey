'use strict';
// No HTTP or model calls. Public demonstration data are read-only; visits are scoped to this tab.
const Workshop=(()=>{
  const {check,none,sum,same,plan,roles,current,cap,amount,settle,compare}=Market
  const now=()=>new Date().toISOString()
  const uid=()=>Array.from(crypto.getRandomValues(new Uint8Array(8)),n=>n.toString(16).padStart(2,'0')).join('')
  const sessions=new Map(publicRecords.sessions.map(s=>[s.id,s]))
  const examples=new Set(sessions.keys())
  const storage='multi-party-demo/2/'+location.pathname
  const models=[{id:'reserve',name:'保供策略'},{id:'margin',name:'节支策略'}]
  const model=m=>m==='margin'?'margin':'reserve'
  const label=m=>model(m)==='margin'?'节支策略':'保供策略'
  const strategy=(kind,m)=>({
    G:['发出协调声明。优先支持上轮缺口最大的买方，首轮按需求排序。','发出观望声明。本轮不拨付公共资金。'],
    M:['建议支持上轮缺口最大的买方，首轮按需求排序。','建议财政保留资金，本轮不拨付。'],
    S:['按成本加 6% 报整数价，全量供应。','按成本加 18% 报整数价，全量供应。'],
    B:['按含税单价从低到高买入，遵守需求、单家供量和预算上限。','按含税价从低到高，只购买补助前单位毛利为正的货物，不超过需求、供量和预算。']
  })[kind][model(m)==='margin'?1:0]
  let running=null,serial=1,warning=''
  const get=id=>{check(sessions.has(id),'找不到该场推演，私人场次仅存在原标签页。');return sessions.get(id)}
  const keys=(o,allowed)=>o&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).every(k=>allowed.includes(k))
  function line(v,n,desc,required=true,multi=false){
    check(typeof v==='string'&&(!required||v.trim())&&[...v].length<=n&&!/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/.test(v)&&(multi||!/[\r\n\t]/.test(v)),desc+'须为'+(required?' 1 至 ':'不超过 ')+n+' 字'+(multi?'':'单行')+'文本')
  }
  function number(v,a,b,key){
    check(Number.isInteger(v)&&v>=a&&v<=b,key+' 需为 '+a+'–'+b+' 的整数')
  }
  function validate(c){
    const ref=publicRecords.templates[0]
    check(keys(c,Object.keys(ref))&&(!('protocol' in c)||c.protocol==='v8'),'请选择由本系统导出的场景文件。')
    line(c.name,50,'场景名称');line(c.background,600,'背景',false,true);line(c.product,24,'商品名称');line(c.news,160,'公告',false,true)
    number(c.rate,0,100,'附加税率');number(c.seed,1,999999,'场景编号');number(c.fund,0,100,'共付额度');number(c.rounds,1,6,'推演轮数')
    check(Array.isArray(c.agents)&&c.agents.length>=3&&c.agents.length<=19,'角色数量需在 3–19 之间')
    for(let a of c.agents){
      check(keys(a,Object.keys(ref.agents[0]))&&['G','B','M','S'].includes(a.kind)&&typeof a.id==='string'&&['q3','q05','reserve','margin'].includes(a.model),'角色字段或策略无效。')
      line(a.name,22,'角色名称');line(a.goal,180,'角色目标',false,true)
      for(let [k,l,h] of [['cash',1,1000],['value',30,250],['demand',1,300],['cost',20,150],['capacity',1,1000]])number(a[k],l,h,a.id+' '+k)
      check(Number.isFinite(a.temperature)&&a.temperature>=0&&a.temperature<=1.5&&Number.isFinite(a.top_p)&&a.top_p>=.1&&a.top_p<=1,'档案采样参数错误。')
    }
    for(let [k,n] of Object.entries({G:4,B:6,M:4,S:5})){
      const arr=roles(c,k)
      check(arr.length<=n&&(k==='M'||arr.length)&&arr.every((a,i)=>a.id===k+i),'角色数量或编号错误。')
    }
    return c
  }
  function draft(c){
    c=structuredClone(validate(c))
    for(const a of c.agents)a.model=model(a.model)
    return c
  }
  function fields(c,t){
    const opts=[none,...(c.fund?roles(c,'B').map(b=>b.id):[])]
    const choice=(key,options)=>({key,options,type:'choice'})
    const integer=(key,min,max)=>({key,min,max,type:'int'})
    const text=key=>({key,min:1,max:32,type:'text'})
    switch(t.stage){
      case 'voice':return [choice('立场',['维持','协调','警示','观望']),text('声明')]
      case 'quote':return [integer('报价',20,250),integer('供量',0,c.agents.find(a=>a.id===t.actor).capacity)]
      case 'press':return [choice('建议',opts),text('标题')]
      case 'policy':return [choice('对象',opts),choice('依据',['缺口','资金','供给','财政'])]
      case 'order':return roles(c,'S').map(s=>integer('向'+s.id,0,300))
      default:return []
    }
  }
  function checkAction(c,t,a){
    const fs=fields(c,t)
    check(keys(a,fs.map(f=>f.key)),'该阶段不接受此操作。')
    for(let f of fs){
      const v=a[f.key]
      if(f.type==='int')number(v,f.min,f.max,f.key)
      if(f.type==='choice')check(f.options.includes(v),'请检查'+f.key+'。')
      if(f.type==='text'){line(v,f.max,f.key);check(!/["\\]/.test(v),'声明、标题不允许半角双引号或反斜线。')}
    }
  }
  function summarize(stage,a,l){
    switch(stage){
      case 'voice':return a.立场+' · '+a.声明
      case 'quote':return '每百单位报 '+a.报价+'，最多供 '+a.供量
      case 'press':return a.标题+' · 建议'+a.建议
      case 'policy':return (a.对象===none?none:'共付给 '+a.对象)+'，关注'+a.依据
      case 'order':return Object.keys(a).sort().filter(k=>a[k]).map(k=>k+' 订 '+a[k]).join('、')||'本轮不采购'
      case 'settle':return '到货 '+l.quantity.toFixed(2)+'，缺口 '+l.gap.toFixed(2)+'，财政实付 '+l.subsidy.toFixed(2)
    }
  }
  // Single-role information boundary. Decision functions only receive this projection.
  function visible(c,ev,t){
    const me=c.agents.find(a=>a.id===t.actor)
    const publicSteps=ev.filter(e=>e.round===t.round&&e.stage!==t.stage&&['voice','quote','press','policy'].includes(e.stage))
    const prior=ev.find(e=>e.ledger&&e.round===t.round-1)?.ledger
    const indicators=['G','M'].includes(me.kind)
    const buyers=indicators?roles(c,'B').map(b=>({id:b.id,demand:b.demand,prev:prior?.buyers.find(x=>x.id===b.id)?.gap})):[]
    const offers=publicSteps.filter(e=>e.stage==='quote').map(e=>({id:e.actor,price:amount(c,e.actor,e.action),available:e.action.供量}))
    const aid=publicSteps.find(e=>e.stage==='policy')?.action.对象
    const bill=cap(me.cash,aid===me.id?c.fund:0)
    const details=['第 '+t.round+' 轮 · '+c.product+' · '+me.id+' '+me.name,
      c.background,c.news?'公告　'+c.news:'',me.goal?'目标备注　'+me.goal:'',
      'S0 附加税率 '+c.rate+'%，每轮共付额度 '+c.fund+'，按含税账单的 20% 支出。',
      prior?'上轮合计到货 '+prior.quantity.toFixed(2)+'，缺口 '+prior.gap.toFixed(2)+'。':'',
      ...buyers.map(b=>b.id+' 需求 '+b.demand+(prior?'，上轮缺口 '+b.prev.toFixed(2):'')),
      ...publicSteps.map(e=>e.actor+'　'+e.summary)]
    if(me.kind==='S')details.push('每百单位成本 '+me.cost+'，可供量 '+me.capacity)
    if(me.kind==='B')details.push('需求 '+me.demand+'，百单位售价 '+me.value+'，现金 '+me.cash+'，可承受账单 '+bill.toFixed(2))
    if(prior){
      let own=[...prior.buyers,...prior.sellers].find(b=>b.id===me.id)
      if(own)details.push('上轮本方成交 '+own.quantity.toFixed(2)+'，利润 '+own.profit.toFixed(2))
    }
    return {me,buyers,offers,bill,fund:c.fund,stage:t.stage,messages:[
      {role:'system',content:'公开体验版 · '+label(me.model)+'。'+strategy(me.kind,me.model)+'背景、公告和目标供人工决策参考，自动策略仅读取数值。'},
      {role:'user',content:details.filter(Boolean).join('\n')}
    ]}
  }
  function decide({me,buyers,offers,bill,fund,stage}){
    const reserve=model(me.model)==='reserve'
    const focus=reserve&&fund&&buyers.length?buyers.toSorted((a,b)=>(b.prev??b.demand)-(a.prev??a.demand))[0].id:none
    switch(stage){
      case 'voice':return reserve?{立场:'协调',声明:'优先保障短缺企业的原料供应'}:{立场:'观望',声明:'先观察市场供给，控制公共支出'}
      case 'press':return {建议:focus,标题:focus===none?'本轮建议保留公共资金':'关注采购压力，建议定向共付'}
      case 'policy':return {对象:focus,依据:focus===none?'财政':'缺口'}
      case 'quote':return {报价:Math.round(me.cost*(reserve?1.06:1.18)),供量:me.capacity}
      case 'order':{
        let qty=me.demand,action={}
        for(const o of offers.toSorted((x,y)=>x.price-y.price)){
          const n=(!reserve&&o.price>=me.value/100)?0:Math.min(qty,o.available,Math.floor((bill+1e-9)/o.price))
          action['向'+o.id]=n;qty-=n;bill-=n*o.price
        }
        return action
      }
    }
  }
  function record(s,action,source,reason=''){
    const c=current(s),p=plan(c),t=p[s.events.length]
    check(t,'已达到设定轮数。')
    checkAction(c,t,action)
    const e={...t,source,action,time:now(),entry:uid()}
    if(source==='human'||source==='fixed'){line(reason,100,'操作说明');e.reason=reason.trim()}
    if(source==='rule')e.strategy=label(c.agents.find(a=>a.id===t.actor).model)
    if(t.stage==='settle')e.ledger=settle(c,s.events,t.round)
    e.summary=summarize(t.stage,action,e.ledger)
    s.events.push(e);s.error=''
    if(s.events.length===p.length)s.phase='finished'
  }
  function observation(s,i){
    const c=current(s,i),step=plan(c)[i],event=s.events[i]
    check(step?.actor,'此处没有角色输入。')
    const source=event?.source||'pending'
    const messages=event?.call?.messages||visible(c,s.events.slice(0,i),step).messages
    return {index:i,source,actor:step.actor,fields:fields(c,step),messages}
  }
  function scope(timeline,n){
    const t=timeline[n]
    if(!t?.actor)return []
    if(t.stage===timeline[n-1]?.stage)return ['model']
    return ['model','goal','news','rate','cash','demand','value',...(['quote','voice'].includes(t.stage)?['cost','capacity']:[]),...(t.stage==='order'?[]:['fund'])]
  }
  function change(s,patch,reason){
    line(reason,100,'干预说明')
    const before=current(s),at=s.events.length,fields=scope(plan(before),at)
    check(keys(patch,['agents','rate','news','fund'])&&Object.keys(patch).every(k=>k==='agents'||fields.includes(k)),'该阶段已锁定此参数。')
    const agents=patch.agents||{}
    check(keys(agents,before.agents.map(a=>a.id)),'指定的参与方不存在。')
    for(const [id,props] of Object.entries(agents)){
      const options=['goal','model',...({S:['cost','capacity'],B:['cash','demand','value']}[id[0]]||[])]
      check(keys(props,fields.filter(k=>options.includes(k))),'当前阶段或角色无法调整该参数。')
    }
    s.changes.push({at,patch,time:now(),reason:reason.trim(),entry:uid()})
    check(!same(before,validate(current(s))),'请至少修改一个条件。')
  }
  function make(config,name){
    validate(config);line(name,60,'场次名称')
    const id=uid()
    return {id,config,name:name.trim(),events:[],changes:[],created:now(),root:id,cut:0,parent:null,inherited:0,phase:'paused',error:'',version:0,mode:'',breaks:[]}
  }
  function fork(s,cut,name){
    check(Number.isInteger(cut)&&cut>=0&&cut<=s.events.length&&cut<plan(s.config).length,'请选择可以继续决策的位置。')
    const changes=s.changes.filter(x=>x.at<=cut)
    return {...make(s.config,name),changes,events:s.events.slice(0,cut),parent:s.id,cut,root:s.root,inherited:changes.length}
  }
  // Controlled replay of the already revealed actions. Never used to drive a baseline agent.
  function trial(s,{round,budget,aid,buyer,order}){
    const first=s.events.findIndex(e=>e.round===round&&e.stage==='policy')
    check(first>=0&&s.events.some(e=>e.round===round&&e.ledger),'请选择已结算的轮次。')
    check(!s.changes.some(x=>x.at>first&&x.at<s.events.findIndex(e=>e.round===round&&e.ledger)),'该轮裁决后还修改过参数，无法固定其他条件。')
    const child=fork(s,first,s.name.slice(0,38)+' · 第 '+round+' 轮试算')
    if(budget!==current(child).fund)change(child,{fund:budget},'固定其他市场参数，改动共付上限')
    check(roles(child.config,'B').some(b=>b.id===buyer),'请选择买方。')
    for(const e of s.events.slice(first)){
      if(e.ledger){record(child,{},'engine');break}
      let action=e.action
      if(e.stage==='policy')action={...e.action,对象:aid}
      if(e.stage==='order'&&e.actor===buyer)action=order
      record(child,action,'fixed',same(e.action,action)?'固定原场次已公开的动作':'试算指定动作，未重新推理')
    }
    return child
  }
  function persist(){
    try{
      sessionStorage.setItem(storage,JSON.stringify([...sessions.values()].filter(s=>!examples.has(s.id))))
    }catch{
      warning='浏览器未允许存储，或存储已满。请及时导出，新记录可能在刷新后消失。'
      if(typeof announce==='function')announce(warning)
    }
  }
  try{
    for(let s of JSON.parse(sessionStorage.getItem(storage)||'[]')){
      check(/^[a-f0-9]{16}$/.test(s.id)&&!sessions.has(s.id),'记录编号无效。')
      validate(s.config);validate(current(s))
      if(s.phase==='running')s.phase='paused'
      sessions.set(s.id,s)
    }
  }catch{warning='本标签页暂时无法恢复过往记录，公开示例仍然可用。'}
  function save(s){
    check(!examples.has(s.id),'公开示例只读。请从历史位置分支。')
    s.version++;s.updated=now();sessions.set(s.id,s)
    serial++;persist()
    return {id:s.id}
  }
  function state(id){
    const list=[...sessions.values()].sort((a,b)=>b.updated.localeCompare(a.updated)).map(s=>({
      id:s.id,name:s.name,phase:s.phase,parent:s.parent,root:s.root,cut:s.cut,updated:s.updated,version:s.version,
      protocol:s.config.protocol||'v7',count:s.events.length,total:plan(s.config).length,product:s.config.product,
      rounds:s.config.rounds,example:examples.has(s.id)
    }))
    const d={serial,busy:running,warnings:warning?[warning]:[],sessions:list}
    if(id){
      const r=get(id),c=current(r),steps=plan(c),n=r.events.length,next=steps[n]||null
      let task=next?.actor?observation(r,n):null
      Object.assign(d,{session:r,current:c,plan:steps,next,task,allowed:scope(steps,n)})
      if(r.parent){
        const p=get(r.parent)
        d.verified=same(p.config,r.config)&&same(p.events.slice(0,r.cut),r.events.slice(0,r.cut))&&same(p.changes.slice(0,r.inherited),r.changes.slice(0,r.inherited))
      }
    }
    return d
  }
  let timer=null
  function pulse(){
    if(!running)return
    const r=structuredClone(get(running))
    try{
      const c=current(r),p=plan(c),t=p[r.events.length]
      if(t.actor)record(r,decide(visible(c,r.events,t)),'rule')
      else record(r,{},'engine')
      const next=p[r.events.length]
      if(next){
        const boundary=next.stage!==t.stage||next.round!==t.round
        if(r.mode==='step'||r.mode==='stage'&&boundary||r.mode==='round'&&t.round!==next.round||['auto','round'].includes(r.mode)&&boundary&&r.breaks.includes(next.stage))r.phase='paused'
      }
    }catch(e){r.phase='error';r.error=e.message}
    save(r)
    if(r.phase!=='running')running=null
    else timer=setTimeout(pulse,620)
    refresh().catch(fail)
  }
  function command(op,body){
    if(op==='create'){const c=draft(body.config);return save(make(c,c.name))}
    if(op==='validate'){validate(body.config);return {ok:true}}
    if(op==='clear'){
      check(!running,'请先暂停推演。')
      for(const id of sessions.keys())if(!examples.has(id))sessions.delete(id)
      warning='';persist();return {ok:true}
    }
    const s=structuredClone(get(body.id))
    if(op==='pause'){
      if(running===s.id){
        clearTimeout(timer);running=null;s.phase='paused';return save(s)
      }
      return {id:s.id}
    }
    check(s.version===body.version&&s.phase!=='running','场次已更新，请先暂停并刷新。')
    if(op==='trial')return save(trial(s,body))
    if(op==='fork'){
      const child=fork(s,body.cut,body.name)
      if(body.patch&&Object.keys(body.patch).length)change(child,body.patch,body.reason)
      return save(child)
    }
    check(s.phase!=='finished','已结束。请从历史节点分支。')
    s.phase='paused';s.error=''
    if(op==='change')change(s,body.patch,body.reason)
    else if(op==='manual'){
      check(plan(s.config)[s.events.length]?.actor,'结算只能由系统执行。')
      record(s,body.action,'human',body.reason)
    }else if(op==='start'){
      check(!running,'另一个场次正在运行。')
      check(['step','stage','round','auto'].includes(body.mode),'请选择推进模式。')
      running=s.id;s.phase='running';s.mode=body.mode;s.breaks=body.breaks
      timer=setTimeout(pulse,180)
    }else throw Error('未识别的操作。')
    return save(s)
  }
  async function api(path,body){
    if(body)return command(path,structuredClone(body))
    const [op,query]=path.split('?'),args=new URLSearchParams(query),id=args.get('id')
    if(op==='hello')return structuredClone({models,templates:publicRecords.templates})
    if(op==='state')return structuredClone(state(id))
    if(op==='compare')return structuredClone(compare(get(id),get(args.get('other'))))
    if(op==='observation')return structuredClone(observation(get(id),Number(args.get('index'))))
    throw Error('无法读取此内容。')
  }
  return {api,draft,trial,model,label,strategy,visible,decide,fields}
})()

