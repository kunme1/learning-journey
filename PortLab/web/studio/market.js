'use strict';
// 浏览器账本。与 V8 逐笔重算的字段一致，浮点计算保留全精度，展示层单独舍入。
const Market=(()=>{
  const none='不拨付', sum=a=>a.reduce((x,v)=>x+v,0)
  const check=(x,m)=>{if(!x)throw Error(m)}
  const same=(a,b)=>a===b || (typeof a==='number'&&typeof b==='number'&&Math.abs(a-b)<1e-8) ||
    (a&&b&&typeof a==='object'&&typeof b==='object'&&Array.isArray(a)===Array.isArray(b)&&
     Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&same(a[k],b[k])))
  const roles=(c,kind)=>c.agents.filter(a=>a.kind===kind).sort((a,b)=>a.id.localeCompare(b.id))
  const rounds=[['voice','政府表态','G'],['quote','供应商报价','S'],['press','媒体建议','M'],['policy','共付裁决','G0'],['order','密封下单','B'],['settle','市场结算','']]
  function plan(c){
    const steps=[]
    for(let round=1;round<=c.rounds;round++)
      for(let [stage,title,kind] of rounds)
        for(let actor of kind.length===1?roles(c,kind).map(a=>a.id):[kind])
          steps.push({round,stage,title,actor})
    return steps
  }
  function current(s,n=s.events.length){
    const c=structuredClone(s.config)
    for(const {at,patch} of s.changes)if(at<=n){
      for(const k of ['rate','fund','news'])if(k in patch)c[k]=patch[k]
      for(const a of c.agents)Object.assign(a,patch.agents?.[a.id]||{})
    }
    return c
  }
  const cap=(cash,budget)=>Math.min(1.25*cash,cash+budget)
  const amount=(c,id,action)=>action.报价*(id==='S0'?100+c.rate:100)/10000
  function settle(c,events,round){
    const buyers=roles(c,'B'),sellers=roles(c,'S')
    const actions=new Map(events.filter(e=>e.round===round).map(e=>[e.stage+e.actor,e.action]))
    const aid=actions.get('policyG0').对象
    const orders=buyers.map(b=>actions.get('order'+b.id)),quotes=sellers.map(s=>actions.get('quote'+s.id))
    const price=quotes.map(q=>q.报价/100),tax=price.map((p,j)=>j===0?p*c.rate/100:0)
    const requested=orders.map(o=>sellers.map(s=>o['向'+s.id]))
    const budget=buyers.map(b=>b.id===aid?c.fund:0),scale=[]
    const funded=buyers.map((b,i)=>{
      const valid=requested[i].map((n,j)=>c.protocol==='v8'&&!quotes[j].供量?0:n)
      const cost=sum(valid.map((n,j)=>n*(price[j]+tax[j])))
      scale[i]=cost?Math.min(1,cap(b.cash,budget[i])/cost):1
      return valid.map(n=>n*scale[i])
    })
    const flows=[],delivered=buyers.map(()=>0),bills=buyers.map(()=>0)
    const supply=sellers.map((s,j)=>{
      const asked=sum(funded.map(a=>a[j])),offered=quotes[j].供量
      const ration=asked?Math.min(1,offered/asked):1,quantity=asked*ration
      check(quantity>=0&&quantity<=(offered+1e-8)&&offered<=s.capacity,'交付超出供给上限')
      buyers.forEach((b,i)=>{
        const q=funded[i][j]*ration
        delivered[i]+=q;bills[i]+=q*(price[j]+tax[j])
        flows.push({from:s.id,to:b.id,order:requested[i][j],funded:funded[i][j],quantity:q,revenue:q*price[j],tax:q*tax[j]})
      })
      return {id:s.id,price:quotes[j].报价,offered,quantity,revenue:quantity*price[j],profit:quantity*(price[j]-s.cost/100),ration}
    })
    const demand=buyers.map((b,i)=>{
      const quantity=delivered[i],bill=bills[i],subsidy=Math.min(budget[i],bill/5),paid=bill-subsidy
      const gap=Math.max(0,b.demand-quantity),sales=Math.min(b.demand,quantity)*b.value/100
      check(paid>=0&&paid<=b.cash+1e-8,'自付款超出现金上限')
      return {id:b.id,demand:b.demand,quantity,bill,paid,subsidy,gross:sales-bill,profit:sales-paid,gap,scale:scale[i]}
    })
    const total=k=>sum(demand.map(b=>b[k])),subsidy=total('subsidy')
    const revenue=sum(supply.map(s=>s.revenue)),taxes=sum(flows.map(f=>f.tax))
    check(subsidy<=c.fund+1e-8 && same(total('paid')+subsidy,revenue+taxes),'财政上限或资金守恒不满足')
    return {round,aid,gap:total('gap'),quantity:total('quantity'),subsidy,tax:taxes,profit:total('profit'),revenue,buyers:demand,sellers:supply,flows}
  }
  // 两组因素按两种顺序平均。组内买方使用全排列边际贡献的子集权重。
  function partition(actors,[a,b]){
    const p=a[0],q=b[0],r=a.at(-1),s=b.at(-1),early=[q-p,s-q],late=[s-r,r-p]
    const average=early.map((v,i)=>(v+late[i])/2)
    const fact=n=>n>1?n*fact(n-1):1,n=actors.length
    const byBuyer=actors.map((actor,i)=>{
      const [underA,underB]=[a,b].map(row=>{
        let effect=0
        for(let m=0;m<row.length;m++)if(!(m&(1<<i))){
          const k=m.toString(2).split('1').length-1
          effect+=(row[m|(1<<i)]-row[m])*fact(k)*fact(n-1-k)/fact(n)
        }
        return effect
      })
      return {actor,underA,underB,avg:(underA+underB)/2}
    })
    check(same(sum(byBuyer.map(x=>x.avg)),average[1])&&same(sum(average),s-p),'重算变化无法还原实测差值')
    return {early,late,average,total:s-p,interaction:s-r-q+p,byBuyer}
  }
  function diagnose(a,b,h,round){
    const absent=reason=>({ok:false,round,reason})
    const pos=k=>a.events.findIndex(e=>e.round===round&&e.stage===k)
    const start=pos('policy'),end=pos('settle')
    if(h.count<start)return absent('两场在本轮裁决前已出现不同记录。早前报价、消息或上轮结果均可能影响选择，仅展示各自结果。')
    const edits=[a,b].flatMap(s=>s.changes.slice(h.changes).filter(t=>t.at<=end))
    if(edits.some(t=>t.at<start))return absent('裁决前已修改其他参数，请在媒体提交完毕时另开分支。')
    if(edits.some(t=>Object.keys(t.patch).some(k=>k!=='fund')))return absent('存在资金以外的参数变动。只能对照仅改变共付预算或行动的分支。')
    const configs=[a,b].map(s=>current(s,end))
    if(!same({...configs[0],fund:configs[1].fund},configs[1]))return absent('两边市场参数不匹配。')
    const refs=[a,b].map(s=>s.events.slice(0,end))
    const slots=refs[0].map((e,i)=>i>start&&e.stage==='order'?i:-1).filter(i=>i>=0)
    const actors=slots.map(i=>a.events[i].actor)
    const vals=configs.map((c,w)=>Array.from({length:1<<actors.length},(_,m)=>{
      const input=refs[w].slice()
      slots.forEach((k,i)=>{input[k]=refs[(m>>i)&1][k]})
      return settle(c,input,round)
    }))
    if(!same(vals[0][0],a.events[end].ledger)||!same(vals[1].at(-1),b.events[end].ledger))return absent('端点重算与存档结果不符，已停止分解。')
    const metrics={}
    for(const k of ['gap','profit','subsidy','quantity'])
      metrics[k]=partition(actors,vals.map(row=>row.map(x=>k==='gap'?-x[k]:x[k])))
    return {ok:true,round,actors,budgets:configs.map(c=>c.fund),cells:vals.flatMap(row=>[row[0],row.at(-1)]),
      metrics,replays:2*vals[0].length,manual:refs.some(v=>v.slice(start).some(e=>e.source==='human')),
      changed:actors.filter((_,i)=>!same(a.events[slots[i]].action,b.events[slots[i]].action))}
  }
  function compare(a,b){
    check(a.id!==b.id&&a.root===b.root&&same(a.config,b.config),'必须选择同一场景的两个分支')
    let count=0,changes=0
    while(count<Math.min(a.events.length,b.events.length)&&same(a.events[count],b.events[count]))count++
    while(changes<Math.min(a.changes.length,b.changes.length)&&a.changes[changes].at<=count&&same(a.changes[changes],b.changes[changes]))changes++
    const common={count,changes}
    const length=Math.min(...[a,b].map(s=>s.events.filter(e=>e.ledger).length))
    return {a,b,common,diagnosis:Array.from({length},(_,i)=>diagnose(a,b,common,i+1))}
  }
  return {check,none,sum,same,plan,roles,current,cap,amount,settle,compare}
})()

