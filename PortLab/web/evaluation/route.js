'use strict'
function route(){
 const [token,...params]=location.hash.slice(1).split('/')
 const tab=Object.hasOwn(views,token)?token:'market'
 all('#tabs a').forEach(a=>a.hash==='#'+tab?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'))
 document.title=elTitle(tab)+' · PortLab 评测中心'
 if(typeof EVALUATION==='undefined'||!EVALUATION[tab]){
   $('stage').innerHTML='<p class="empty">未读到这组评测数据。请检查评测目录中的 dataset.js。</p>';return
 }
 const missing=()=>{
   $('stage').innerHTML=`<section class="empty"><h2>此链接指向的记录未收录</h2><p>当前数据中找不到指定的场次、席位或评测项。</p><a class="inline" href="#${tab}">返回${elTitle(tab)} →</a></section>`
   window.scrollTo(0,0)
 }
 let section='',view=params.join('/')
 if(tab==='failures'&&params[0]==='blind'){section='blind';view=''}
 else if(tab==='failures'&&params[0]&&!EVALUATION.failures.rules.some(r=>r.id===params[0]))return missing()
 if(tab==='load'&&params[0]){
   if(!EVALUATION.load.rows.some(r=>[r.kind,r.sessions,r.clients].join('-')===params[0]))return missing()
   if(params[1]&&!['p50','p95','p99','rate'].includes(params[1]))return missing()
 }
 if(tab==='market'||tab==='models'){
   const [id,second,third,part]=params
   const run=EVALUATION.market?.runs.find(r=>r.id===id)
   if(id&&!run)return missing()
   if(tab==='market'&&['ceiling','compare','joint','shops','shares','control','losses'].includes(second)){
     if(second==='ceiling'&&!run?.sensitivity)return missing()
     if(second==='control'&&!EVALUATION.market.control?.runs.some(r=>r.matches.includes(id)))return missing()
     if(second==='joint'&&!EVALUATION.market.joint?.some(j=>j.key===id))return missing()
     if(third&&(second!=='ceiling'||!['2','5','10','null'].includes(third)))return missing()
     section=second
     view=id
   }else{
     if(second&&!run?.agents.some(a=>a.id===second))return missing()
     if(tab==='market'&&second){
       if(third&&!/^[1-6]$/.test(third))return missing()
       if(part&&!['bill','ledger','loss','orders'].includes(part))return missing()
       section=part||'ledger'
     }
     if(tab==='models'&&third&&!Object.hasOwn(run?.agents[0]?.metrics||{},third))return missing()
   }
 }
 views[tab](view,section==='ceiling'?params[2]:null)
 const target=section&&$(section)
 if(section&&!target)return missing()
 if(target){
   if(target.tagName==='DETAILS')target.open=true
   target.scrollIntoView({block:'start'})
 }else window.scrollTo(0,0)
}
function elTitle(tab){return all('#tabs a').find(a=>a.hash==='#'+tab).textContent}
function recordHash(value){
 if(!/^[a-zA-Z0-9_\/-]+$/.test(value))return
 history.replaceState(null,'','#'+value)
}
addEventListener('hashchange',route)
route()
