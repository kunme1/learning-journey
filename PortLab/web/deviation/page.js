'use strict'
;(()=>{
 const {buyers,cases,inspect,apply,settle,width,limit}=PortDeviation
 const P=[[0,84],[0,0],[0,63]]
 const Q=[[117,59],[38,59],[125,118]]
 const $=id=>document.getElementById(id)
 const all=selector=>[...document.querySelectorAll(selector)]
 const fmt=n=>Math.abs(n)<0.0005?'0.000':n.toFixed(3)
 const gain=n=>n===0?'0.000':n<0.0005?n.toExponential(2):fmt(n)
 const plus=n=>Math.abs(n)<0.0005?'0.000':(n>0?'+':'')+fmt(n)
 const pretty=order=>order.join('<b> / </b>')
 const orderText=order=>order.join(' / ')
 const td=xs=>'<tr>'+xs.map(x=>'<td>'+x+'</td>').join('')+'</tr>'
 const cash=x=>x.toFixed(2)
 const scoreName=()=>metric==='profit'?'毛利':'实收'
 const unit=()=>metric==='profit'?'点':'单位'
 const press=(selector,get)=>all(selector).forEach(b=>b.setAttribute('aria-pressed',String(get(b))))
 let seed=0,metric='profit',player=2,stack=[],s,base,trial,cycle=-1
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
 const labelCase=()=>seed===3?'P · 毛利均衡':seed===2?'Q · 到货构造例':seed===1?'B · 撤单分支':'A · 原局'
 function reload(origin,goal){
   seed=origin;metric=goal;stack=[]
   const initial=seed===3?P:seed===2?Q:cases[seed].orders
   base=inspect(initial,metric)
   add(initial,labelCase(),base)
 }
 function add(orders,label,known=null){
   s=known||inspect(orders,metric)
   cycle=stack.findIndex(r=>same(r.orders,orders))
   stack.push({label,orders:s.orders,max:s.max,total:s.sum,gap:s.ledger.gap,profit:s.ledger.profit,cycle})
   render()
 }
 function restore(n){
   stack.length=n+1
   const to=stack[n]
   cycle=to.cycle
   s=inspect(to.orders,metric)
   render()
 }
 function render(){
   const profit=metric==='profit',m=scoreName(),moved=stack.length>1
   press('[data-case]',b=>+b.dataset.case===seed)
   press('[data-goal]',b=>b.dataset.goal===metric)
   $('question').textContent=profit?'别人不动，我能多赚多少？':'别人不动，我能多收多少货？'
   $('origin').textContent=labelCase()+'　/　'+(moved?'复验 '+(stack.length-1):seed>=2?'假设订单':'实录订单')
   $('metricHeading').textContent=m+'变化'
   $('buyers').innerHTML=s.reports.map((r,i)=>{
     const buyer=buyers[i]
     return `<div class="lineup"><strong>${buyer.name}<small>${buyer.id}</small></strong>
       <div class="orders"><span class="pair">${pretty(s.orders[i])}</span><span class="pair active">${pretty(r.order)}</span></div>
       <span class="best"><span class="from">${fmt(r.score)}</span><span class="to">${fmt(r.optimal)}</span></span>
       <button data-apply="${i}" ${r.gain===0?'disabled':''} aria-label="只改${buyer.name}的订单">${r.gain===0?'已最优':'只改这家'}</button></div>`
   }).join('')
   $('applyAll').disabled=s.stable
   $('reset').disabled=$('undo').disabled=!moved
   $('gainHeading').textContent='单方最大'+m+'增益'
   $('unit').textContent=profit?'金额单位 · 点':'货量单位'
   $('gains').innerHTML=s.reports.map((r,i)=>`<div class="gRow ${s.max>0&&s.max===r.gain?'max':''}"><span>${buyers[i].name}</span><span class="track"><i style="width:${s.max>0?100*r.gain/s.max:0}%"></i></span><b>${gain(r.gain)}</b></div>`).join('')
   $('aggregate').textContent=profit?'总偏离收益':'实收增益之和'
   $('sum').textContent=gain(s.sum)
   $('profit').textContent=fmt(s.ledger.profit)
   $('gap').textContent=fmt(s.ledger.gap)
   $('status').innerHTML=s.stable?`<b class="passed">本轮买方订单稳定。</b> 固定另两家申报，三家都无法再靠单独改单提高${m}。`:
     `<b>仍有改进空间。</b> ${buyers[s.reports.findIndex(r=>r.gain===s.max)].name}单独改报，${m}最多可增加 ${gain(s.max)} ${unit()}。`
   showReading()
   showBounds()
   showHistory()
   showMap()
   $('ledger').innerHTML=s.ledger.rows.map((r,i)=>td([buyers[i].name,buyers[i].cash,buyers[i].demand,cash(r.cost),(100*r.scale).toFixed(2)+'%',fmt(r.flow[0]),fmt(r.flow[1]),fmt(r.paid),fmt(r.income),fmt(r.profit)])).join('')
 }
 function showReading(){
   const profit=metric==='profit',m=scoreName(),n=stack.length-1
   const origin=stack[0],prev=stack[n-1],curr=stack[n]
   if(n){
     const gapChange=curr.gap-prev.gap,profitChange=curr.profit-prev.profit
     const repeated=cycle>=0?'当前订单和步骤 '+cycle+' 完全相同。继续同步改报可能重复这条路径。':''
     $('explain').textContent=curr.label+'后，市场缺口变化 '+plus(gapChange)+'，合计毛利变化 '+plus(profitChange)+' 点。'+repeated+(curr.max===0?'单方偏离增益均为零，结论仅针对当前目标和买方。':'对手的申报可能已经改变，图中是针对新订单重新穷举的结果。')
   }else if(seed===2&&metric==='quantity'){
     $('explain').textContent='这是研究者构造的可行订单，未计入模型样本。三家把全部现金都用在实际到货上，西港刚好交付 78。若三家只追求实收量，没有一家能靠单方面改单拿到更多。'
   }else{
     $('explain').textContent='三条增益都假设另外两家不动。把它们相加得到 '+gain(s.sum)+' '+unit()+'，用于衡量各家偏离当前订单的动机。若三家一起改单，供量要重新分配，实际总'+m+'变化须另算。'
   }
   $('other').textContent=profit?'改看实收量':'改看毛利'
   const result=settle(apply(base)),delta=profit?result.profit-origin.profit:origin.gap-result.gap
   $('contrast').innerHTML=seed===3?
     (profit?'P 是对原局和撤单分支分别同步改报得到的同一组订单。三家都无法再靠单独改单增加毛利，市场缺口仍达 192。':'保留 P 的订单，改用到货量评价，三家均有单独提高实收的空间。切换回毛利目标可复核同一组申报。'):seed===2?
     '该构造例已经达到 <strong>96.661</strong> 的缺口下界。在到货目标下三家都不愿单独改单。若改看毛利，三家都有动力换单。两种目标下的偏离值单位不同，不能直接比较。':
     `从${labelCase()}开始，若三家各自采用针对原对手的最优申报，总${m}实际变化 <strong>${plus(delta)} ${unit()}</strong>，市场缺口从 <strong>${fmt(origin.gap)}</strong> 变为 <strong>${fmt(result.gap)}</strong>。${profit?'这组订单恰好通过复验，但市场短缺加重了。切换到实收量目标，看看复验会有什么不同。':'同时改报后，仍有人可以靠单独改单增加到货。可继续同步改报观察变化，也可以载入一个经过复验的到货组合。'}`
 }
 function interval(t){
   if(!t.ok)return '无可行权重'
   return Number.isFinite(t.high)?'['+t.low.toFixed(6)+', '+t.high.toFixed(6)+']':'θ ≥ '+t.low.toFixed(6)
 }
 function showBounds(){
   $('weights').innerHTML=s.bounds.map((b,i)=>`<div class="weight">
      <h3>${buyers[i].name}<span>可行 θ</span></h3><b class="${b.ok?'':'empty'}">${interval(b)}</b>
      <p>双改进订单 ${b.both.toLocaleString('en-US')} 张</p>
      ${b.both?`<button class="link" data-witness="${i}">查看一张 ↓</button>`:''}</div>`).join('')
   $('inference').innerHTML=s.shared.ok?`三家都能接受的共同权重为 <strong>${interval(s.shared)}</strong>。在这一区间内，没有一家能靠单独换单提高加权得分。`:
     s.bounds.every(b=>b.ok)?'各厂都能找到支持当前单的权重，三个区间却没有交集。允许偏好不同，可以解释这组申报。要求三家采用同一权重就解释不了。':
     s.bounds.every(b=>b.both>0)?'每家都能找到同时提高毛利和实收量的替代单。即使允许三家使用不同的非负权重，也无法用这个目标解释当前申报。':'至少一家没有可行权重。即使允许各厂对到货的偏好不同，也无法用这个目标解释所有订单。'
 }
 function showHistory(){
   $('historyHead').textContent='复算路径 · '+(stack.length-1)+' 次改报'+(cycle>=0?' · 重访步骤 '+cycle:'')
   $('history').innerHTML=stack.map((r,i)=>`<tr class="${i===stack.length-1?'selectedRow':''}"><td>${i}</td><td class="historyOp">${r.label}</td>
   <td>${gain(r.max)}</td><td>${gain(r.total)}</td><td>${fmt(r.profit)}</td><td>${fmt(r.gap)}</td></tr>`).join('')
 }
 const palette=[[80,62,108],[72,107,149],[50,153,142],[151,205,134],[248,233,140]]
 function place(mark,order){
   $(mark).style.left=100*(order[0]+.5)/width+'%'
   $(mark).style.top=100*(limit-order[1]+.5)/width+'%'
 }
 function showMap(order=s.orders[player]){
   press('[data-actor]',b=>+b.dataset.actor===player)
   const r=s.reports[player],b=buyers[player]
   $('heatLabel').textContent=b.name+' · '+scoreName()+'分布'
   $('selected').textContent=b.name+' '+b.id
   $('profile').textContent='现金 '+b.cash+'，需求 '+b.demand+'，每单位售价 '+cash(b.value/100)+'。固定两家对手后，最优申报有 '+r.ties+' 张，代表订单为 '+orderText(r.order)+'。'
   $('low').textContent=fmt(r.min);$('high').textContent=fmt(r.max)
   const ctx=$('map').getContext('2d'),pixels=ctx.createImageData(width,width)
   for(let n=0;n<width;n++)for(let w=0;w<width;w++){
     const v=4*(r.scores[n*width+w]-r.min)/(r.max-r.min||1)
     const j=Math.min(3,Math.floor(v)),t=v-j,k=4*((limit-w)*width+n)
     for(let h=0;h<3;h++)pixels.data[k+h]=palette[j][h]*(1-t)+palette[j+1][h]*t
     pixels.data[k+3]=255
   }
   ctx.putImageData(pixels,0,0)
   place('bestMark',r.order)
   setTrial(order)
 }
 function setTrial(order){
   trial=order.slice()
   $('north').value=$('nVal').value=trial[0]
   $('west').value=$('wVal').value=trial[1]
   preview()
 }
 function preview(){
   place('trialMark',trial)
   const valid=['nVal','wVal'].every(id=>$(id).value!==''&&$(id).checkValidity())
   $('commit').disabled=!valid||same(trial,s.orders[player])
   $('revert').disabled=valid&&same(trial,s.orders[player])
   if(!valid){
     $('previewNote').textContent='每港申报量须为 0 至 300 的整数。'
     $('orderResults').innerHTML=''
     return
   }
   const ledger=settle(s.orders.map((v,i)=>i===player?trial:v)),before=s.ledger.rows[player],after=ledger.rows[player]
   const first=after.scale<1?'现金不足，两笔订单按 '+(100*after.scale).toFixed(2)+'% 核准。':'现金足够，两笔订单全额核准。'
   $('previewNote').textContent='申报金额 '+cash(after.cost)+' 点。'+first+'实际交付为北港 '+fmt(after.flow[0])+'、西港 '+fmt(after.flow[1])+'。'
   const rows=[['本方实收',before.quantity,after.quantity],['本方付款',before.paid,after.paid],['本方毛利',before.profit,after.profit],['市场缺口',s.ledger.gap,ledger.gap]]
   $('orderResults').innerHTML=`<div class="scroll"><table><thead><tr><th>指标</th><th>当前</th><th>试单</th><th>变化</th></tr></thead>
   <tbody>${rows.map(([k,a,b])=>td([k,fmt(a),fmt(b),plus(b-a)])).join('')}</tbody></table></div>`
 }
 function exportRun(){
   const body={
     format:'PortLab-deviation-1',source:seed===3?'profit-equilibrium':seed===2?'constructed':cases[seed].id,round:1,objective:metric,
     note:'仅起始实录来自模型。按固定对手计算单方最优，再同步或分别改报。单位为总毛利点或实际到货数量。',
     suppliers:PortDeviation.suppliers,buyers,profiles:stack,
     final:{...s,reports:s.reports.map(({scores,...rest})=>rest)}
   }
   const text=JSON.stringify(body,(_,v)=>v===Infinity?'Infinity':v,2)
   const a=document.createElement('a')
   a.download='PortLab-'+(seed===2?'Q':seed===1?'B':'A')+'-'+metric+'.json'
   a.href=URL.createObjectURL(new Blob([text],{type:'application/json'}))
   a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
 }
 $('applyAll').onclick=()=>add(apply(s),'三家同时改报')
 $('undo').onclick=()=>restore(stack.length-2)
 $('reset').onclick=()=>restore(0)
 $('export').onclick=exportRun
 $('revert').onclick=()=>setTrial(s.orders[player])
 $('fillBest').onclick=()=>setTrial(s.reports[player].order)
 $('commit').onclick=()=>{
   add(s.orders.map((o,i)=>i===player?trial:o),buyers[player].name+'自选订单')
   $('lab').scrollIntoView()
 }
 function setGoal(goal){reload(seed,goal)}
 $('other').onclick=()=>{setGoal(metric==='profit'?'quantity':'profit');$('lab').scrollIntoView()}
 $('profitCase').onclick=()=>{reload(3,'profit');$('lab').scrollIntoView()}
 $('construct').onclick=()=>{reload(2,'quantity');$('lab').scrollIntoView()}
 all('[data-goal]').forEach(b=>b.onclick=()=>{if(metric!==b.dataset.goal)setGoal(b.dataset.goal)})
 all('[data-case]').forEach(b=>b.onclick=()=>{if(seed!==+b.dataset.case)reload(+b.dataset.case,metric)})
 all('[data-actor]').forEach(b=>b.onclick=()=>{player=+b.dataset.actor;showMap()})
 $('buyers').onclick=e=>{
   const b=e.target.closest('button[data-apply]')
   if(!b||b.disabled)return
   player=+b.dataset.apply
   add(apply(s,player),buyers[player].name+'单独改报')
 }
 $('weights').onclick=e=>{
   const b=e.target.closest('[data-witness]')
   if(!b)return
   player=+b.dataset.witness
   const example=[[25,54],[0,44],[0,63]][player]
   const a=s.ledger.rows[player],r=settle(s.orders.map((v,i)=>i===player?example:v)).rows[player]
   showMap(r.profit>a.profit+1e-9&&r.quantity>a.quantity+1e-9?example:s.bounds[player].witness)
   $('orders').scrollIntoView()
 }
 $('map').onclick=e=>{
   const rect=$('map').getBoundingClientRect(),clamp=x=>Math.max(0,Math.min(limit,Math.floor(width*x)))
   setTrial([clamp((e.clientX-rect.left)/rect.width),limit-clamp((e.clientY-rect.top)/rect.height)])
 }
 ;[['north','nVal'],['west','wVal']].forEach(([slider,num],i)=>{
   $(slider).oninput=()=>{trial[i]=+$(slider).value;$(num).value=trial[i];preview()}
   $(num).oninput=()=>{if($(num).value!==''&&$(num).checkValidity()){trial[i]=+$(num).value;$(slider).value=trial[i]}preview()}
 })
 const params=new URLSearchParams(location.search)
 const tag=params.get('case')
 reload(tag==='Q'?2:tag==='P'?3:tag==='B'?1:0,params.get('goal')==='profit'?'profit':tag==='Q'||params.get('goal')==='quantity'?'quantity':'profit')
})()
