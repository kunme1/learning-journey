'use strict'
const $=id=>document.getElementById(id), f=(x,d=3)=>Number(x).toFixed(d), pct=x=>f(100*x,2)+'%'
const table=(titles,rows)=>'<div class="scroll"><table><thead><tr>'+titles.map(t=>'<th>'+t+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(t=>'<td>'+t+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
const opts=(arr,key)=>arr.map(([v,n])=>`<option value="${v}" ${v===key?'selected':''}>${n}</option>`).join('')
const govt={none:'不拨付',B1:'压榨厂',B2:'小型厂',R:'待复核'},short={none:'无',B1:'压',B2:'小'}
const template=(t,d)=>`<section class="surface"><h2>${t}</h2>${d}</section>`
const shortOrder=ls=>ls.map(v=>short[v]).join('')
const fullOrder=ls=>ls.map(v=>govt[v]).join('、')
let group='q3',idx=2,caseId='1021-210',strategy='orders'
function order(){
 const data=LAB.orders.models[group],r=data.rows[idx],q=data.summary
 const designs=[['fixed','固定顺序'],['balanced','平衡顺序']]
 const report=z=>table(['六票方案','分歧率','待复核率','缺口损失区间'],designs.map(([k,n])=>[n,pct(z[k].D),pct(z[k].review),f(z[k].low)+' – '+f(z[k].high)]))
 const list=LAB.orders.orders, matrix=`<table class="matrix"><thead><tr><th>种子</th>${list.map(a=>'<th title="'+fullOrder(a)+'">'+shortOrder(a)+'</th>').join('')}</tr></thead><tbody>${r.grid.map((row,i)=>'<tr><th>'+r.seeds[i]+'</th>'+row.map((a,j)=>`<td><button class="${a}" data-pair="${i},${j}" aria-label="种子 ${r.seeds[i]}，顺序 ${fullOrder(list[j])}，选择 ${govt[a]}">${short[a]}</button></td>`).join('')+'</tr>').join('')}</tbody></table>`
 const counts=['none','B1','B2','R'].map((k,i)=>[govt[k],r.fixed.count[i]+' / 6',r.balanced.count[i]+' / 720',k==='R'?'待定':f(r.outcomes[k].gap)])
 $('stage').innerHTML=`<div class="kicker">政府裁决　 /　 两模型配对实验</div><h1>同样问六次，换个顺序有用吗？</h1><p class="lead">在 18 个既有开局中，保留媒体原话和公开报价，让每个模型在六个种子下逐一回答六种排列。每格都是一次独立提交的请求。点击格子查看候选顺序与对应市场缺口。</p>
 <div class="controls"><label>模型<select id="model">${opts(Object.entries(LAB.orders.models).map(([k,d])=>[k,d.label]),group)}</select></label><label>开局<select id="case">${opts(data.rows.map((x,k)=>[k,x.id]),idx)}</select></label><button id="next">下一开局</button><button id="same">看缺口相同的反例</button></div>
 <div class="two">${template('政府的 36 次选择','<div class="legend"><span style="--chip:#106560">压榨厂</span><span style="--chip:#f7c17e">小型厂</span><span style="--chip:#cdd5df">无拨付</span></div>'+matrix+'<div id="inspect" class="note" aria-live="polite"></div>')}
 ${template('这一局的六票结果',table(['裁决','固定顺序','平衡顺序','缺口'],counts)+'<p class="quiet">固定顺序取矩阵中的一列。平衡顺序每行、每列各取一格，共有 720 种配法。得票最多的选项胜出，最高票并列则待复核。</p><br>'+report(r)+(r.id==='2803-201'?'<p class="result">三个方案的缺口都是 3.333 点。不拨付时支出为零，拨给任一家均支出 5 点。选得一致，未必能减少缺口。</p>':'')+'<p class="quiet">缺口取自同一开局的三个旧政策分支。待复核时，分别按最小和最大缺口计算边界。</p>')}</div>
 <section class="surface"><h2>${data.label} 的 18 局汇总</h2>${report(q)}
 <p>仅换选项顺序时，${q.orderChanges} / 1,620 对改选。仅换种子时，${q.seedChanges} / 1,620 对改选。平衡后有 ${q.perMarketD[0]} 局分歧减少，${q.perMarketD[1]} 局持平，${q.perMarketD[2]} 局增加。</p>
 <p class="result">${q.primary?'分歧率下降，待复核率没有增加，达到预设的稳定性条件。':'分歧率和待复核率没有同时满足预设条件。'}${q.smallerLoss?'平衡组的损失上界低于固定组下界。':'损失区间不支持平衡组稳健地缩小了市场缺口。'}</p>
 ${group==='q3'?'<p>按既有系统的默认顺序投六票，与平衡方案在全部 18 局逐一相同。两者均有 13 局选压榨厂、5 局选小型厂。上表的固定组平均了六种顺序，不能把平均差异当成替换当前默认设置后的收益。</p>':'<p>平衡组有 1,214 / 12,960 种配法需要复核。超过固定组的 10 / 108，增幅约为 0.11 个百分点。该差异只描述本次配法，不能解释为模型规模的因果效应。</p>'}
 <details><summary>分歧率和损失如何计算</summary><p>从同一方案的全部配法里有放回地抽两次，结果不同的概率为 1 减去各结果占比的平方和。待复核也算一种结果，因此必须同时看待复核率。每个开局分别计算，最后等权平均。</p>
 <p>损失等于选中分支的三厂平均缺口，减去该局三个分支中的最小值，单位为缺口指数点。对照只复用旧的企业响应，没有重问买方。更换政府模型不代表其他所有角色也换了模型。720 种配法共用同一批结果，不能视作独立样本。</p></details></section>`
 $('same').onclick=()=>{group='q3';idx=LAB.orders.models.q3.rows.findIndex(a=>a.id==='2803-201');order()}
 $('model').onchange=e=>{group=e.target.value;order()};$('case').onchange=e=>{idx=+e.target.value;order()};$('next').onclick=()=>{idx=(idx+1)%18;order()}
 document.querySelectorAll('[data-pair]').forEach(b=>b.onclick=()=>{
  document.querySelector('.matrix .chosen')?.classList.remove('chosen');b.classList.add('chosen')
  const [i,j]=b.dataset.pair.split(',').map(Number),a=r.grid[i][j]
  $('inspect').innerHTML=`种子 ${r.seeds[i]}　候选顺序为${fullOrder(list[j])}。<br>裁决为<b>${govt[a]}</b>，分支平均缺口 ${f(r.outcomes[a].gap)}，财政支出 ${f(r.outcomes[a].cost)}。`
 })
 document.querySelector('[data-pair]').click()
}
function historyView(){
 const h=LAB.history, recs=h.rows,r=recs.find(a=>a.id===caseId)
 const names={orders:'模型原单',carry_order:'沿用份额',switch_order:'比例切换',witness:'事后整数方案'}
 const bids=strategy.endsWith('_order')?Array(3).fill(r[strategy]):r[strategy]
 const a=r.prices.map(p=>p/100)
 const raw=bids.map((row,i)=>{const bill=row.reduce((s,q,k)=>s+q*a[k]*h.burden[k],0);return row.map(q=>q*(bill?Math.min(1,h.buyer_cash[i]/bill):1))})
 const x=a.map((price,k)=>price*Math.min(r.supply[k],raw.reduce((s,row)=>s+row[k],0)/3))
 const error=x.map((v,k)=>Math.abs(v-h.target[k])),loss=error.reduce((s,t)=>s+t,0)
 let scores=[['模型原单',r.model],['沿用份额',r.carry],['比例切换',r.switch],['整数方案',r.upper],['连续下界',r.lower]]
 const max=Math.max(...scores.map(z=>z[1]),.001)
 const bars=scores.map(([n,v],i)=>`<div class="barrow"><div class="bhead"><span>${n}</span><b>${f(v)}</b></div><div class="track"><i style="--c:${['#07595c','#6c8891','#4a9187','#b86c28','#d8a776'][i]};width:${v*100/max}%"></i></div></div>`).join('')
 const mean=k=>recs.reduce((s,r)=>s+r[k],0)/recs.length
 $('stage').innerHTML=`<div class="kicker">大豆贸易　 /　 2018 年第四季度</div><h1>市场能重现历史进口额吗？</h1><p class="lead">美国、巴西与其他来源的进口额之和在基期记为 100。固定末轮报价与供量，先问即使三家采购商一起改变订单，分来源货值最多能接近历史到什么程度。</p><div class="controls"><label>复验开局<select id="hcase">${opts(recs.map(k=>[k.id,k.id]),r.id)}</select></label><button id="limit">查看巴西停供案例</button></div>
 <div class="two">${template('切换订单并重新结算',`<div class="buttons">${Object.entries(names).map(([k,n])=>'<button data-strat="'+k+'" aria-pressed="'+(strategy===k)+'">'+n+'</button>').join('')}</div>${table(['来源','供量','报价','历史货值','模拟货值','绝对差'],h.origins.map((n,k)=>[n,r.supply[k],r.prices[k],f(h.target[k]),f(x[k]),f(error[k])]))}<div class="large">三项绝对差合计 <b id="l1">${f(loss)}</b></div>${table(['整数申报',...h.origins],bids.map((b,i)=>[['储备商','压榨厂','小型厂'][i],...b]))}<p class="quiet">${strategy==='witness'?'这组申报使用了结果期数据，只能给出最小误差的可行上界。':'两条规则仅用基期显示的份额、当前价格和停供情况。各买家先按现金约束缩单，再按供量配给。'}</p>`)}
 ${template('各方案的分来源货值误差',bars+`<div class="result">整数订单的最小误差介于 <b>${f(r.lower)} 和 ${f(r.upper)}</b> 之间。${r.lower>.00001?'即使允许连续申报，也无法完全重现历史。':'连续下界为零，仍须看整数申报能否达到。'}</div>`)}</div>
 <section class="surface"><h2>同一大豆事件的 18 个复验开局</h2>
 <p class="big">${recs.filter(a=>a.lower>1e-8).length} / 18 局在连续放宽后仍不能匹配</p>
 <p>模型原单的平均货值误差为 ${f(mean('model'))}，比例切换为 ${f(mean('switch'))}，后者在 ${recs.filter(a=>a.switch<a.model).length} 局误差更小。但若只看进口总额，模型的平均绝对误差为 19.441，低于比例切换的 20.415。</p>
 <details><summary>计算边界与数据来源</summary><p>将每笔整数订单放宽为 0 至 120 的连续变量，保留现金、税费、来源容量和单笔上限，用两次最大流求下界。将连续解各项分别取上下整数后，按真实协议重算至多 512 组订单，同时比较原单与两条可执行规则，取最低误差作为可行上界。</p><p>比例切换把第一来源份额按原比例分给其余两处。基期为 2017 年第四季度，结果期为 2018 年第四季度。历史金额来自 <a class="link" href="https://comtradeplus.un.org/">联合国 Comtrade</a>。上下界使用事后目标，只说明在这些约束下能否匹配，无法识别政策的因果效应。</p></details></section>`
 $('hcase').onchange=e=>{caseId=e.target.value;historyView()};$('limit').onclick=()=>{caseId='1021-210';historyView()}
 document.querySelectorAll('[data-strat]').forEach(b=>b.onclick=()=>{strategy=b.dataset.strat;historyView()})
}
function reading(){
 $('stage').innerHTML='<div class="kicker">研究依据</div><h1>论文改变了哪些实验设计？</h1><p class="lead">各节区分已有方法和本项目的具体实现。点击题名可读论文原文。</p>'+LAB.papers.map(([name,who,url,note])=>`<article class="paper"><div><a href="${url}" rel="noreferrer" target="_blank">${name}</a><span class="quiet">${who}</span></div><p>${note}</p></article>`).join('')
}
function route(){
 let tab=location.hash.slice(1);if(!['order','history','reading'].includes(tab))tab='order'
 document.querySelectorAll('.linkbar a').forEach(x=>x.hash==='#'+tab?x.setAttribute('aria-current','page'):x.removeAttribute('aria-current'))
 ;({order,history:historyView,reading})[tab]();window.scrollTo(0,0)
}
window.addEventListener('hashchange',route);route()
