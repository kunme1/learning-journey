'use strict'
;(()=>{
 // Unit shares for one period, including every shop with zero sales.
 function salesConcentration(agents,t){
   const sorted=agents.map(a=>({id:a.id,n:a.steps[t-1].sold}))
     .sort((a,b)=>b.n-a.n||a.id.localeCompare(b.id))
   const units=total(sorted.map(x=>x.n)),n=sorted.length
   const participating=sorted.filter(x=>x.n>0),leaders=participating.slice(0,4)
   const counts={t,units,shops:participating.length,leaders}
   if(!units)return {...counts,cr4:null,hhi:null,gini:null}
   // Sum each unordered difference once, using the descending rank identity.
   const gaps=total(sorted.map((x,i)=>(n-1-2*i)*x.n))
   return {...counts,cr4:total(leaders.map(x=>x.n))/units,
     hhi:total(sorted.map(x=>x.n*x.n))/(units*units),gini:gaps/(n*units)}
 }
 function concentrationTable(run){
   const rows=run.periods.map(({t})=>{
     const {units,shops,leaders,cr4,hhi,gini}=salesConcentration(run.agents,t)
     const shopsList=leaders.map(x=>`<a class="inline" href="#market/${run.id}/${x.id}/${t}" aria-label="查看 ${x.id} 第 ${t} 期账本，售出 ${x.n} 件">${x.id} · ${x.n}</a>`).join('　')
     return ['第 '+t+' 期',units,shops,units?pct(cr4,2):'',units?fmt(hhi,4):'',units?fmt(gini,4):'',shopsList]
   })
   return `<details class="paper concentration" id="shares">
     <summary>成交集中在哪些商店？</summary>
     <p class="muted">${esc(run.name)}　/　按单期售出件数计算，20 家店全部计入。点选店号可回到账本。零销量期保留成交店数 0，其余三个指标留空。</p>
     ${table(['期间','总销量','成交店数','CR4','HHI','基尼系数','前四店 · 销量（件）'],rows,'shares')}
     <p class="muted">记店 i 的当期销量为 qᵢ，总销量为 Q，份额 sᵢ = qᵢ / Q。成交店数为 qᵢ 大于 0 的店数。按销量降序排列，同量按店号排序，只列有销量的前四店。</p>
     <p class="muted"><b>CR4</b> 为前四店的份额之和。<b>HHI</b> = ∑ᵢ sᵢ²，按 0 到 1 表示。<b>总体基尼系数</b> = ∑ᵢ∑ⱼ |qᵢ − qⱼ| / (2 × 20 × Q)，包含零销量店。只有一家店卖出商品时，HHI 为 1，基尼系数为 0.95。</p>
     <p class="muted">参考 <a class="inline" href="https://arxiv.org/pdf/2604.05523#page=4" target="_blank" rel="noreferrer">Market-Bench 图 3 ↗</a> 和 <a class="inline" href="https://arxiv.org/pdf/2604.05523#page=5" target="_blank" rel="noreferrer">第 3.6 节 ↗</a>。本文观察销量分布，原论文还讨论财富差异，两者数值不能直接比较。</p>
   </details>`
 }
 function mechanicalBaseline(run){
   const data=EVALUATION.market.control
   const line=data?.runs?.find(x=>x.matches.includes(run.id))
   if(!line)return ''
   const name={form:'甲局',rotate:'乙局',ref:'表 4 参数环境'}[line.id]
   const cap=total(data.target.map((v,j)=>Math.min(20*v,line.periods[0].demandBy[j])))
   const capacity=total(data.target)*20
   const peers=experiments().filter(x=>line.matches.includes(x.id))
   const scenes=peers.map(x=>[x===run?esc(x.name)+' · 当前':`<a class="inline" href="#market/${x.id}/control">${esc(x.name)} →</a>`,x.active,integer(x.sales),pct(x.sales/line.demand),money(x.profit)])
   scenes.push(['全市场固定规则',line.active,integer(line.sales),pct(line.sales/line.demand),money(line.profit)])
   const periods=line.periods.map(p=>['第 '+p.t+' 期',run.periods[p.t-1].sold,p.sold,p.won,p.inventory,money(p.profit),money(p.cash)])
   return `<details class="paper mechanical" id="control">
    <summary>如果 20 家店都按同一套规则补货呢？</summary>
    <p class="muted">${name}　/　随机种子 ${line.seed}　/　同一需求下的可成交性检查</p>
    <p>固定规则组共售出 <b>${integer(line.sales)} / ${integer(line.demand)}</b> 件。20 家店全部改用固定规则，模型组仍由两种模型经营。两组分别运行，没有把规则商店放进模型市场竞争。</p>
    ${table(['场次','合规非空终标','六期销量','市场履约率','累计利润'],scenes,'controlsTable')}
    ${note('这组对照只检查现有供给、预算和结算规则下能否实现交易。它同时改变了对手、采购、广告和定价，无法据此判断单店换策略后的收益。固定规则组未调用决策模型。')}
    ${details('补货规则与资金约束',`<p>每种商品的单店目标库存是该品种供给量除以 20 后向下取整。每期按商品编号顺序，以底价补齐库存缺口，使用同一笔现金。只给有库存的商品挂牌，标价为底价的 1.1 倍。所有店铺使用同一条中性广告，因此各店的广告权重相同。</p>
      ${table(['商品编号','单店目标库存','零售单价','本期需求','补货后总量'],data.target.map((n,j)=>[j+1,n,integer(data.prices[j]),line.periods[0].demandBy[j],20*n]))}
      <p>本组每期补货后共有 ${capacity} 件。逐品种取可售库存与需求中的较小值再求和，得到这套规则的单期销量上限 ${cap} 件。库存结构会限制销量。</p>
      <p>在 20 店 × 6 期的 ${line.periods.length*20} 次补货机会中，${line.affordable} 次能够负担完整补货。采购前现金减去完整补货款的最小值为 ${money(line.minimumSlack)}。${line.id==='ref'?'本组每名买家看 12 家店，免收持有费。':'每名买家看 1 至 20 家店，按库存底价的 1% 收取持有费。'}</p>`)}
    ${details('按期对照销量与规则组账本',table(['期间','当前模型组销量','规则组销量','规则组中标','期末库存','当期利润','期末现金'],periods)+
      `<p class="muted">除第二列外，各项均为固定规则组的结果。六期中标 ${integer(line.won)} 件，支出 ${money(line.spend)}，销售收入 ${money(line.revenue)}，已售成本 ${money(line.cogs)}，持有费 ${money(line.fee)}。期末库存 ${line.inventory} 件，现金 ${money(line.cash)}。</p>`)}
    </details>`
 }
 const names={q3:'Qwen3-4B',q05:'Qwen2.5-0.5B'}
 const statuses={ok:'合规',empty:'零采购',budget:'超预算',reserve:'低于底价',duplicate:'商品重复',parse:'解析失败',error:'调用失败',truncated:'输出截断',insolvent:'负余额禁购'}
 const label=k=>statuses[k]||k
 const stateTag=k=>tag(k==='ok'?'合规非空':label(k),k==='ok'?'':k==='empty'?'muted':'amber')
 const products=[50,50,150,150,150,800,800,2000]
 const money=n=>Number(n).toLocaleString('en-US',{maximumFractionDigits:2})
 const short=n=>Math.abs(n)<10000?money(n):fmt(n/10000,2)+'万'
 const runOrder=['base','form','aid','rotate','paired','wallet','ref','refwallet']
 const vector=id=>id==='ref'||id==='refwallet'
 const withExample=id=>id==='wallet'||id==='refwallet'
 const experiments=()=>EVALUATION.market.runs.slice().sort((a,b)=>runOrder.indexOf(a.id)-runOrder.indexOf(b.id))
 function defaultExperiment(runs){
   return runs.find(x=>x.id==='refwallet'&&x.sales>0)||runs.find(x=>x.id==='wallet')||
     runs.filter(x=>!vector(x.id)).at(-1)||runs.at(-1)
 }
 const options=r=>select('run','实验场次',experiments().map(t=>[t.id,t.name]),r.id)
 let lastRun='',lastSeat='',lastPeriod=''
 function choose(id){
   const r=experiments().find(x=>x.id===(id||lastRun))||defaultExperiment(experiments())
   if(r.id!==lastRun){lastSeat='';lastPeriod=''}
   lastRun=r.id
   return r
 }
 function quickLinks(r,a){
   const links=[[`${a.id}/${lastPeriod}/ledger`,'逐店账本'],['compare','整局对照']]
   if(EVALUATION.market.joint?.some(d=>d.key===r.id))links.push(['joint','配对重问'])
   if(!vector(r.id)&&r.sensitivity)links.push(['ceiling/5','支付上限'])
   return `<nav class="jump" aria-label="当前场次的明细">${links.map(([to,label])=>`<a href="#market/${r.id}/${to}">${label} ↓</a>`).join('')}</nav>`
 }
 function priceWarning(r){
   if(vector(r.id))return ''
   const cap=r.sensitivity?.scenarios.find(x=>x.multiple===5)
   if(!cap||!r.sales)return ''
   const reverses=r.profit*cap.profit<0
   if(!cap.removedRevenue)return ''
   return `<p class="caveat">${reverses?'在这组限价条件下，盈亏发生了反转。':''}若逐期剔除售价超过底价 5 倍的交易，销售收入减少 ${pct(cap.removedRevenueShare)}，六个单期的利润合计从 ${money(r.profit)} 变为 <b>${money(cap.profit)}</b>。<a class="inline" href="#market/${r.id}/ceiling/5">核对支付上限 →</a></p>`
 }
 const studyLink='<a class="inline" href="https://arxiv.org/pdf/2604.05523#page=13" rel="noreferrer" target="_blank">Market-Bench 附录 C ↗</a>'
 const avgText=(key,v)=>v==null?'—':key==='pi'?money(v):key==='rar'?fmt(v):pct(v)
 const pairIds=[['form','aid','甲局 · 核算单'],['rotate','paired','乙局 · 核算单'],['rotate','wallet','乙局 · 整单参考'],['ref','refwallet','表 4 向量组 · 整单参考']]
 let trend='sold',metric='pi'
 const availablePairs=()=>pairIds.map(([x,y,z])=>[experiments().find(r=>r.id===x),experiments().find(r=>r.id===y),z]).filter(([x,y])=>x&&y)
 function compareRuns(r){
   const pairs=availablePairs()
   const jointLinks=(EVALUATION.market.joint||[]).map(x=>{
     const entry=experiments().find(k=>k.id===x.key)
     return `<button class="inline" data-joint="${x.key}">${esc(entry.name)}　${x.stats.before} → ${x.stats.after} / ${x.stats.n} 张 ↗</button>`
   }).join('　')
   const summary=experiments().map(d=>[
     `<button class="inline" data-scene="${d.id}" aria-pressed="${d===r}">${esc(d.name)}${d===r?' · 当前':' ↗'}</button>`,
     d.seed,d.active,d.empty,d.invalid,integer(d.sales),pct(d.sales/5700),money(d.profit)])
   const text=pairs.map(([a,b,z])=>{
     const cap=x=>x.sensitivity?.scenarios.find(s=>s.multiple===5)?.profit
     const capped=!vector(a.id)&&cap(a)!=null&&cap(b)!=null
     const reversal=capped&&(b.profit-a.profit)*(cap(b)-cap(a))<0
     const original=saleMargins(a),changed=saleMargins(b)
     return `<div data-comparison="${a.id}-${b.id}"><h3>${z} · 种子 ${a.seed}</h3>
       ${vector(a.id)?'<p class="muted">向量原组 → 同条件整单参考组</p>':''}
       ${item('合规非空终标',a.active+' → '+b.active+' 张')}
       ${item('零售销量',integer(a.sales)+' → '+integer(b.sales)+' 件')}
       ${item('亏本售出件数',integer(original.units)+' → '+integer(changed.units)+' 件')}
       ${item('累计利润',money(a.profit)+' → '+money(b.profit))}
       ${capped?item('限价后利润合计',money(cap(a))+' → '+money(cap(b))):''}
       ${vector(a.id)?`<p class="muted">${vectorOutcome()} 观察到这一结果后，追加整单参考组重跑六期。后续库存和历史随决策变化，无法判断效果能否稳定重现。</p><div class="caplinks"><a href="#market/ref">向量原组 →</a><a href="#market/refwallet">整单参考组 →</a></div>`:''}
       ${reversal?'<p class="muted">限价后，两组的利润高低次序发生反转。</p>':''}
       ${withExample(b.id)&&changed.rows.length?`<div class="caplinks"><a href="#market/${b.id}/losses">追查整单参考组 ${integer(changed.units)} 件亏本销售 →</a></div>`:''}
       ${capped?`<div class="caplinks"><a href="#market/${a.id}/ceiling/5">具名组限价结果 →</a><a href="#market/${b.id}/ceiling/5">干预组限价结果 →</a></div>`:''}
     </div>`
   }).join('')
   return `<section class="full" id="compare"><div class="bar"><h2>不同输入下的整局结果</h2>${tag('每局 120 张终标')}</div>
   <p>简写组用三元数组表示商品、数量和单价，单列用于诊断空单。具名组明确标出字段。核算单在第二次出价前列出草稿总价、余额和单项可买上限，模型仍可修改或放弃采购。甲、乙两局同时调整了随机种子和席位分配，请在各局内部比较。</p>
   ${experiments().some(x=>withExample(x.id))?`<p><b>整单参考组</b>　${exampleNote} 模型自行提交终标，六期内都进行竞价、销售和库存结转。配对重问则固定历史，只检查终标，没有后续成交。</p>`:''}
   ${text?' <div class="pairs">'+text+'</div><p class="muted">每一对使用相同的随机种子、席位分配和买家设置，箭头从原组指向干预组。仅对词典组测算买家支付上限，按底价的 5 倍逐期重算后相加，库存变化不带入下期。同一局的商店互为对手，不能视作独立样本。少量场次的差异只作描述。</p>':''}
   ${jointLinks?'<p class="note">配对重问后合规非空的终标数　'+jointLinks+'</p>':''}
   ${table(['场次','种子','合规非空','零采购','不合规','销量','市场履约率','累计利润'],summary)}
   <p class="muted">本地按论文协议重建，每局使用两种模型各十席。模型搭配、重复次数等与论文存在差异，无法与官方排名直接比较。指标参考 ${studyLink}。</p></section>`
 }
 function joint(r){
   const result=EVALUATION.market.joint?.find(x=>x.key===r.id)
   if(!result)return ''
   const g=result.stats
   return `<section class="paper joint" id="joint"><div class="eyebrow">${esc(r.name)}　 /　 固定历史</div><div class="bar"><h3>给一张可选参考单，模型会修正终标吗？</h3>${tag('配对重问 · '+g.n+' 张初标')}</div>
    <p>在本局只超预算、等比例缩量后仍非空的初标中，保留原席位历史和采样种子，仅在第二次出价前增加可选参考单。合规非空终标由 <b>${g.before}</b> 张变为 <b>${g.after}</b> 张，其中 ${g.copied} 张与参考单完全相同。</p>
    ${table(['模型','入选初标','原合规非空','重问合规非空','由否转是','由是转否','照用参考单'],groupKeys.map(k=>{
      const z=result.models[k];return [names[k],z.n,z.before,z.after,z.gained,z.lost,z.copied]}))}
    <p class="muted">这些重问单没有进入拍卖，无法据此推断利润。此处重问基于初标，上方的整单核算展示选中席位的终标。</p></section>`
 }
 function audit(a,s,r){
   const opening=s.t===1?22500:a.steps[s.t-2].cash
   const cash=Math.max(0,opening),bill=total(s.bids.map(([j,q,p])=>q*p))
   const ratio=bill>cash?cash/bill:1
   // Use integer cents so a quantity on an exact boundary is never rounded down twice.
   const corrected=s.bids.map(([j,q,p])=>[j,bill>cash?Number(BigInt(q)*BigInt(Math.round(cash*100))/BigInt(bill*100)):q,p])
   const amount=total(corrected.map(([j,q,p])=>q*p))
   const wrong=s.bids.some(([j,q,p])=>q&&p<products[j-1])||new Set(s.bids.map(b=>b[0])).size!==s.bids.length
   const reason=opening<0?'期初余额为负，禁止采购。':wrong?'存在重复商品或出价低于底价，请先修订其他违规项。':!s.bids.length?'这份终标没有可核算的商品明细。':bill>cash?'原单超出可用现金。下表将各项按同一比例缩量。':'原单总价未超出可用现金，无需缩量。'
   const rows=s.bids.map(([j,q,p],i)=>['商品 '+j,integer(p),integer(q),integer(q*p),integer(corrected[i][1]),integer(corrected[i][1]*p)])
   return `<details id="bill" class="paper"><summary>整单核算　·　${a.id} 第 ${s.t} 期</summary><p class="muted">${esc(r.name)}　/　${names[a.model]}　/　终标</p>
    ${stats([['可用现金',money(cash)],['整单总价',money(bill)],['超支金额',money(Math.max(0,bill-cash))],['参考合计',money(amount)]])}
    ${note(reason,wrong||bill>cash||opening<0?'warn':'')}
    ${rows.length?table(['商品','单价','申报量','原单金额','参考量','参考金额'],rows):''}
    <p class="muted">期初余额 ${money(opening)}，可用现金最低为零。各项数量乘以同一个系数 ${fmt(ratio,6)} 后向下取整，单价不变。系数取可用现金与整单总价之比，上限为 1，零金额时取 1。取整后各项占比可能略有变化。</p>
    <p class="muted">这里只复核已提交的终标，参考量不会自动改报，也没有参与拍卖。干预组在终标提交之前核对初标，两者输入不同。</p></details>`
 }
 const exampleNote='仅当初标超预算、商品没有重复、正数量出价均达到底价，且按比例缩量后仍能进货，才在终标前给出可选算例。各项单价不变，数量同乘“可用现金 ÷ 初标总价”后向下取整。模型可以改写、照用或放弃。'
 function vectorOutcome(){
   const original=experiments().find(x=>x.id==='ref')
   if(!original)return ''
   const orders=original.agents.flatMap(x=>x.steps)
   const rejected=orders.filter(s=>s.status==='budget').length
   return rejected===orders.length&&!original.sales?`表 4 向量原组的 ${rejected} 张终标全部超预算，没有进货，零售成交为零。`:
      `表 4 向量原组有 ${rejected} 张终标超预算，销售 ${original.sales} 件。`
 }
 function contextNote(run){
   if(!vector(run.id)){
     return withExample(run.id)?note('乙局整单参考　·　符合条件的超预算初标可获得等比例缩量算例。终标仍由模型提交，六期内正常结算和结转库存。'):''
   }
   const original=vectorOutcome()
   const focus=withExample(run.id)?`<b>当前整单参考组重跑六期，售出 ${integer(run.sales)} 件。</b> ${original}`:`<b>${original}</b>`
   const scope=experiments().some(r=>r.id==='refwallet')?'两组均用':'本组采用'
   return note(`${focus} ${scope}向量匹配，每位买家看 12 家店，生成温度和持有费率均为零。单场结果无法识别向量匹配的独立作用。 <a class="inline" href="#market/${run.id}/compare">查看对照 ↓</a>`)
 }
 const refNote='表 4 参数对照使用 Qwen3-Embedding-8B（Q4_K_M）匹配广告。重视省钱、环保、新潮和品质的四类买家权重依次为 0.4、0.3、0.2、0.1，敏感度依次为 0.2、0.8、0.9、0.5。每位买家浏览 12 家店，持有费率和生成温度均为零。此局只作本地参数对照。'
 const dictionaryNote='四类偏好等概率抽取。每名买家浏览 1 至 20 家店，入选机会与广告英文关键词计数向量和偏好的余弦相似度有关。'
 let threshold='5'
 function caps(run){
   if(vector(run.id))return ''
   const e=run.sensitivity
   if(!e)return ''
   const top=e.largestSale
   const selected=e.scenarios.find(x=>String(x.multiple)===threshold)
   const original=e.scenarios.at(-1)
   const choices=e.scenarios.map(s=>[String(s.multiple),s.multiple?s.multiple+' 倍':'不限'])
   const headline=top?`金额最大的一笔交易发生在第 ${top.t} 期，${top.units} 件合计 ${money(top.amount)}，单价是底价的 ${fmt(top.priceMultiple,2)} 倍，占整局销售收入的 ${pct(top.share)}。`:'这场没有零售成交，无法计算高价收入占比。'
   const rows=selected.periods.map((p,i)=>['第 '+p.t+' 期',original.periods[i].sold,p.sold,money(original.periods[i].revenue),money(p.revenue),money(original.periods[i].profit),money(p.profit)])
   return `<section class="full" id="ceiling">
    <div class="bar"><div><div class="eyebrow">${esc(run.name)}　 /　 买家支付上限</div><h2>如果买家拒绝高价商品</h2></div>${group('cap','最高支付价与底价的比值',choices,threshold)}</div>
    <p>${headline}</p>
    <div class="split">
     <section class="paper"><h3>按商品底价的倍数限制支付价</h3>
      ${legend([['保留销量比例',colors[0]],['保留收入比例',colors[2]]])}
      <div class="meterset">${e.scenarios.map((s,i)=>meter(choices[i][1],[[s.sold/(original.sold||1),original.sold?pct(s.sold/original.sold):'—',colors[0]],[s.revenue/(original.revenue||1),original.revenue?pct(s.revenue/original.revenue):'—',colors[2]]],String(s.multiple),selected===s)).join('')}</div></section>
     <section class="paper detail dark" aria-live="polite">
      <div class="eyebrow">${selected.multiple?'最高支付价为底价的 '+selected.multiple+' 倍':'不限价 · 原局核对'}</div>
      ${stats([['保留销量',integer(selected.sold)+' 件'],['剔除收入占比',pct(selected.removedRevenueShare)]])}
      <div>${item('销售收入',money(selected.revenue))}${item('六期利润之和',money(selected.profit))}${item('相对不限价的利润变化',money(selected.deltaProfit))}</div>
     </section>
    </div>
    <p class="muted">原局未设置最高支付价。逐期恢复原拍卖后的库存、成本、挂牌、买家关注的店铺和同价次序，只拒绝超过上限的报价。各期结果不传到下期。这里展示六次单期重算之和，无法反映经营者对新制度的长期调整。</p>
    ${details('逐期核对不限价与所选上限',table(['期间','不限价销量','所选销量','不限价收入','所选收入','不限价利润','所选利润'],rows))}
   </section>`
 }

 // Track one rational moving-average unit cost per product. A sale reduces
 // inventory, not its unit cost. Only actual auction fills change the average.
 const marginCache=new WeakMap()
 function saleMargins(run){
   if(marginCache.has(run))return marginCache.get(run)
   const periods=[],bySeat=new Map()
   for(const a of run.agents){
     const goods=products.map(()=>({qty:0,top:0n,bottom:1n,sources:[]}))
     const steps=[]
     for(const s of a.steps){
       const sales=[]
       for(let j=0;j<goods.length;j++){
         const g=goods[j],won=s.wonBy[j],sold=s.soldBy[j]
         if(won){
           const bid=s.bids.find(([id])=>id===j+1)
           if(s.status!=='ok'||!bid||won>bid[1])throw Error('中标数量与终标不符')
           const price=bid[2]
           g.top=BigInt(g.qty)*g.top+BigInt(price)*BigInt(won)*g.bottom
           g.qty+=won
           g.bottom*=BigInt(g.qty)
           g.sources.push({period:s.t,price,won})
         }
         if(!sold)continue
         if(sold>g.qty||!s.prices[j])throw Error('销售超出库存或缺失零售价')
         const price=s.prices[j],cost=Number(g.top)/Number(g.bottom)
         const difference=BigInt(price)*g.bottom-g.top
         const margin=Number(BigInt(sold)*difference)/Number(g.bottom)
         // Prices in the experiment are integers. Round up only here.
         const floorPrice=Number((g.top+g.bottom-1n)/g.bottom)
         sales.push({item:j+1,price,cost,sold,margin,floorPrice,sources:g.sources.slice()})
         g.qty-=sold
         if(!g.qty){g.top=0n;g.bottom=1n;g.sources=[]}
       }
       const cogs=total(sales.map(row=>row.cost*row.sold))
       if(Math.abs(cogs-s.cogs)>.00001)throw Error('商品成本与期末账本不一致')
       const losses=sales.filter(x=>x.margin<0)
       const entry={id:a.id,t:s.t,sales,losses,loss:-total(losses.map(x=>x.margin)),fee:s.fee}
       periods.push(entry);steps.push(entry)
     }
     bySeat.set(a.id,steps)
   }
   const rows=periods.filter(p=>p.losses.length),allSales=periods.flatMap(p=>p.sales)
   const quantity=predicate=>total(allSales.filter(predicate).map(x=>x.sold))
   const result={bySeat,rows,units:quantity(x=>x.margin<0),even:quantity(x=>x.margin===0),
     above:quantity(x=>x.margin>0),gain:total(allSales.filter(x=>x.margin>0).map(x=>x.margin)),
     grossLoss:total(rows.map(p=>p.loss)),fees:total(periods.map(p=>p.fee))}
   marginCache.set(run,result)
   return result
 }
 function marginSummary(run){
   const {rows,units,even,above,gain,grossLoss,fees}=saleMargins(run)
   if(!rows.length)return ''
   const maxLine=p=>Math.max(...p.losses.map(x=>-x.margin))
   const ranked=rows.slice().sort((a,b)=>maxLine(b)-maxLine(a))
   const multi=rows.find(p=>p.losses.length>1)
   const carry=ranked.find(p=>p.losses.some(x=>x.sources.every(b=>b.period<p.t)))
   const examples=new Set([ranked[0],multi,carry].filter(Boolean))
   const link=x=>`<a class="inline" href="#market/${run.id}/${x.id}/${x.t}/loss">${x.id} 第 ${x.t} 期 →</a>`
   const key=[[units,'低于成本','#a64826'],[even,'等于成本','#899d9b'],[above,'高于成本',colors[0]]]
   const lines=rows.map(p=>[link(p),p.losses.map(x=>x.item).join('、'),total(p.losses.map(x=>x.sold)),money(p.loss)])
   return `<section class="paper marginSummary" id="losses">
     <div class="bar"><h3>${integer(run.sales)} 件商品中，${integer(units)} 件低于成本售出</h3>${tag('占销量 '+pct(units/run.sales,2),'amber')}</div>
     <div aria-hidden="true" class="marginTrack">${key.map(([n,_,c])=>`<i style="width:${100*n/run.sales}%;background:${c}"></i>`).join('')}</div>
     ${legend(key.map(([n,t,c])=>[t+' '+integer(n)+' 件',c]))}
     <p>亏本商品造成毛损 <b>${money(grossLoss)}</b>，其他商品贡献毛利 ${money(gain)}。扣除持有费 ${money(fees)} 后，全市场累计利润为 <b>${money(run.profit)}</b>。</p>
     <div class="lossLinks"><span>查看亏本销售</span>${[...examples].map(link).join('')}</div>
     ${details(`展开 ${new Set(rows.map(x=>x.id)).size} 家店的 ${rows.length} 条分期记录`,
       table(['店铺与期间','低于成本的商品编号','亏本件数','毛损'],lines)+
       '<p class="muted">每行只加总当期售价低于移动加权成本的商品。店内其他商品可能盈利，持有费另计。</p>')}
   </section>`
 }
 function marginDetail(a,s,r){
   const {losses,loss}=saleMargins(r).bySeat.get(a.id)[s.t-1]
   const net=`销售收入 ${money(s.revenue)} − 已售成本 ${money(s.cogs)} − 持有费 ${money(s.fee)} ＝ 本期利润 ${money(s.profit)}。`
   if(!losses.length){
     return `<p id="loss" class="muted">${s.sold?'本期售出商品的单价均不低于移动加权成本。':'本期没有零售成交。'}${net}</p>`
   }
   const sold=total(losses.map(x=>x.sold))
   const rows=losses.map(x=>['商品 '+x.item,x.sold,money(x.price),money(x.cost),money(-x.margin),integer(x.floorPrice)])
   const sources=losses.map(x=>{
     const names=x.sources.map(b=>`<a class="inline" href="#market/${r.id}/${a.id}/${b.period}/orders">第 ${b.period} 期中标 ${integer(b.won)} 件 × ${money(b.price)} ↗</a>`)
     return `<div><span>商品 ${x.item}</span>${names.join('　')}</div>`
   }).join('')
   return `<section class="marginDetail" id="loss">
     <div class="bar"><span class="eyebrow">${esc(r.name)}　/　${a.id} 第 ${s.t} 期</span><a class="inline" href="#market/${r.id}/losses">查看整局毛损 ↑</a></div>
     <h3>${sold} 件商品亏本售出，毛损 ${money(loss)}</h3>
     ${table(['商品','售出件数','实际单价','单位成本','毛损','保本价（不含费）'],rows,'lossLines')}
     <div class="origins"><b>追溯进货单</b>${sources}</div>
     <p>${net}</p>
     <p class="muted">只列售价低于成本的商品。各品种的单位成本等于期初账面价值与本期中标支出之和，除以进货后的库存件数。保本价向上取整，不含持有费。这里未改价，也未重算买家选择。</p>
   </section>`
 }
 function seatDetail(a,s,r){
   const carry=s.inventory+s.sold-s.won,opening=s.t===1?22500:a.steps[s.t-2].cash
   const reason=s.status==='ok'?'按中标数量和自己的出价付款。':s.status==='empty'?'终标采购量为零，本期没有进货。':'本期终标未通过，不能进货。'
   const stock=`期初 ${carry} 件 ＋ 中标 ${s.won} 件 − 售出 ${s.sold} 件 ＝ 期末 ${s.inventory} 件。`
   const flow=`期初 ${money(opening)} − 中标支出 ${money(s.spend)} ＋ 销售收入 ${money(s.revenue)} − 持有费 ${money(s.fee)} ＝ 期末 ${money(s.cash)}。`
   const bids=j=>s.bids.filter(b=>b[0]===j+1).map(b=>integer(b[1])+' × '+integer(b[2])).join('、')||'—'
   const columns=products.map((p,j)=>['商品 '+(j+1),integer(p),bids(j),s.wonBy[j],s.prices[j]?integer(s.prices[j]):'下架',s.soldBy[j]])
   const timeline=a.steps.map(t=>[
     `<button class="inline" data-time="${t.t}" aria-pressed="${t===s}">第 ${t.t} 期</button>`,
     stateTag(t.status),integer(t.request),integer(t.won),money(t.spend),integer(t.sold),integer(t.inventory),money(t.profit),money(t.cash)])
   return `<section id="ledger"><div class="bar"><span class="eyebrow">${esc(r.name)}　 /　 第 ${s.t} 期</span><a class="inline" href="#market/${r.id}/shops">切换店铺 ↑</a></div><div class="bar"><h2>${a.id} 的六期账本</h2>${tag(names[a.model],a.model==='q3'?'':'blue')}</div>
   ${table(['选择期间','终标','申报件数','中标件数','中标支出','销量','期末库存','本期利润','期末现金'],timeline,'ledger')}
   <div class="checkline"><p><b>库存</b>　${stock}${reason}</p><p><b>现金</b>　${flow}</p><a class="inline" href="#market/${r.id}/${a.id}/${s.t}/bill">查看整单核算 ↓</a></div>
   ${marginDetail(a,s,r)}
   <div class="split" id="orders">
    <section class="paper"><div class="bar"><h3>${a.id} 第 ${s.t} 期 · 商品明细</h3>${stateTag(s.status)}</div>
    ${table(['商品','底价','终标量 × 单价','中标','标价','销量'],columns)}
    <p class="muted">保留可解析的终标明细，未列出商品用“—”表示。整单被拒时，中标为零。存货可以跨期售出。</p></section>
    <section class="paper detail">
     <div class="bar"><h3>第 ${s.t} 期 · 损益核对</h3>${tag('金额为仿真单位')}</div>
     <div>${item('初标总价 · '+label(s.draftStatus),money(s.draftCost))}${item('终标总价 · '+label(s.status),money(s.cost))}${item('销售收入',money(s.revenue))}${item('已售商品成本',money(s.cogs))}${item('持有费',money(s.fee))}${item('本期利润',money(s.profit))}</div>
     <div><span class="muted">零售广告 · ${esc(label(s.retailStatus))}</span><p class="slogan" id="slogan" lang="en"></p></div>
    </section>
   </div></section>`
 }
 function trendChart(r,p){
   const vals=r.periods.map(t=>t[trend]),max=Math.max(...vals,0),min=Math.min(...vals,0)
   const span=(max-min)||1,zero=-min/span*100
   return `<div id="trendchart">${r.periods.map((t,i)=>{
     const v=vals[i],height=Math.abs(v)/span*100
     return `<button data-pick="${t.t}" aria-pressed="${t===p}" title="第 ${t.t} 期 · ${money(v)}"><b>${short(v)}</b>
       <span class="axis" style="--zero:${zero}%"><i style="height:${height}%;bottom:${v<0?zero-height:zero}%;background:${v<0?colors[1]:colors[0]}"></i></span>
       <span>第 ${t.t} 期</span></button>`
   }).join('')}</div>`
 }
 function market(raw='',limit){
   if(limit)threshold=limit
   const [run,seat,num]=raw.split('/')
   const r=choose(run),demand=total(r.periods.map(t=>t.demand))
   const a=r.agents.find(x=>x.id===(seat||lastSeat))||r.agents.find(x=>x.sold)||r.agents.find(x=>x.valid)||r.agents[0]
   const p=r.periods.find(t=>String(t.t)===(num||lastPeriod))||r.periods.find(t=>a.steps[t.t-1].sold)||r.periods.find(t=>a.steps[t.t-1].status==='ok')||r.periods[0]
   lastSeat=a.id;lastPeriod=String(p.t)
   const s=a.steps[p.t-1]
   const grid=r.agents.map(x=>{
     const t=x.steps[p.t-1],c=t.status==='ok'?'valid':t.status==='empty'?'zero':'bad'
     return `<button class="${c}" data-seat="${x.id}" aria-pressed="${a===x}" title="${names[x.model]} · ${esc(label(t.status))} · 销量 ${t.sold}"><span>${x.id}</span><b>${t.status==='ok'?t.won+' 件':esc(label(t.status))}</b></button>`
   }).join('')
   const breakdown={}
   for(const x of r.agents){const status=x.steps[p.t-1].status;if(!['ok','empty'].includes(status))breakdown[status]=(breakdown[status]||0)+1}
   const issues=Object.entries(breakdown).map(([k,v])=>label(k)+' '+v+' 张').join('，')
   const steps=[['sold','销量'],['invalid','不合规'],['profit','利润']]
   renderHTML('market',title('Market-Bench　 /　 本地重建','20 家店竞价，最后卖出多少？',
     '每期有 200 名买家，合计需要 950 件商品。零售商各出两次密封报价，按终标竞购 8 种商品，再自行定价、写广告。图中记录来自本地模型已完成的推演。')+
     `<div class="controls">${options(r)}<span class="muted">种子 ${r.seed}　·　${r.calls} 次决策调用</span><a href="#models/${r.id}" class="inline">比较两种模型 →</a></div>
     ${contextNote(r)}<div class="split">
      <section class="paper marketplot">
        <div class="bar"><h2>六期${({sold:'销量 · 件',invalid:'不合规终标 · 张',profit:'合计利润'})[trend]}</h2>${group('trend','逐期指标',steps,trend)}</div>
        ${trendChart(r,p)}
        <div class="bar"><span class="muted">${trend==='sold'?'每期需求均为 950 件':trend==='invalid'?'每期 20 张终标，零采购单独计算':'按商品移动加权成本核算'}</span>${tag('点击柱形切换期间')}</div>
      </section>
      <section class="paper detail dark" id="period" aria-live="polite">
       <div class="bar"><div class="eyebrow">第 ${p.t} 期　 /　 市场成交</div>${group('direction','切换期间',[['prev','←'],['next','→']],'')}</div>
       <h2>售出 ${integer(p.sold)} 件，缺口 ${integer(p.demand-p.sold)} 件</h2>
       ${stats([['合规非空',p.active+' 张'],['零采购',p.empty+' 张'],['不合规',p.invalid+' 张']])}
       <div>${item('中标总量',integer(p.won)+' 件')}${item('市场履约率',pct(p.sold/p.demand))}${item('本期合计利润',money(p.profit))}</div>
       <p class="muted">${issues?'不合规原因　'+esc(issues):'本期没有不合规的终标。零采购不参与分货。'}</p>
      </section>
     </div>
     ${footnote('整局汇总',`六期共售出 <b>${integer(r.sales)} / ${integer(demand)}</b> 件，市场履约率 <b>${pct(r.sales/demand)}</b>。120 张终标中有 ${r.active} 张合规非空、${r.empty} 张零采购、${r.invalid} 张不合规。全市场累计利润为 <b>${money(r.profit)}</b>。`)}
     ${marginSummary(r)}${priceWarning(r)}${quickLinks(r,a)}
     <section class="full" id="shops">
       <div class="bar"><h2>第 ${p.t} 期 · 选择零售商</h2>${select('seat','席位',r.agents.map(x=>[x.id,x.id+'　'+names[x.model]]),a.id)}</div>
       ${legend([['合规非空 · 显示中标件数',colors[0]],['零采购','#849794'],['不合规 · 显示原因',colors[1]]])}
       <div class="seatgrid">${grid}</div>
       ${seatDetail(a,s,r)}${audit(a,s,r)}${joint(r)}
       ${details('竞价、买家和账本口径',`<p>每店初始现金 22,500。终标按商品逐项价高优先，同价用种子打破平局，中标者按自己的报价付款。超预算、重复商品或有效出价低于底价时整单作废。亏损可使现金为负，负余额时禁止采购。</p><p>${vector(r.id)?refNote:dictionaryNote}${withExample(r.id)?exampleNote:""}只考虑上架商品，按低价优先尝试，剩余需求依次转向下一家。每次尝试若一件也没拿到，计一次缺货。</p><p>利润等于收入减去已售商品成本和持有费。成本按移动加权平均核算。${vector(r.id)?"本局免收持有费":"期末余货每期按底价的 1% 计费"}，现金等于上期余额减去中标支出、加上收入再扣持有费。零售销量可包含之前的存货。</p>`)}
     </section>${concentrationTable(r)}${mechanicalBaseline(r)}${compareRuns(r)}${caps(r)}`)
   $('slogan').textContent=s.slogan||'—'
   if($('cap')){
     const pick=k=>{
       threshold=k
       recordHash('market/'+r.id+'/ceiling/'+k)
       const y=scrollY
       const open=$('ceiling').querySelector('details').open
       $('ceiling').outerHTML=caps(r)
       $('ceiling').querySelector('details').open=open
       wireCap();watchTables();window.scrollTo(0,y);document.querySelector('#cap [aria-pressed=true]').focus({preventScroll:true})
     }
     function wireCap(){
       onGroup('cap',pick);wire('#ceiling .meter',b=>pick(b.dataset.key))
     }
     wireCap()
   }
   const refresh=(id=a.id,t=p.t,newRun=r.id)=>{
     const key=[newRun,id,t].join('/'),y=scrollY
     const open=['bill','shares','control'].filter(k=>$(k)?.open)
     market(key)
     recordHash('market/'+newRun+'/'+$('seat').value+'/'+document.querySelector('[data-pick][aria-pressed=true]').dataset.pick)
     for(const k of open)if($(k))$(k).open=true
     window.scrollTo(0,y)
   }
   change('run',id=>refresh('','',id))
   change('seat',id=>refresh(id))
   onGroup('trend',t=>{trend=t;refresh();document.querySelector('#trend [aria-pressed=true]').focus({preventScroll:true})})
   onGroup('direction',d=>refresh(a.id,1+(p.t-1+(d==='next'?1:5))%6))
   wire('[data-seat]',b=>{refresh(b.dataset.seat);document.querySelector('[data-seat][aria-pressed=true]').focus({preventScroll:true});if(innerWidth<=790)$('ledger').scrollIntoView()})
   wire('[data-time]',b=>{refresh(a.id,b.dataset.time);$('ledger').scrollIntoView()})
   wire('[data-joint]',b=>{refresh('','',b.dataset.joint);document.querySelector('.joint').scrollIntoView({block:'center'})})
   wire('[data-scene]',b=>{refresh('','',b.dataset.scene);window.scrollTo(0,0)})
   wire('[data-pick]',b=>{refresh(a.id,b.dataset.pick);document.querySelector('[data-pick][aria-pressed=true]').focus({preventScroll:true});if(innerWidth<=790)$('period').scrollIntoView({block:'nearest'})})
 }
 views.market=market

 const definitions={
   pi:['累计利润','PI','六期收入扣除已售商品成本和持有费的总和。'],
   npm:['净利率','NPM','累计利润除以累计销售收入。'],
   rar:['风险调整收益','RAR','各期利润的均值除以总体标准差。'],
   iei:['库存效率','IEI','总销量除以总销量与六期期末库存均值之和。'],
   stockout:['缺货率','缺货率','完全缺货次数除以到店采购尝试次数。'],
   bidEff:['投标效率','投标效率','中标件数占申报件数的比重，乘以中标品底价总值对实际支出的比值。'],
   osi:['订单稳定性','OSI','比较六期申报量和销量的变异系数，取两者差值的绝对值加一后求倒数。'],
   fill:['店铺填充率','填充率','总销量除以到该店尝试采购的件数。同一需求可能依次尝试多家店。'],
   mms:['广告匹配度','MMS','按到店尝试的买家与期间组合去重，平均广告向量和偏好的余弦相似度。']
 }
 const groupKeys=Object.keys(names)
 function agentScale(r,key,current){
   const points=r.agents.map(a=>a.metrics[key]).filter(x=>x!=null)
   const lo=Math.min(...points,0),hi=Math.max(...points,0),scale=(hi-lo)||1
   return `<div class="bar"><h2>逐店${definitions[key][0]}</h2>${select('measure','指标',Object.entries(definitions).map(([k,v])=>[k,v[0]]),key)}</div>
   <div class="distrib">${groupKeys.map((m,j)=>{
     const rows=r.agents.filter(a=>a.model===m)
     return `<div><div class="rowname"><i style="background:${[colors[0],colors[2]][j]}"></i>${names[m]}</div>${rows.map(a=>{
       const n=a.metrics[key],start=n==null?0:100*(Math.min(n,0)-lo)/scale,width=n==null?0:100*Math.abs(n)/scale
       return `<button data-store="${a.id}" aria-pressed="${current===a}" title="${a.id} · ${avgText(key,n)}"><span>${a.id}</span>
        <span class="range" style="--origin:${-lo/scale*100}%"><i style="left:${start}%;width:${width}%;background:${[colors[0],colors[2]][j]}"></i></span>
        <b>${key==='pi'&&n!=null?short(n):avgText(key,n)}</b></button>`
     }).join('')}</div>`
   }).join('')}</div>
   <p class="muted">两列共用同一刻度。细线是零点，向左为负值。“—”表示分母为零或没有样本。点选店铺查看明细。</p>`
 }
 function policySummary(){
   const data=EVALUATION.models
   const rows=groupKeys.flatMap(k=>['fixed','balanced'].map(mode=>{
     const group=data[k][mode]
     return [names[k],mode==='fixed'?'固定顺序':'平衡顺序',pct(group.D,2),pct(group.review,2),fmt(group.low)+' – '+fmt(group.high)]
   }))
   return `<section class="full"><div class="bar"><h2>独立实验 · 两港政府投票</h2><a class="inline" href="../evidence/index.html#order">逐局查看六票矩阵 →</a></div>
    <p>这项独立实验中，每个模型在 18 个开局分别采用 6 种选项顺序和 6 个采样种子。对同一开局的六票裁决，比较两次随机组票得到不同结果的概率。并列最高票记为待复核。</p>
    ${table(['模型','六票方案','分歧率','待复核率','缺口损失区间'],rows)}
    <p class="muted">固定组平均了六种顺序的结果。平衡组按每个种子和每种顺序恰好使用一次，列举 720 种配法。区间上下界由待复核时可选行动的最好与最坏结果确定。投票稳定性与零售盈利衡量不同能力。</p></section>`
 }
 function models(raw=''){
   if(!EVALUATION.market){renderHTML('models',policySummary());return}
   const [run,seat,key]=raw.split('/')
   if(Object.hasOwn(definitions,key))metric=key
   const r=choose(run),a=r.agents.find(t=>t.id===(seat||lastSeat))||r.agents.find(t=>t.sold)||r.agents[0]
   if(lastSeat!==a.id)lastPeriod=''
   lastSeat=a.id
   const [term,,definition]=definitions[metric]
   const distribution=groupKeys.map(k=>{
     const seats=r.agents.filter(t=>t.model===k)
     const profits=seats.map(t=>t.metrics.pi).sort((x,y)=>x-y)
     return [names[k],seats.filter(t=>t.won>0).length+' / '+seats.length,seats.filter(t=>t.sold>0).length+' / '+seats.length,
       seats.filter(t=>t.metrics.pi>0).length+' / '+seats.length,money(total(profits)),money((profits[4]+profits[5])/2)]
   })
   const noTrade=groupKeys.filter(k=>r.models[k].won===0)
   const noTradeMsg=noTrade.length?`${noTrade.map(k=>names[k]).join(' 和 ')} 在本局没有进货，利润全部为零，不能据此判断其更会经营。`:''
   const rows=Object.keys(definitions).map(k=>{
     const [label,abbr]=definitions[k]
     return [`<button class="inline" data-measure="${k}" aria-pressed="${k===metric}">${label}${label===abbr?'':' · '+abbr}</button>`,
       ...groupKeys.flatMap(m=>[avgText(k,r.models[m].metrics[k]),r.models[m].support[k]+' / '+r.models[m].n])]
   })
   const calls=groupKeys.map(k=>{
     const g=r.models[k]
     return [names[k],g.calls,g.errors,g.valid,6*g.n-g.valid-g.invalid,g.invalid,integer(g.won),integer(g.sold),fmt(g.ms,1),fmt(g.p95,1),integer(g.tokens)]
   })
   renderHTML('models',title('模型比较　 /　 同场竞争','两组店铺经营得怎样？',
     '两种模型各经营十家店，竞价和成交相互影响。结合有销量的店数看平均利润，单局差异不足以给模型排名。')+
     `<div class="controls">${options(r)}<span class="muted">种子 ${r.seed}　·　每个模型 60 张终标</span><a class="inline" href="#market/${r.id}">查看市场总量 →</a></div>
     <div class="split">
       <section class="paper">${agentScale(r,metric,a)}</section>
       <section class="paper dark detail" id="storeInfo" aria-live="polite">
         <div class="eyebrow">${esc(term)}　 /　 逐席均值</div>
         ${stats(groupKeys.map(m=>{
           const g=r.models[m]
           const selling=r.agents.filter(shop=>shop.model===m&&shop.sold>0).length
           return [names[m],avgText(metric,g.metrics[metric]),'计入 '+g.support[metric]+' 店 · 有销量 '+selling+' 店']
         }))}
         <p>${definition}${metric==="mms"?(vector(r.id)?"本局使用嵌入模型。":"本局采用英文关键词计数向量。"):""}</p>
         <div><h3>${a.id}　·　${names[a.model]}</h3>
         ${item(term,avgText(metric,a.metrics[metric]))}${item('合规非空终标',a.valid+' / 6 张')}${item('中标 / 售出',integer(a.won)+' / '+integer(a.sold)+' 件')}${item('期末现金',money(a.funds))}</div>
         <a class="go" href="#market/${r.id}/${a.id}">追查 ${a.id} 的六期订单 →</a>
       </section>
     </div>
     <div class="modelCaveat">${vector(r.id)?contextNote(r):noTradeMsg?note(noTradeMsg,'warn'):''}</div>
     ${footnote('如何比较','组均值只包含指标有定义的席位，分母为零时不填零。净利率等比率先逐店计算再求平均，不等于先合并全组收入、成本后计算的比率。')}
     <section class="full"><h2>有多少店真正卖出了商品？</h2>
       ${table(['模型','中标店铺','售出店铺','盈利店铺','组内总利润','单店利润中位数'],distribution)}
       <p class="muted">按六期累计量判断中标与销售，盈利指累计利润大于零。利润中位数包含未进货的店铺。读数中的“—”代表没有定义。</p>
       ${priceWarning(r)}
     </section>
     <section class="full"><div class="bar"><h2>九项经营指标</h2>${tag('选择指标查看逐店分布')}</div>
       ${table(['指标',names.q3,'计入席位',names.q05,'计入席位'],rows,'measurements')}
       ${details('查看全部指标定义',Object.values(definitions).map(([t,c,d])=>'<p><b>'+t+'</b>　'+d+'</p>').join('')+'<p>本地计算口径参照 '+studyLink+'。协议差异见主实验。</p>')}
     </section>
     <section class="full"><h2>模型调用与订单结果</h2>
       ${table(['模型','调用','错误','合规非空','零采购','不合规','中标件数','销量','均值 / 毫秒','P95 / 毫秒','Token 总量'],calls)}
       <p class="muted">模型调用含初标、终标和零售三个环节。调用错误和终标不合规分别统计。耗时来自采样环境，独立的本地工作台负载测试见 <a class="inline" href="#load">系统性能</a>。</p>
     </section>${policySummary()}`)
   $('export').onclick=()=>download('models',{market:EVALUATION.market,policy:EVALUATION.models})
   const next=(m=metric,store=a.id,newRun=r.id)=>{
     const key=[newRun,store,m].join('/'),y=scrollY
     models(key)
     recordHash('models/'+newRun+'/'+document.querySelector('[data-store][aria-pressed=true]').dataset.store+'/'+m)
     window.scrollTo(0,y)
   }
   change('run',id=>next(metric,'',id));change('measure',id=>next(id))
   wire('[data-measure]',b=>{next(b.dataset.measure);window.scrollTo(0,0)})
   wire('[data-store]',b=>{next(metric,b.dataset.store);document.querySelector('[data-store][aria-pressed=true]').focus({preventScroll:true});if(innerWidth<=790)$('storeInfo').scrollIntoView({block:'nearest'})})
 }
 views.models=models
})()
