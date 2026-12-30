'use strict';
const $=id=>document.getElementById(id), el=(q,host=document)=>host.querySelector(q)
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const clone=x=>structuredClone(x),fmt=(x,p=2)=>Number(x).toFixed(p),signed=x=>(x>0?'+':'')+fmt(x)
const stages={voice:'政府表态',quote:'供方报价',press:'媒体建议',policy:'共付裁决',order:'密封下单',settle:'市场结算'}
const kinds={G:'政府机构',S:'供应商',M:'媒体',B:'采购商'},max={G:4,S:5,M:4,B:6}
const phase={running:'进行中',pausing:'暂停中',paused:'已暂停',finished:'已结算',error:'待处理'}
const fieldName={news:'公开消息',fund:'共付预算',rate:'S0 附加税率',temperature:'温度',top_p:'Top P',goal:'目标',model:'决策策略',cash:'自有现金',value:'百单位售价',demand:'采购目标',cost:'百单位成本',capacity:'供货上限'}
const limits={fund:[0,100],rate:[0,100],temperature:[0,1.5,.05],top_p:[.1,1,.05],cash:[1,1000],value:[30,250],demand:[1,300],cost:[20,150],capacity:[1,1000]}
let info,D={sessions:[]},view='home',key='',last='',draft,selected='G0',editorTab=0,breaks=['policy'],stepMode='step',currentCut=null,editPatch=null,changeAgent='',manualEdit=null,filter='',serial=0,dialogSerial=0,toastId,chartRound=0,req=0,submitting=false
const main=$('main'),pop=$('pop')
const actor=(c,id)=>c.agents.find(a=>a.id===id),who=(c,id)=>actor(c,id)?.name||id||'市场结算'
const byId=id=>D.sessions.find(s=>s.id===id)
const modelName=id=>({q3:'Qwen3-4B',q05:'Qwen2.5-0.5B',reserve:'保供策略',margin:'节支策略'})[id]||'保供策略'
const labelAt=(r,a,n)=>byId(r.id)?.example||r.events.slice(n).find(e=>e.actor===a.id)?.call?modelName(a.model):Workshop.label(a.model)
const originLabel=r=>byId(r.id)?.example?'Qwen 实录':r.events.some(e=>e.source==='fixed')?'固定动作试算':'浏览器推演'
const button=(op,text,style='',val='',disabled=false)=>`<button class="${style}" data-act="${op}" data-v="${esc(val)}" ${disabled?'disabled':''}>${esc(text)}</button>`
const tag=(v,style='')=>`<span class="tag ${style}">${esc(v)}</span>`
const status=s=>tag(s.phase==='paused'&&!s.count?'待开始':phase[s.phase],s.phase==='finished'?'slate':s.phase==='error'?'clay':s.phase==='running'?'live':'')
const note=v=>`<small>${esc(v)}</small>`
const opts=(xs,val)=>xs.map(([k,v])=>`<option value="${esc(k)}" ${String(val)===String(k)?'selected':''}>${esc(v)}</option>`).join('')
const select=(id,xs,val,cls='')=>`<select id="${id}" class="${cls}">${opts(xs,val)}</select>`
const text=(id,v='',max=50,extra='')=>`<input type="text" id="${id}" value="${esc(v)}" maxlength="${max}" ${extra}>`
const area=(id,v,max=180,lines=3)=>`<textarea rows="${lines}" maxlength="${max}" id="${id}">${esc(v)}</textarea>`
const num=(id,v,min,max,step=1)=>`<input type="number" inputmode="${step===1?'numeric':'decimal'}" id="${id}" min="${min}" max="${max}" step="${step}" value="${esc(v)}">`
const field=(name,body,help='',cls='')=>`<label class="${cls}"><span>${esc(name)}</span>${body}${help?note(help):''}</label>`
const pre=v=>`<pre>${esc(typeof v==='string'?v:JSON.stringify(v,null,2))}</pre>`
const kv=items=>`<div class="checklist">${items.map(([k,v])=>`<div><b>${esc(k)}</b><span>${esc(v)}</span></div>`).join('')}</div>`
const table=(cols,rows)=>`<div class="scroll"><table><thead><tr>${cols.map(v=>`<th>${esc(v)}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
const busy=r=>['running','pausing'].includes(r.phase)
function announce(msg){let t=$('toast');t.textContent=msg;t.classList.add('show');clearTimeout(toastId);toastId=setTimeout(()=>t.classList.remove('show'),4500)}
function fail(err){let t=$('bad');if(pop.open&&t){t.textContent=err.message;t.hidden=false;t.scrollIntoView({block:'nearest'})}else announce(err.message)}
function modal(title,body,foot='',big=false){
  dialogSerial++;pop.className=big?'big':''
  $('modal').innerHTML=`<div class="row popHead"><h2>${esc(title)}</h2>${button('close','×','icon')}</div><div class="popBody"><div class="error" id="bad" role="alert" hidden></div>${body}</div>${foot?`<div class="row popFoot">${foot}</div>`:''}`
  if(!pop.open)pop.showModal();pop.scrollTop=0;pop.style.width=''
}
function closePop(){if(pop.open)pop.close();dialogSerial++}
const api=Workshop.api
function download(name,data){
 const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}))
 let a=document.createElement('a');a.href=url;a.download=name+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
}
function snap(c,x){
 let next=clone(c)
 for(let k of ['rate','fund','news'])if(k in x)next[k]=x[k]
 for(let [id,fields] of Object.entries(x.agents||{}))Object.assign(actor(next,id),fields)
 return next
}
function configAt(r,n){
 return r.changes.filter(a=>a.at<=n).reduce((c,x)=>snap(c,x.patch),r.config)
}
function changeText(x){
 let out=[]
 for(let [k,v] of Object.entries(x.patch)){
  if(k==='agents'){for(let [id,patch] of Object.entries(v))for(let [f,val] of Object.entries(patch))out.push(id+' '+fieldName[f]+' → '+(f==='model'?modelName(val):val===''?'清空':val))}
  else out.push(fieldName[k]+' → '+(v===''?'清空':v)+(k==='rate'?'%':''))
 }
 return out.join(' · ')
}
function cardArt(i){
 let drawings=[
  '<path d="M10 57H111L94 73H24Z M24 57V36H51V57 M31 36V25H46V36 M58 57V43H79V57 M79 57V43H99V57 M40 24V12 M68 41V25H90V41"/><path d="M3 81Q14 74 25 81T47 81T69 81T91 81T113 81 M74 25V10H101L113 20"/>',
  '<path d="M29 83Q64 62 79 9 M64 45Q30 48 32 18Q59 19 64 45 M48 69Q14 74 15 41Q40 47 48 69 M74 26Q101 30 102 6Q82 7 74 26 M61 49Q92 59 100 29Q73 27 61 49 M44 73Q81 87 90 56Q61 51 44 73"/>',
  '<path d="M9 75V39L33 25V39L59 25V40L83 26V75Z M84 73H106L102 10H90L87 48 M91 20H101 M92 29H103 M27 75V55H45V75 M54 53H71V63H54Z M5 80H111"/>'
 ]
 return `<svg class="ill" viewBox="0 0 120 94" fill="none" stroke="${['#307772','#a57b39','#516d96'][i]}" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"><circle cx="63" cy="48" r="41" fill="${['#e5f2eb','#fbf2db','#eaf0fb'][i]}" stroke="none"/>${drawings[i]}</svg>`
}
function heroGraphic(){
 const nodes=[[125,96],[273,113],[371,46],[394,194],[192,214],[463,97],[71,187]]
 let pieces=nodes.map(([x,y],i)=>`<g transform="translate(${x} ${y})"><circle r="${i===1?35:18}" stroke="#c5f3e2" stroke-opacity=".32" fill="#174c4d"/><circle r="${i===1?20:7}" fill="${i===1?'#f3bd70':'#b1e7ca'}"/>${i===1?'<path d="M-9 8H9 M-8 -3H8L0 -9ZM-6 5V0M0 5V0M6 5V0" fill="none" stroke="#21494a" stroke-width="2"/>':''}</g>`).join('')
 return `<svg viewBox="0 0 530 250" fill="none" aria-hidden="true"><defs><pattern id="net" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#89bfaf" opacity=".25"/></pattern></defs><path fill="url(#net)" d="M23 0H530V250H23Z"/><g stroke="#a0c9c1" stroke-opacity=".19"><ellipse cx="271" cy="127" rx="258" ry="108" transform="rotate(-13 271 127)"/><ellipse cx="271" cy="127" rx="193" ry="75" transform="rotate(16 271 127)"/><circle cx="273" cy="113" r="74"/></g><path stroke="#95d7c2" stroke-width="1.7" d="M71 187L125 96L273 113L371 46L463 97L394 194L273 113L192 214L71 187M273 113L463 97"/><path stroke-dasharray="4 6" stroke="#f2c374" d="M125 96L192 214L394 194L371 46L125 96"/>${pieces}</svg>`
}
function protocol(c){
 return c.protocol==='v8'?'V8 · 停供单不占预算':'V7 兼容 · 停供单先占预算'
}
function examplePair(){
 const pairs=D.sessions.filter(x=>x.example&&!x.parent).map(a=>[a,D.sessions.find(b=>b.example&&b.parent===a.id)])
 return pairs.find(([a,b])=>a.protocol==='v8'&&b)||pairs.find(([,b])=>b)||pairs[0]||[]
}
function home(){
 const [sample,child]=examplePair()
 const box=info.templates.map((c,i)=>i===3?'':`<button class="card" data-act="preset" data-v="${i}">${tag(['多轮采购','历史背景','快速体验'][i]||'双港竞争',['','clay','blue'][i]||'')}<h3>${esc(c.name)}</h3><small>${c.agents.length} 个角色　·　${c.rounds} 轮　·　${esc(c.product)}</small><div class="bottom">配置场景　→</div>${cardArt(i===4?0:i)}</button>`).join('')
 main.innerHTML=`<div class="home"><div class="banner">${heroGraphic()}<div class="copy"><div class="key">多智能体仿真　 /　 贸易与公共决策</div><h1>同一个开局，不同的决策</h1><p>回放两港竞争的模型实录，改一张订单，观察企业毛利和市场缺口如何变化。新局可选规则策略，也可亲自决策。</p><div class="line">${button('example','查看双轮实录 →')}${button('quick','改一张订单','secondary')}${child?button('exampleCompare','两港首轮对照','secondary'):''}</div></div></div>
 <div class="row sub"><h2>从模板开始</h2>${button('import','导入场景 JSON','link')}<input type="file" accept=".json" id="importFile" hidden></div><div class="presets">${box}</div>
 <div class="row sub"><h2>我的推演 <span id="runCount" class="mut">　${D.sessions.length}</span></h2><div class="filters">${text('search',filter,60,'placeholder="搜索场次或商品" aria-label="搜索场次"')}</div></div>
 <div class="paper" id="history"></div>
 <div class="row mt">${note('示例取自本地模型实验。新局仅保留在当前标签页，可导出记录。')}<div class="line">${button('clear','清除我的场次','link sm')}${button('models','查看策略说明','link sm')}</div></div>
 ${D.warnings.map(w=>`<div class="error">${esc(w)}</div>`).join('')}</div>`
 $('search').oninput=e=>{filter=e.target.value;historyList()}
 $('importFile').onchange=importFile;historyList()
}
function historyList(){
 let filtered=familyRows().filter(x=>(x.name+x.product).toLowerCase().includes(filter.toLowerCase()))
 $('history').innerHTML=filtered.map(s=>{
  let branch=s.parent?byId(s.parent):null
  return `<div class="listRow"><div style="margin-left:${12*Math.min(s.depth,3)}px" class="${s.parent?'branch':''}"><button class="name" data-act="open" data-v="${s.id}"><h3>${s.parent?'↳ ':''}${esc(s.name)}</h3></button>${note((s.example?'示例 '+(s.protocol==='v8'?'V8':'V7')+' · ':'')+(branch?'从 '+branch.name+' 第 '+s.cut+' 步分出':s.product+' · '+s.rounds+' 轮'))}</div><small class="desc">${s.count} / ${s.total} 步</small><div>${status(s)}</div><small class="time">${new Date(s.updated).toLocaleString('zh-CN',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'})}</small><div class="line">${button('copy','复制配置','sm',s.id)}${branch?button('comparePair','对照','sm',s.id):''}${button('open',s.phase==='finished'?'复盘':'进入','sm pri',s.id)}</div></div>`
 }).join('')||'<div class="empty">没有匹配的推演</div>'
}
function models(){
 const strategies=Object.entries(kinds).map(([k,v])=>`<h3>${v}</h3><p><b>保供</b>　${Workshop.strategy(k,'reserve')}</p><p><b>节支</b>　${Workshop.strategy(k,'margin')}</p>`).join('')
 modal('体验版如何推演',`<div class="callout">两港与东港示例展示已保存的 Qwen 决策。新局和新分支由浏览器结算，不会调用大模型。每一步均标注来源。</div>
 <div class="guide"><h3>三种参与方式</h3><ol><li>打开实录，拖动进度条，点选角色或查看该步模型收到的原始输入。</li><li>使用“改单试算”锁定其他订单。试算可保存成独立分支，保留原始记录。</li><li>选择场景后配置每个角色的策略，或在任意可决策节点手动接管。实录续推默认使用保供策略。</li></ol>
 <div class="rule"></div>${strategies}<p>并列时按角色编号选择。规则决策仅读取数值，背景、目标和消息由人工解读。结算顺序为剔除停供来源、预算缩单、比例配给。V7 档案沿用先缩单再停供的协议。</p></div>
 <div class="callout warn">研究者能展开密封记录。新局仅在当前浏览器标签页保存，关闭后可能丢失。导入文件仅读取初始配置。请勿输入真实机密信息。</div>`,button('close','知道了','pri'))
}
function modelOptions(){return info.models.map(m=>[m.id,m.name])}
function roleKeys(k){return k==='B'?['cash','demand','value']:k==='S'?['capacity','cost']:[]}
const reasonHelp={cash:'仅本方可见，每轮重置。',value:'只计需求以内的销售收入。',cost:'私有，不含附加税。',capacity:'每轮最多可供单位数。',demand:'向政府与媒体披露。',temperature:'越高通常越多变，范围 0–1.5。',top_p:'核采样概率，范围 0.1–1。'}
function roleForm(a,keys=null){
 let visible=k=>!keys||keys.includes(k)
 return `<div class="formgrid">${keys?'':field('角色名称',text('a-name',a.name,22),'','full')}
 ${visible('goal')?field('角色目标',area('a-goal',a.goal,180,2),'供人工决策参考，自动策略仅读取数值。','full'):''}
 ${roleKeys(a.kind).concat(['model']).filter(visible).map(k=>
 k==='model'?field('决策策略',select('a-model',modelOptions(),Workshop.model(a.model)),Workshop.strategy(a.kind,a.model),'full'):field(fieldName[k],num('a-'+k,a[k],...limits[k]),reasonHelp[k])
 ).join('')}</div>`
}
function readValue(node){
 if(node.type==='number'){
   if(node.value===''||!node.checkValidity()){node.reportValidity();node.focus();throw new Error('请核对数值范围或步长。')}
   return Number(node.value)
 }
 return node.value.trim()
}
function readRole(a){
 for(let k of ['name','goal','model','temperature','top_p',...roleKeys(a.kind)])if($('a-'+k))a[k]=readValue($('a-'+k))
 if(!a.name)throw new Error('请输入角色名称。')
}
async function importFile(e){
 try{
  const f=e.target.files[0];if(!f)return
  if(f.size>4e6)throw new Error('文件过大，请选择导出的场景配置。')
  let x=JSON.parse(await f.text());let c=x.session?.config||x.config||x
  await api('validate',{config:c});startEditor(c)
 }catch(err){announce(err instanceof SyntaxError?'请选择有效的 JSON 文件。':err.message)}finally{e.target.value=''}
}
function startEditor(c){
 draft=Workshop.draft(c);selected='G0';editorTab=0;editor()
}
function readEditor(){
 if(editorTab===0){
  for(let k of ['name','product','background','rounds','rate','fund','news'])draft[k]=readValue($('c-'+k))
  if(!draft.name||!draft.product)throw new Error('请填写场景名称和交易商品。')
 }else if(editorTab===1)readRole(actor(draft,selected))
}
function roster(){
 return Object.keys(kinds).map(k=>{
  let xs=draft.agents.filter(a=>a.kind===k)
  return `<div class="row"><h3>${kinds[k]} · ${xs.length}</h3>${button('add','＋ '+kinds[k],'link sm',k,xs.length>=max[k])}</div>${xs.map(a=>`<button class="${selected===a.id?'on':''}" data-act="role" data-v="${a.id}"><span class="mono">${a.id}</span>${esc(a.name)}<small>${Workshop.label(a.model)}</small></button>`).join('')}`
 }).join('')
}
function editor(){
 let a=actor(draft,selected),c=draft
 let tabs=`<div class="pills">${['1　场景规则','2　角色与策略','3　确认创建'].map((x,i)=>button('tab',x,editorTab===i?'on':'',i)).join('')}</div><div class="rule"></div>`
 let body=''
 if(editorTab===0)body=`<div class="formgrid">
 ${field('场景名称',text('c-name',c.name,50))}${field('交易商品',text('c-product',c.product,24))}
 ${field('场景背景',area('c-background',c.background,600),'本场为单一商品交易。背景、公告和角色目标供人工决策参考。','full')}
 ${field('推演轮数',num('c-rounds',c.rounds,1,6),'1–6 轮，每轮重新报价、裁决、下单。')}
 <input type="hidden" id="c-seed" value="${c.seed}">
 ${field('首家供应商 S0 的附加税率（%）',num('c-rate',c.rate,0,100),'税款由采购方承担，其余来源不加税。')}
 ${field('每轮共付预算',num('c-fund',c.fund,0,100),'0–100 点。G0 可选一家承担其含税账单的 20%，也可不拨付。')}
 ${field('开局公告（可选）',area('c-news',c.news,160,2),'一直有效，直到你在推演中替换或清空。','full')}</div>`
 if(editorTab===1){
 let canRemove=a.kind==='M'||draft.agents.filter(x=>x.kind===a.kind).length>1
 body=`<div class="editor"><div class="roster">${roster()}</div><div><div class="row"><h3>${esc(a.id+'　'+kinds[a.kind])}</h3>${button('remove','移除此角色','sm',a.id,!canRemove)}</div>
 <p class="mut">${a.id==='G0'?'首家政府拥有最终裁决权。':a.id==='S0'?'买方从 S0 采购时须承担场景设定的附加税。':({G:'可以公开表态，不能裁决。',M:'独立给出报道和建议，不能直接修改资金。',B:'按来源密封申报，与其他买家共享供量。',S:'独立提出价格与可供数量。'})[a.kind]}</p>
 ${roleForm(a)}<div class="row mt">${button('applyModels','将该策略应用到全部角色','link sm')}${note('当前共 '+c.agents.length+' 个角色')}</div></div></div>`
 }else if(editorTab===2){
 let calls=(c.agents.length+1)*c.rounds
 body=`<h2>${esc(c.name)}</h2><p class="mut">${esc(c.background||'未填写背景')}</p>${kv([['市场',c.product+' · '+c.rounds+' 轮 · '+c.agents.length+' 个角色'],['财政与税率',c.fund+' 点 / 轮 · S0 税率 '+c.rate+'%'],['计划行动',calls+' 次角色决策，另有 '+c.rounds+' 次自动结算'],['公告',c.news||'无']])}
 ${table(['角色','名称','策略','参数'],c.agents.map(a=>[a.id,esc(a.name),Workshop.label(a.model),roleKeys(a.kind).map(k=>fieldName[k]+' '+a[k]).join(' · ')||'—']))}
 <div class="callout">创建后停在第一个行动。默认在每轮政府裁决前暂停，你也可以修改暂停点或逐步执行。规则策略在浏览器内运行，关闭本标签页可能丢失记录。</div>`
 }
 modal('创建推演场景',tabs+'<p class="protocol">'+protocol(c)+'</p>'+body,`<div class="line">${editorTab?button('tab','上一步','',editorTab-1):button('close','取消')}${button('exportDraft','导出配置','link')}</div>${editorTab===2?button('create','创建并进入现场 →','pri'):button('tab','下一步 →','pri',editorTab+1)}`,true)
 strategyTip();if(editorTab===1){el('.roster .on')?.scrollIntoView({block:'nearest',inline:'nearest'})}
}
function modifyRoles(op,k){
 readEditor()
 if(op==='role')selected=k
 if(op==='add'){
  let n=draft.agents.filter(x=>x.kind===k).length;if(n>=max[k])return
  let a=clone(info.templates[3].agents.find(x=>x.kind===k))
  Object.assign(a,{name:kinds[k]+(n+1),id:k+n,model:actor(draft,selected).model})
  selected=a.id;draft.agents.push(a)
 }
 if(op==='remove'){
  let kind=actor(draft,k).kind
  if(!confirm('移除该角色后，同类角色会重新连续编号，首位继承该位置的权限。确认移除？'))return
  draft.agents=draft.agents.filter(a=>a.id!==k)
  draft.agents.filter(a=>a.kind===kind).forEach((a,i)=>a.id=kind+i)
  selected='G0'
 }
 if(op==='applyModels'){
  let a=actor(draft,selected)
  for(let x of draft.agents)for(let k of ['model'])x[k]=a[k]
 }
 editor()
}
function allowedAt(cut){
 let p=D.plan,t=p[cut];if(!t||t.stage==='settle')return []
 let base=['model']
 if(cut&&p[cut-1].stage===t.stage&&p[cut-1].round===t.round)return base
 return [...base,'rate','news','goal','cash','demand','value',...(['voice','quote'].includes(t.stage)?['cost','capacity']:[]),...(t.stage==='order'?[]:['fund'])]
}
function beginChange(fork,cut=null){
 const s=D.session,n=s.events.length
 if(busy(s))throw new Error('请先暂停推演。')
 if(fork&&cut==null)cut=s.phase==='finished'?Math.max(0,D.plan.map(x=>x.stage).lastIndexOf('policy')):n
 if(!fork)cut=n
 currentCut=cut
 editPatch={fork,base:configAt(s,cut),config:clone(configAt(s,cut)),name:s.name.slice(0,40)+' · 分支 '+(1+D.sessions.filter(r=>r.parent===s.id).length),reason:'',version:s.version}
 changeAgent=D.plan[cut].actor||'G0';patchForm()
}
function collectPatch(){
 let x=editPatch
 if($('branchName'))x.name=$('branchName').value.trim()
 x.reason=$('reason').value.trim()
 for(let k of ['fund','rate','news'])if($('p-'+k))x.config[k]=readValue($('p-'+k))
 if($('a-model')){
   let a=actor(x.config,changeAgent),old=a.model
   readRole(a)
   if(Workshop.model(old)===a.model)a.model=old
 }
 let p={}
 for(let k of ['news','fund','rate'])if(x.config[k]!==x.base[k])p[k]=x.config[k]
 for(let a of x.config.agents){
  let base=actor(x.base,a.id),diff={}
  for(let [k,v] of Object.entries(a))if(base[k]!==v)diff[k]=v
  if(Object.keys(diff).length){p.agents??={};p.agents[a.id]=diff}
 }
 return p
}
function patchForm(){
 const x=editPatch,c=x.config,s=D.session,t=D.plan[currentCut],keys=allowedAt(currentCut),a=actor(c,changeAgent)
 let optsCuts=D.plan.slice(0,Math.min(D.plan.length,s.events.length+1)).map((t,i)=>[i,`保留 ${i} 步 · 第 ${t.round} 轮 · ${t.title}前 ${t.actor}`])
 let header=x.fork?`<div class="formgrid">${field('分支名称',text('branchName',x.name,60))}${field('分叉位置',select('cut',optsCuts,currentCut))}</div><div class="callout mt">原场次保持不变。分支继承此前 ${currentCut} 个动作和该位置已有的干预。其后默认使用浏览器规则或手动接管。档案中的 Qwen 决策不会重新生成。</div>`:`<div class="callout warn">本次修改保存在当前场次，对随后请求生效，已提交的动作不会重算。需要保留一组对照时请选择「新建分支」。</div>`
 const market=`<div class="formgrid mt">${['rate','fund','news'].filter(k=>keys.includes(k)).map(k=>field(fieldName[k]+(k==='rate'?'（%）':''),k==='news'?area('p-news',c[k],160,2):num('p-'+k,c[k],...limits[k]),k==='news'?'公告会保留至被再次修改。':'',k==='news'?'full':'')).join('')}</div>`
 const roles=keys.length?`<div class="rule"></div><div class="row"><h3>个体调整</h3>${select('modifyActor',c.agents.map(a=>[a.id,a.id+'　'+a.name]),a.id,'mini')}</div><p class="mut">同阶段中途仅能调整策略。报价后供量锁定，裁决后财政预算锁定。</p>${roleForm(a,keys)}`:`<p class="callout mt">所有订单均已提交，结算条件锁定。请选择更早的位置调整条件。</p>`
 modal(x.fork?'从历史节点新建分支':'干预当前场次',header+market+roles+`<div class="mt">${field('干预说明',text('reason',x.reason,100,'placeholder="例如：第一港区停运，供给上限调整"'),'修改条件时必填。调整持续生效，直到再次修改。')}</div>`,button('close','取消')+button('commitPatch',x.fork?'创建分支':'保存干预','pri'),true)
 strategyTip();if($('cut'))$('cut').onchange=e=>{let n=+e.target.value;if(n===currentCut)return;let p;try{p=collectPatch()}catch(err){e.target.value=currentCut;fail(err);return}
 if(Object.keys(p).length&&!confirm('更换分叉位置会重置本次尚未提交的干预内容，继续吗？')){e.target.value=currentCut;return}
 let name=x.name;beginChange(true,n);$('branchName').value=name}
 if($('modifyActor'))$('modifyActor').onchange=e=>{let id=e.target.value;try{collectPatch();changeAgent=id;patchForm();$('modifyActor').focus()}catch(err){e.target.value=changeAgent;fail(err)}}
}
function manual(){
 let t=D.next,c=D.current
 if(!t?.actor||busy(D.session))return
 manualEdit={version:D.session.version,fields:D.task.fields}
 let body=`<p>第 ${t.round} 轮 · ${esc(t.title)} · ${esc(who(c,t.actor))}</p><div class="callout warn">人工操作会单独标记。接管者可以另见研究者档案，掌握的信息可能多于该角色。</div><div class="formgrid mt">${D.task.fields.map((z,i)=>{
 let label=z.key.startsWith('向S')?'向 '+who(c,z.key.slice(1))+' 采购':z.key
 return field(label,z.type==='choice'?select('m-'+i,z.options.map(id=>[id,id.startsWith('B')?id+' '+who(c,id):id]),z.options[0]):z.type==='int'?num('m-'+i,z.min,z.min,z.max):text('m-'+i,'',z.max),z.type==='choice'?'':z.type==='text'?'最多 '+z.max+' 字，不含半角双引号与反斜线。':'范围 '+z.min+'–'+z.max)
 }).join('')}${field('接管说明',text('reason','',100,'placeholder="记录本次人工选择的原因"'),'','full')}</div><details><summary>该角色本步所见</summary>${messages(D.task.messages)}</details>`
 modal('手动提交当前行动',body,button('close','取消')+button('sendManual','提交并暂停','pri'))
}


function messages(xs){return xs.map(m=>`<small>${m.role==='system'?'系统约束':'角色所见'}</small>${pre(m.content)}`).join('')}
// 两个面板共用同一历史游标。角色面板只显示一次调用前的输入，研究者可另查原始响应。
let lens='archive', observationRevision=0
const atStep=()=>replayCut??D.session.events.length
function textLimit(e){
 const key=e.stage==='voice'?'声明':e.stage==='press'?'标题':null
 return key&&e.call&&[...(e.action[key]||'')].length===32
   ?'<small class="limitFlag">已达 32 字上限，句意可能未完</small>':''
}
function roleChoices(plan,cursor){
 return plan.slice(0,cursor+1).map((s,i)=>[i,s]).filter(([,s])=>s.actor).reverse()
}
function rolePanel(plan,cursor){
 const choices=roleChoices(plan,cursor)
 const options=choices.map(([i,s])=>[i,`${i===cursor?'下一步 · ':''}第 ${i+1} 步　${s.actor} · ${s.title}`])
 return `<div class="roleInputs">${field('查看该角色决策前的输入',select('obStep',options,options[0]?.[0]))}
   <div id="obContent" aria-live="polite">正在核对该步输入…</div></div>`
}
async function showObservation(index) {
 const r=D.session, host=$('obContent'), revision=++observationRevision
 if(!host||!Number.isInteger(index)||index<0||index>atStep())return
 host.textContent='正在核对该步输入…'
 try{
   const u=await api('observation?id='+r.id+'&index='+index+'&version='+r.version)
   if(revision!==observationRevision||host!==$('obContent')||index>atStep())return
   const labels={model:'模型档案 · 当时输入',rule:'规则策略 · 数值观测',fixed:'固定动作 · 试算',human:'人工接管 · 规则重建',pending:'待执行 · 输入预览'}
   const hints={model:'公开示例保留原始模型输入。',rule:'展示该策略可见信息，文字备注仅供参考。',fixed:'依据新条件重建可见信息。指定动作不经过推理。',human:'此步未调用模型，接管者可能另见研究者记录。',pending:'尚无响应。修改条件后将重新构建输入。'}
   host.innerHTML=`<div class="row mt"><b>${esc(who(configAt(r,index),u.actor))}</b>${tag(labels[u.source])}</div>
    ${note(hints[u.source])}<div class="rule"></div>${messages(u.messages)}
    <details><summary>允许的动作字段</summary>${pre(u.fields)}</details>`
 }catch(err){if(revision===observationRevision)host.textContent=err.message}
}
const moneySummary=(l)=>`<div class="stats">${[['实际到货',l.quantity],['合计缺口',l.gap],['财政实付',l.subsidy],['买方补后毛利',l.profit]].map(([k,v])=>`<div class="stat">${note(k)}<strong>${fmt(v)}</strong></div>`).join('')}</div>`
function ledgerView(l,c){
 return `<div class="row"><h3>第 ${l.round} 轮 · 市场账本</h3>${tag(l.aid==='不拨付'?l.aid:'共付给 '+who(c,l.aid))}</div>
 ${moneySummary(l)}
 <div class="tip">缺口按各家未到货的需求量相加，单位与到货量一致。销售收入只计需求以内的到货，超额部分仍需付款。金额单位为点。</div>
 <h3>买方</h3>${table(['参与方','目标','实收','缺口','自付','补助','补前毛利','补后毛利'],l.buyers.map(b=>[esc(who(c,b.id)),b.demand,...[b.quantity,b.gap,b.paid,b.subsidy,b.gross,b.profit].map(x=>fmt(x))]))}
 <h3 class="mt">供应商</h3>${table(['参与方','百单位报价','供量','销量','收入','利润'],l.sellers.map(b=>[esc(who(c,b.id)),b.price,b.offered,...[b.quantity,b.revenue,b.profit].map(x=>fmt(x))]))}
 <details><summary>逐单核对申报、预算约束与实际交付</summary>${table(['供货 → 采购','原订单','资金核准','实交','货值','税款'],l.flows.map(f=>[esc(who(c,f.from)+' → '+who(c,f.to)),f.order,...[f.funded,f.quantity,f.revenue,f.tax].map(x=>fmt(x))]))}</details>
 <div class="tip">买方自付 ${fmt(l.buyers.reduce((z,b)=>z+b.paid,0))} ＋ 财政实付 ${fmt(l.subsidy)} ＝ 供方收入 ${fmt(l.revenue)} ＋ 税款 ${fmt(l.tax)}。金额和数量以未取整数据结算。</div>`
}
function eventDetail(i){
 const r=D.session,e=r.events[i]
 if(!e||i>=atStep())return
 const c=configAt(r,i),a=actor(c,e.actor)
 let b=`<div class="row">${tag('第 '+e.round+' 轮 · '+e.title)}${note(sourceName(e)+' · '+new Date(e.time).toLocaleTimeString('zh-CN'))}</div>`
 if(e.ledger)b+=' <div class="mt">'+ledgerView(e.ledger,c)+'</div>'
 else b+=`<p class="callout mt">${esc(e.summary)}${textLimit(e)}</p>${e.reason?`<div class="callout warn">${sourceName(e)} · ${esc(e.reason)}</div>`:''}
 ${e.call?`<p class="mut">${esc(e.call.model)} · ${fmt(e.call.ms/1000,2)} 秒 · ${e.call.tokens.total_tokens} 词元</p><h3 class="mt">实际输入</h3>${messages(e.call.messages)}<h3>模型返回</h3>${pre(e.call.raw)}<details><summary>运行参数</summary>${kv([['角色',e.actor],['采样种子',e.call.seed],['温度',a.temperature],['Top P',a.top_p]])}</details>`:pre(e.action)}`
 modal('研究者记录 · 第 '+(i+1)+' 步　'+who(c,e.actor),b,`<div class="line">${button('event','上一步','sm',i-1,!i)}${button('event','下一步','sm',i+1,i+1>=atStep())}</div>${button('fork','从该步之前分叉','pri',i,busy(r))}`,true)
}
function roleDetail(id,n=currentCut){
 const s=D.session,c=configAt(s,n??s.events.length),a=actor(c,id)
 if(!a)return
 let xs=s.events.map((e,i)=>[e,i]).filter(([e,i])=>e.actor===id&&i<(n??s.events.length))
 modal(a.id+'　'+a.name,`<div class="row">${tag(kinds[a.kind])}${button('copyAt','按此节点配置重开','sm',n??s.events.length)}</div>${kv([['目标',a.goal||'按角色职责行动'],['决策方式',labelAt(s,a,n??s.events.length)],...roleKeys(a.kind).map(k=>[fieldName[k],a[k]])])}
 <div class="rule"></div><h3>已提交行动 · 研究者视角（包含密封内容）</h3>${xs.reverse().map(([e,i])=>feedButton(e,i,s.config,false,true)).join('')||note('该节点之前未行动。')}
 ${n===s.events.length&&D.next?.actor===id?`<details open><summary>下一步输入预览</summary>${messages(D.task.messages)}</details>`:''}`,button('close','关闭'))
}
function feedButton(e,i,c,latest=false,reveal=false,shown=D.session.events.length){
 const next=D.plan[shown]
 const same=next&&e.stage===next.stage&&e.round===next.round
 const settled=D.session.events.some((x,j)=>j<shown&&x.ledger&&x.round===e.round)
 const sealed=!reveal&&(same||e.stage==='order'&&!settled)
 return `<button class="evt ${latest?'latest':''}" data-act="event" data-v="${i}"><div class="row"><strong><span class="mono">${String(i+1).padStart(2,'0')}</span>　${esc(who(c,e.actor))}</strong>${tag(e.source==='model'?modelName(e.call.model_id).replace('-Instruct',''):sourceName(e),e.source==='human'?'clay':'slate')}</div><div class="text">${sealed?'已密封提交 · 点击查看研究者记录':esc(e.summary)}</div>${sealed?'':textLimit(e)}<small>第 ${e.round} 轮 · ${esc(e.title)}${e.call?' · '+fmt(e.call.ms/1000,2)+' 秒':''}　↗</small></button>`
}
function sourceName(e){return ({human:'手动接管',model:'模型实录',engine:'系统结算',rule:e.strategy||'规则策略',fixed:'试算指定'})[e.source]}
function feed(r,shown){
 let lines=[]
 for(let i=0;i<=shown;i++){
  for(let x of r.changes.filter(x=>x.at===i))lines.push(`<div class="evt notice">${tag('干预记录','clay')} ${esc(x.reason)}<div class="text">${esc(changeText(x))}</div></div>`)
  if(r.parent&&i===r.cut)lines.push(`<div class="evt notice">↳ 与原场次共用前 ${r.cut} 步</div>`)
  if(i<shown)lines.push(feedButton(r.events[i],i,r.config,i===shown-1,false,shown))
 }
 return lines.reverse().join('')||`<div class="emptyFeed"><h3>等待第一份决策</h3><p>点击「自动推演」运行各方规则策略，或逐步推进并手动接管。</p>${note('点选图中角色查看目标、策略与资源。右侧记录按行动完成时间更新。')}</div>`
}
function breakForm(){
 let used=new Set(D.plan.map(p=>p.stage))
 modal('自动暂停点',`<p>到达所选阶段的首个动作之前暂停。继续执行会从该节点开始，直至下一个暂停点。</p>${Object.entries(stages).filter(([k])=>used.has(k)).map(([k,v])=>`<label class="check"><input type="checkbox" name="pause" value="${k}" ${breaks.includes(k)?'checked':''}>${v}前</label>`).join('')}<p class="mut">适用于自动和整轮推演。单步和阶段推进由你直接控制。取消所有勾选可连续执行到结束。</p>`,button('clearBreaks','取消全部','link')+button('saveBreaks','保存暂停点','pri'))
}
function controls(r,t){
 if(!t)return `<div class="control"><b class="positive">✓ 全部轮次已结算</b><div class="line">${button('editCopy','复制配置')+button('fork','从历史分支','pri')}</div></div>`
 let on=busy(r)
 return `<div class="control"><div class="line">${on?button('pause',r.phase==='pausing'?'正在暂停…':'Ⅱ 暂停','stop','',r.phase==='pausing'):button('start',r.phase==='error'?'重试推演':'▶ 自动推演','pri','auto',!!D.busy)}
 ${select('pace',[['step','单步'],['stage','到阶段末'],['round','到本轮末']],stepMode)}${button('start','推进 →','','pace',!!D.busy)}</div>
 <div class="line">${button('manual','接管行动','','',on||!t.actor)}${button('change','干预参数','','',on||!t.actor)}${button('fork','新建分支','','',on)}</div></div>`
}
let replayCut=null,replayTimer=null
function stopReplay(){
 if(replayTimer!==null)clearInterval(replayTimer)
 replayTimer=null
}
function playReplay(){
 if(replayTimer!==null){stopReplay();room();return}
 const run=D.session
 if(!run?.events.length||busy(run))return
 if(replayCut==null)replayCut=0
 replayTimer=setInterval(()=>{
  if(view!=='room'||D.session?.id!==run.id||busy(D.session)){stopReplay();return}
  if(pop.open)return
  if(replayCut+1>=run.events.length){stopReplay();replayCut=null}else replayCut++
  room()
 },1500)
 room()
}
function restoreBreaks(){
 try{
 const saved=JSON.parse(sessionStorage.getItem('public-demo-breaks-'+key)||'null')
 breaks=Array.isArray(saved)?saved.filter(k=>k in stages):['policy']
 }catch{breaks=['policy']}
}
function familyRows(){
 let groups=new Map(),rows=[],seen=new Set()
 for(let s of D.sessions){
  if(!groups.has(s.root))groups.set(s.root,[])
  groups.get(s.root).push(s)
 }
 function append(s,depth,family){
  if(seen.has(s.id))return
  seen.add(s.id);rows.push({...s,depth})
  for(let t of family)if(t.parent===s.id)append(t,depth+1,family)
 }
 for(let family of groups.values()){
  for(let s of family)if(!s.parent)append(s,0,family)
  for(let s of family)if(!seen.has(s.id))append(s,0,family)
 }
 return rows
}
function room(){
 const r=D.session,n=r.events.length,total=D.plan.length,p=D.plan,t=D.next,live=busy(r)
 if(replayCut!=null&&replayCut>=n)replayCut=null
 const cursor=replayCut??n,at=configAt(r,cursor),preview=replayCut!=null,pr=p[cursor],prev=r.events[cursor-1],round=(prev?.ledger?prev.round:pr?.round)||r.config.rounds
 let curStages=[...new Set(p.filter(x=>x.round===round).map(x=>x.stage))]
 let stageNav=curStages.map((k,i)=>{
  let a=p.findIndex(x=>x.stage===k&&x.round===round),b=p.findLastIndex(x=>x.stage===k&&x.round===round)+1
  let done=b<=cursor,active=!done&&a<=cursor
  return `<button class="${done?'done':active?'on':''}" data-act="stage" data-v="${Math.min(n,b)}" ${a>=n?'disabled':''}><span>${done?'✓':i+1}</span>${stages[k]}</button>`
 }).join('')
 let ledgerList=r.events.slice(0,cursor).filter(e=>e.ledger).map(e=>e.ledger),ledger=ledgerList.find(l=>l.round===chartRound)||ledgerList.at(-1)
 let parent=r.parent&&byId(r.parent),recent=byId(r.id)
 let oldScroll=preview||lens==='input'?0:$('stream')?.scrollTop||0
 const diagram=$('arena')
 const tLabel=preview?'回看 · 下一步':live?'决策中':'下一步'
 const lastSummary=prev?.ledger?`<small>缺口 ${fmt(prev.ledger.gap)}　·　实付 ${fmt(prev.ledger.subsidy)}</small>`:`<small>附加税 ${at.rate}%　·　共付上限 ${at.fund}</small>`
 let bannerNext=preview?pr:t
 let upcoming=bannerNext?esc(who(at,bannerNext.actor))+' · '+esc(bannerNext.title):'全部轮次已结算'
 main.innerHTML=`<div class="title"><div><div class="label">${esc(r.config.product)}　/　${r.config.agents.length} 个角色　/　${r.config.rounds} 轮　${originLabel(r)}　${protocol(at)}</div><div class="line"><h1>${esc(r.name)}</h1>${status(recent)}</div>${parent?note('从「'+parent.name+'」第 '+r.cut+' 步后分出 · '+(D.verified?'共同历史已核对':'共同历史待核对')):''}</div><div class="line">${button('details','场景与角色')+button('export','导出记录')+button('compare','分支对照','',r.id)}</div></div>
 ${r.error?`<div class="error">${esc(r.error)}　已保留先前行动。</div>`:''}
 ${D.busy&&D.busy!==r.id?`<div class="callout warn">当前另有场次正在运行。 ${button('open','切换到正在运行的场次','link',D.busy)}</div>`:''}
 <div class="sourceInfo">${recent?.example?'这是本地模型的真实实验档案。拖动回看，或在已结算轮次替换一张订单。':'新行动采用浏览器规则或人工接管，实录部分原样保留。'}${button('models','策略说明','link sm')}${recent?.example?button('replayFirst','从头回放','sm'):''}${ledger&&!live?button('trial','改单试算 →','sm pri',ledger.round):''}</div>
 <div class="stageNav">${stageNav}</div>
 <div class="mainSplit"><div style="min-width:0">
 <div class="paper arenaShell"><div class="row zoneHead"><div class="line"><h2>第 ${round} / ${r.config.rounds} 轮</h2>${lastSummary}</div><div class="line">${preview?tag('历史节点 '+cursor,'slate'):r.phase==='finished'?tag('结算完成'):button('breaks',breaks.length?'暂停点 · '+breaks.map(k=>stages[k]).join('、'):'设置暂停点','sm','',live)}${button('expand','放大','link sm')}</div></div>
 <div class="arena" id="arena"></div>
 <div class="row zoneHead scrub"><div class="line">${n&&!live?button('play',replayTimer?'Ⅱ 停播':'▷ 回放','sm'):''}${button('cursor','‹','sm',Math.max(0,cursor-1),cursor===0)}<small>${preview?'回看':'进度'} ${cursor} / ${total}</small>${button('cursor','›','sm',cursor+1,cursor>=n)}</div>
 <input aria-label="浏览已完成步骤" type="range" id="scrub" style="padding:0;flex:1;min-width:70px;accent-color:#006e62" min="0" max="${n}" value="${cursor}" ${!n?'disabled':''}>
 ${preview?button('fork','从这里分支','sm pri',cursor,live):note(n?'拖动回看':'从第 1 步开始')}</div>
 ${preview?`<div class="control">${note('只读回看，不会改变已提交的动作。')}${live?button('pause','暂停当前推演','stop')+button('follow','回到最新状态'):button('follow','回到最新状态','pri')}</div>`:controls(r,t)}
 </div>
 ${ledger?`<div class="paper pad mt" id="accounts"><div class="row"><h2>结算明细</h2>${select('lround',ledgerList.map(l=>[l.round,'第 '+l.round+' 轮']),ledger.round,'mini')}</div><div class="rule"></div>${ledgerView(ledger,r.config)}</div>`:''}
 </div>
 <aside class="paper eventCard"><div class="row zoneHead"><h2>行动记录</h2>${note(r.events.slice(0,cursor).filter(e=>e.call).length+' 次模型实录')}</div>
 <div class="lensBar" role="group" aria-label="行动记录视角"><button data-act="lens" data-v="archive" aria-pressed="${lens==='archive'}">研究者记录</button><button data-act="lens" data-v="input" aria-pressed="${lens==='input'}">角色所见</button></div><div class="progress"><div style="width:${100*cursor/total}%"></div></div>
 <div class="strip" aria-live="polite">${live?'<i class="dot waiting"></i>　':''}<b>${bannerNext?tLabel+'　':''}${upcoming}</b>
 ${bannerNext?.actor?note(labelAt(r,actor(at,bannerNext.actor),cursor)+(live&&!preview?' · 规则执行中':' · 第 '+bannerNext.round+' 轮')):note(bannerNext?'按预算与供货量结算':'可点击历史动作查看输入及返回')}
 ${t?.actor&&!live&&!preview?button('preview','查看下一步输入 ↗','link sm'):''}</div>
 <div class="feed" id="stream">${lens==='input'?rolePanel(p,cursor):feed(r,cursor)}</div></aside></div>
 <div class="row mt">${note('研究者可查全部档案。角色所见仅展示单次决策输入，同阶段行动互相密封。')}${button('history','查看变更记录','link')}</div>`
 if(diagram&&diagram.dataset.run===r.id)$('arena').replaceWith(diagram)
 $('arena').dataset.run=r.id
 renderArena($('arena'),at,r.events.slice(0,cursor),pr||null,live&&!preview,id=>roleDetail(id,cursor))
 $('stream').scrollTop=oldScroll
 if($('obStep')){
   $('obStep').onchange=e=>showObservation(+e.target.value)
   showObservation(+$('obStep').value)
 }
 $('scrub').onchange=e=>move(+e.target.value)
 if($('pace'))$('pace').onchange=e=>{stepMode=e.target.value}
 if($('lround'))$('lround').onchange=e=>{chartRound=+e.target.value;room()}
 if(pop.open&&$('largeArena'))renderArena($('largeArena'),at,r.events.slice(0,cursor),pr||null,live&&!preview,id=>roleDetail(id,cursor))
}
function move(i){stopReplay();replayCut=i<D.session.events.length?Math.max(0,i):null;room()}
function traceHistory(){
 let r=D.session,cut=atStep()
 modal('变更记录',`${r.parent&&r.cut<=cut?`<p>继承 ${r.cut} 步 · ${D.verified?'与父分支相符':'无法核验'}</p>`:''}${r.changes.filter(c=>c.at<=cut).map(c=>`<div class="callout mt">第 ${c.at} 步后　${esc(c.reason)}<br>${esc(changeText(c))}</div>`).join('')||note('未修改参数。')}<div class="rule"></div><h3>手动接管</h3>${r.events.slice(0,cut).map((e,i)=>e.source==='human'?feedButton(e,i,r.config,false,true):'').join('')||note('没有人工提交的行动。')}`,button('close','关闭'))
}
function sceneDetails(){
 let s=D.session,c=configAt(s,atStep())
 modal('第 '+atStep()+' 步 · 场景与角色',`<p class="protocol">${protocol(c)}</p><h3>${esc(c.name)}</h3><p class="mut">${esc(c.background||'未设置背景')}</p>${kv([['交易商品',c.product],['规则','仅 S0 附加税 '+c.rate+'% · 共付上限 '+c.fund+' 点 / 轮'],['当前公告',c.news||'无']])}
 ${table(['角色','名称','策略或归档模型'],c.agents.map(a=>[a.id,button('actor',a.name,'link',a.id),labelAt(s,a,atStep())]))}
 <div class="tip">每轮现金、供量、需求与共付预算重新计算，不结转。合计缺口为各买方正缺口之和，超额采购不能抵消他人缺口。上轮总结果及本方收益可供下一轮参考。政府及媒体另见采购目标与上轮各家缺口。买方超出目标部分仍须付款，不产生额外销售收入。</div>`,button('exportConfig','导出此节点配置','',atStep())+button('copyAt','按此节点新建','pri',atStep()),true)
}


let left='',right='',cmpRound=0,cmp=null
function sideInfo(s,k){
 let changed=s.changes.slice(cmp.common.changes),man=s.events.filter((e,i)=>i>=cmp.common.count&&e.source==='human')
 return `<section class="paper pad"><div class="row"><h3><i class="compareLeg ${k}"></i>${esc(s.name)}</h3>${button('open','进入场次 →','link sm',s.id)}</div><p class="mut">${originLabel(s)} · ${s.events.length} 步 · 分开后 ${changed.length} 次修改，${man.length} 次人工行动</p>${changed.map(x=>`<div class="tip">第 ${x.at} 步后，${esc(x.reason)}<br>${esc(changeText(x))}</div>`).join('')}${man.map(e=>`<p>${esc(e.actor+' · '+e.reason)}</p>`).join('')}</section>`
}
function comparePage(){
 const pairable=D.sessions.filter(s=>D.sessions.some(t=>t.id!==s.id&&t.root===s.root))
 let a=cmp?.a,b=cmp?.b,h=cmp?.common
 main.innerHTML=`<div class="title"><div><h1>分支对照</h1><p class="mut">仅比较同一初始场景下的推演。差值以右侧方案减左侧方案计算。</p></div>${button('home','返回大厅')}</div>`
 if(!a){
   let x=byId(left)
   main.innerHTML+=`<div class="paper empty"><h2>还没有可对照的同源分支</h2><p>先选一个已提交的节点，创建分支并调整条件。</p>${x?button('open','进入「'+x.name+'」','pri',x.id):button('home','选择场景','pri')} ${button('exampleCompare','查看示例对照','')}</div>`
   return
 }
 let choices=pairable.map(s=>[s.id,s.name+' · '+s.id.slice(-4)])
 main.innerHTML+=`<div class="paper pad"><div class="compareTop">${field('A　基准场次',select('ca',choices,a.id))}<em>vs</em>${field('B　对照场次',select('cb',choices.filter(x=>byId(x[0]).root===a.root&&x[0]!==a.id),b.id))}</div>
 <div class="row mt">${tag('前缀核对通过')}<b>共同历史 ${h.count} 步　·　${h.changes} 条共同干预</b>${button('swap','交换 A / B','sm')}</div><details><summary>查看共同历史摘要</summary><code>逐项比对 ${h.count} 组记录</code>${note('按初始配置、相同操作和已提交记录逐项比对。共同历史相同不保证重新采样会产生相同动作。')}</details></div>
 <div class="two mt">${sideInfo(a,'a')}${sideInfo(b,'b')}</div>`
 let led=r=>r.events.filter(e=>e.ledger).map(e=>e.ledger)
 let count=Math.min(led(a).length,led(b).length)
 let round=cmpRound&&cmpRound<=count?cmpRound:1
 if(!count)main.innerHTML+='<div class="callout mt">两边还没有共同完成的轮次。可先核对下方动作，再回到场次推进至结算。</div>'
 else{
  let x=led(a)[round-1],y=led(b)[round-1]
  let fields=[['quantity','实际到货'],['gap','合计缺口'],['subsidy','财政实付'],['profit','买方补后毛利']]
  main.innerHTML+=`<section class="paper pad mt"><div class="row"><h2>同轮结算对照</h2>${select('cmpRound',Array.from({length:count},(_,i)=>[i+1,'第 '+(i+1)+' 轮']),round,'mini')}</div>
  <div class="stats">${fields.map(([k,title])=>{
   let max=Math.max(1,Math.abs(x[k]),Math.abs(y[k]))
   return `<div class="pairStat"><b>${title}</b> <span class="mut">Δ ${signed(y[k]-x[k])}</span>${[x[k],y[k]].map((v,i)=>`<div class="row"><span>${i?'B':'A'}</span><b>${fmt(v)}</b></div><div class="meter ${i?'b':''}"><div style="width:${100*Math.abs(v)/max}%"></div></div>`).join('')}</div>`
  }).join('')}</div>
  ${note('条长表示绝对数值，正负以数字为准。相同种子并不能隔离所有采样波动。')}
  ${table(['买方','A 实收','B 实收','到货差','A 自付','B 自付','A 毛利','B 毛利'],x.buyers.map((t,i)=>{let u=y.buyers[i];return[esc(who(a.config,t.id)),fmt(t.quantity),fmt(u.quantity),signed(u.quantity-t.quantity),fmt(t.paid),fmt(u.paid),fmt(t.profit),fmt(u.profit)]}))}
  ${note('A 共付对象为 '+who(a.config,x.aid)+'，B 共付对象为 '+who(b.config,y.aid)+'。毛利按各自实际补后金额计算。')}${note(protocol(a.config)+'　·　缺口以采购数量计，逐家求和。收入只计目标内到货。')}</section>
  ${typeof renderCounter==='function'?renderCounter(cmp,round):''}`
 }
 let diff=[]
 for(let i=h.count;i<Math.max(a.events.length,b.events.length);i++){
   let x=a.events[i],y=b.events[i],e=x||y
   if(x&&y&&Market.same(x.action,y.action)&&x.source===y.source&&x.call?.model_id===y.call?.model_id&&Market.same(x.ledger,y.ledger)&&x.strategy===y.strategy)continue
   let show=z=>z?esc((z.call?(z.call.model_id==='q3'?'4B':'0.5B')+' · ':sourceName(z)+' · ')+z.summary)+textLimit(z):'尚未提交'
   diff.push(`<tr><td>${i+1} · ${esc(e.actor||'结算')}</td><td class="wrap">${show(x)}</td><td class="wrap">${show(y)}</td></tr>`)
 }
 main.innerHTML+=`<section class="paper pad mt"><h2>发生变化的步骤</h2>${note('逐步比较模型、行动来源、结构化动作和账本。含指定动作试算时，来源变化也单独列出。')}${diff.length?`<div class="scroll"><table><thead><tr><th>步号与角色</th><th class="wrap">A　${esc(a.name)}</th><th class="wrap">B　${esc(b.name)}</th></tr></thead><tbody>${diff.join('')}</tbody></table></div>`:'<p>目前已提交的动作和账本相同。</p>'}</section>`
 $('ca').onchange=e=>goCompare(e.target.value)
 $('cb').onchange=e=>goCompare(a.id,e.target.value)
 if($('cmpRound'))$('cmpRound').onchange=e=>{cmpRound=+e.target.value;comparePage()}
}
function resolvePair(){
 let s=byId(left)||D.sessions.find(x=>x.parent)||D.sessions[0]
 if(!s)return false
 let t=byId(right)
 if(!t||t.id===s.id||t.root!==s.root){
  if(s.parent&&byId(s.parent)){t=s;s=byId(s.parent)}
  else t=D.sessions.find(x=>x.id!==s.id&&x.root===s.root)
 }
 left=s.id;right=t?.id||'';return !!t
}
function setNav(){
 document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.act===view))
}
async function refresh(){
 const mine=++req,was=D.session
 let data=await api('state'+(view==='room'?'?id='+encodeURIComponent(key):''))
 if(req!==mine)return
 D=data;serial=data.serial;setNav()
 if(view==='home'){if($('history')){historyList();$('runCount').textContent='　'+D.sessions.length}else home()}
 if(view==='room'){
   if(busy(D.session)&&replayTimer)stopReplay()
   if(was?.id!==key&&byId(key)?.example)replayCut=D.session.events.findIndex(e=>e.ledger)+1
   if(was?.id!==key||was?.version!==D.session.version||!$('arena')||!busy(D.session))room()
 }
 if(view==='compare'){
   let out=resolvePair()?await api('compare?id='+left+'&other='+right):null
   if(req!==mine)return
   cmp=out;comparePage()
 }
}
async function navigate(next,id='',other='',push=true){
 stopReplay();closePop();$('toast').classList.remove('show');lens='archive';view=next;key=id;restoreBreaks();chartRound=0;replayCut=null;cmpRound=0
 if(view==='room')last=key
 if(view==='compare'){left=id;right=other}
 main.innerHTML='<div class="empty">载入中…</div>'
 try{await refresh()}catch(e){if(view==='home')throw e;announce(e.message);return navigate('home','','',false)}
 if(view==='room'&&byId(key)?.example&&replayCut===null){replayCut=D.session.events.findIndex(e=>e.ledger)+1;room()}
 if(push)history.pushState(null,'',view==='room'?'#room/'+key:view==='compare'?'#compare/'+left+'/'+right:'#home')
 window.scrollTo(0,0)
}
const goRoom=id=>navigate('room',id),goCompare=(a,b='')=>navigate('compare',a||'',b)
async function route(){
 let [v,x,y]=location.hash.slice(1).split('/')
 if(v==='trial'){await navigate('room',publicRecords.sessions[0].id,'',false);return trialDialog(1)}
 if(!['room','compare'].includes(v)||!/^[a-f0-9]{16}$/.test(x||''))return navigate('home','','',false)
 await navigate(v,x,/^[a-f0-9]{16}$/.test(y||'')?y:'',false)
 if(v==='room'&&view==='room'&&/^\d{1,3}$/.test(y||''))move(Math.min(+y,D.session.events.length))
}
async function commit(op,data={},notice=''){
 if(submitting)return
 submitting=true
 try{
  let origin=key
  const result=await api(op,op==='create'?data:{id:key,version:D.session.version,...data})
  closePop()
  if(op==='fork'||op==='create'||op==='trial'){breaks=['policy'];await goRoom(result.id)}
  else if(key===origin){replayCut=null;await refresh()}
  if(notice)announce(notice)
 }finally{submitting=false}
}
async function handle(op,v){
 let r=D.session
 switch(op){
  case 'home':return navigate('home')
  case 'room':{let id=D.busy||last||D.sessions.find(s=>!s.parent)?.id;if(id)return goRoom(id);return startEditor(info.templates[0])}
  case 'open':return goRoom(v)
  case 'example':case 'exampleCompare':{
    const [base,branch]=examplePair(),id=base?.id
    if(!id)throw new Error('示例文件加载失败，请刷新页面。')
    return op==='example'?goRoom(id):goCompare(id,branch?.id)
  }
  case 'compare':return goCompare(v||key||last)
  case 'comparePair':return goCompare(byId(v).parent,v)
  case 'swap':return goCompare(right,left)
  case 'new':return startEditor(info.templates[3])
  case 'models':return models()
  case 'preset':return startEditor(info.templates[+v])
  case 'copy':return startEditor((await api('state?id='+v)).current)
  case 'copyAt':return startEditor(configAt(r,Number(v)))
  case 'editCopy':return startEditor(D.current)
  case 'exportDraft':readEditor();return download(draft.name+'-场景',draft)
  case 'exportConfig':return download(r.name+'-第'+v+'步配置',configAt(r,Number(v)))
  case 'export':return download(r.name+'-浏览器记录',{format:'public-browser-1',session:r})
  case 'clear':if(confirm('清除本标签页中的全部自建场次及分支？四份示例会保留。')){await api('clear',{});last='';filter='';await navigate('home');announce('自建场次已清除。')}return
  case 'quick':await goRoom(examplePair()[0].id);return trialDialog(1)
  case 'trial':return trialDialog(Number(v))
  case 'trialSave':return commit('trial',trialInput(),'试算分支已保存，原场次未改变。')
  case 'trialReset':return trialDialog(+$('tryRound').value)
  case 'import':$('importFile').click();return
  case 'close':return closePop()
  case 'tab':readEditor();if(+v===2)await api('validate',{config:draft});editorTab=+v;return editor()
  case 'add':case 'remove':case 'applyModels':case 'role':return modifyRoles(op,v)
  case 'create':return commit('create',{config:draft},'场景已保存')
  case 'start':stopReplay();return commit('start',{mode:v==='pace'?stepMode:v,breaks})
  case 'pause':return commit('pause')
  case 'lens':lens=v;room();return
  case 'replayFirst':stopReplay();move(0);return playReplay()
  case 'play':return playReplay()
  case 'cursor':case 'stage':return move(+v)
  case 'follow':return move(r.events.length)
  case 'breaks':return breakForm()
  case 'clearBreaks':document.querySelectorAll('input[name=pause]').forEach(x=>x.checked=false);return
  case 'saveBreaks':breaks=[...document.querySelectorAll('input[name=pause]:checked')].map(x=>x.value);try{sessionStorage.setItem('public-demo-breaks-'+key,JSON.stringify(breaks))}catch{}closePop();room();return
  case 'fork':return beginChange(true,v===''?null:+v)
  case 'change':return beginChange(false)
  case 'commitPatch':{
    let patch=collectPatch(),x=editPatch
    if(!x.reason&&Object.keys(patch).length)throw new Error('请填写干预说明。')
    return commit(x.fork?'fork':'change',{patch,cut:currentCut,reason:x.reason,name:x.name,version:x.version},x.fork?'已创建独立分支，原场次保持不变。':'干预已记入场次。')
  }
  case 'manual':return manual()
  case 'sendManual':{
    let action=Object.fromEntries(manualEdit.fields.map((f,i)=>[f.key,readValue($('m-'+i))]))
    return commit('manual',{action,reason:$('reason').value.trim(),version:manualEdit.version},'已手动接管该步。')
  }
  case 'event':return eventDetail(+v)
  case 'actor':return roleDetail(v,atStep())
  case 'details':return sceneDetails()
  case 'history':return traceHistory()
  case 'preview':return modal('下一步 · '+who(D.current,D.next.actor),messages(D.task.messages)+note('提交前预览。若改变参数，本步输入将重新生成。'),button('close','关闭'))
  case 'expand':{
   const n=replayCut??r.events.length
   modal('第 '+n+' 步 · 交互舞台','<div class="arena" id="largeArena"></div>','',true)
   pop.style.width='min(1280px,96vw)'
   renderArena($('largeArena'),configAt(r,n),r.events.slice(0,n),D.plan[n]||null,busy(r)&&replayCut===null,id=>roleDetail(id,n))
   return
  }
 }
}
document.addEventListener('click',e=>{
 let btn=e.target.closest('button[data-act]');if(!btn||btn.disabled)return
 if(btn.dataset.act!=='expand')pop.style.width=''
 handle(btn.dataset.act,btn.dataset.v??'').catch(fail)
})
window.addEventListener('popstate',()=>route().catch(fail))
function strategyTip(){
 const field=$('a-model')
 if(field)field.onchange=()=>{
  const a=editorTab===1&&el('.roster')?actor(draft,selected):actor(editPatch.config,changeAgent)
  el('small',field.parentElement).textContent=Workshop.strategy(a.kind,field.value)
 }
}
function trialInput(){
 const round=Number($('tryRound').value),buyer=$('tryBuyer').value
 const budget=readValue($('tryBudget')),aid=$('tryAid').value
 const order=Object.fromEntries(Market.roles(D.session.config,'S').map(s=>['向'+s.id,readValue($('try'+s.id))]))
 return {round,buyer,budget,aid,order}
}
function trialDialog(round){
 const r=D.session,rounds=r.events.slice(0,atStep()).filter(e=>e.ledger).map(e=>e.round)
 if(!rounds.includes(round))throw Error('请先选择已结算的轮次。')
 const ledger=r.events.find(e=>e.ledger&&e.round===round).ledger
 const c=Market.current(r,r.events.findIndex(e=>e.round===round&&e.stage==='policy'))
 const buyers=Market.roles(c,'B'),options=buyers.map(b=>[b.id,b.id+' '+b.name])
 const shown=buyers.at(-1).id
 const input=`<div class="callout">保留原始报价、其他企业订单及所有已公开消息，替换指定买方的订单或财政条件。数值实时重算，不重新询问模型。</div>
 <div class="tryBox">${field('结算轮次',select('tryRound',rounds.map(n=>[n,'第 '+n+' 轮']),round))}${field('调整买方',select('tryBuyer',options,shown))}
 ${field('共付额度（点）',num('tryBudget',c.fund,0,100))}${field('共付对象',select('tryAid',[[Market.none,Market.none],...options],ledger.aid))}
 <div id="tryList" class="full formgrid"></div></div><div id="tryResults" class="trialResults" aria-live="polite"></div>`
 modal('改单试算 · '+r.config.product,input,`<div class="line">${button('close','关闭')}${button('trialReset','恢复原单','link sm')}</div>${button('trialSave','保存为分支 →','pri')}`,true)
 const update=()=>{
   const disabled=$('tryBudget').valueAsNumber===0
   $('tryAid').disabled=disabled
   if(disabled)$('tryAid').value=Market.none
   const ok=Array.from(document.querySelectorAll('.tryBox input')).every(x=>x.value!==''&&x.checkValidity())
   const save=el('[data-act=trialSave]');save.disabled=true
   if(!ok){$('tryResults').textContent='请输入范围内的整数。';return}
   try{
     const x=trialInput(),child=Workshop.trial(r,x),next=child.events.at(-1).ledger
     const who=l=>l.buyers.find(b=>b.id===x.buyer),left=who(ledger),right=who(next)
     const changes=[['本方实收',left.quantity,right.quantity],['本方毛利',left.profit,right.profit],['市场缺口',ledger.gap,next.gap],['财政实付',ledger.subsidy,next.subsidy]]
     const delta=n=>Math.abs(n)<.0005?'0':(n>0?'+':'')+fmt(n,3)
     $('tryResults').innerHTML=`<div class="row"><h3>原单与试算</h3>${tag(x.buyer+' · '+actor(c,x.buyer).name)}</div>
       ${table(['指标','原单','试算','变化'],changes.map(([k,a,b])=>[k,fmt(a,3),fmt(b,3),delta(b-a)]))}
       <small>缺口按所有企业未满足的需求相加。试算中的订单先受预算约束，再参与按比例配给。试算仅解释账本，不代表下一次模型选择。</small>`
     save.disabled=false
   }catch(e){$('tryResults').textContent=e.message}
 }
 const orders=()=>{
   const id=$('tryBuyer').value
   const prior=r.events.find(e=>e.round===round&&e.actor===id&&e.stage==='order').action
   $('tryList').innerHTML=Market.roles(c,'S').map(s=>{
     let prev=ledger.sellers.find(x=>x.id===s.id)
     return field(s.id+' '+s.name+' · 申报数量',num('try'+s.id,prior['向'+s.id],0,300),'百单位价 '+prev.price+' · 供量 '+prev.offered)
   }).join('')
   update()
 }
 $('tryBuyer').onchange=orders
 $('tryRound').onchange=e=>trialDialog(+e.target.value)
 el('.tryBox').oninput=update
 orders()
}

async function boot(){
 info=await api('hello')
 await route()
}
boot().catch(e=>{main.innerHTML=`<div class="paper empty">${esc(e.message)}<p>请检查浏览器是否支持本地脚本与离线存储。</p></div>`})
