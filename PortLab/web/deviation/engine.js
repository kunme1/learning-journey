'use strict'
/**
 * The two actual first-round input profiles are projections of the complete V8
 * sessions specified below. No initial scores or recommended orders are stored.
 * Money coefficients are in 1/100 of an account unit. Raw orders are integers.
 */
const PortDeviation=(()=>{
  const suppliers=[
    {name:'北港',price:236,capacity:160},
    {name:'西港',price:200,capacity:78}
  ]
  const buyers=[
    {name:'设备厂',id:'B0',cash:167,demand:100,value:205},
    {name:'精炼厂',id:'B1',cash:88,demand:90,value:180},
    {name:'线材厂',id:'B2',cash:126,demand:80,value:215}
  ]
  const cases=[
    {id:'7ec1462cf3af57f4',name:'原局',fund:24,aid:'不拨付',orders:[[300,300],[300,300],[300,300]]},
    {id:'1cb481a87f305d09',name:'撤单分支',fund:0,aid:'不拨付',orders:[[300,300],[300,300],[0,0]]}
  ]
  const limit=300,width=limit+1,count=width*width
  const sum=a=>a.reduce((t,x)=>t+x,0)
  const valid=v=>Number.isInteger(v)&&v>=0&&v<=limit
  const check=(ok,m)=>{if(!ok)throw new Error(m)}
  const objectives=['profit','quantity']
  function settle(orders){
    check(Array.isArray(orders)&&orders.length===3,'请选择三家企业的订单。')
    const rows=buyers.map((b,i)=>{
      const order=orders[i]
      check(Array.isArray(order)&&order.length===2&&valid(order[0])&&valid(order[1]),'每港申报须为 0–300 的整数。')
      const cents=order[0]*236+order[1]*200,budget=100*b.cash,den=Math.max(cents,budget)
      const funded=order.map(n=>n*budget/den)
      return {order:[...order],cost:cents/100,scale:budget/den,funded}
    })
    const ports=suppliers.map((s,j)=>{
      const requested=sum(rows.map(r=>r.funded[j]))
      const quantity=Math.min(requested,s.capacity)
      return {requested,quantity,ratio:requested?quantity/requested:1}
    })
    rows.forEach((r,i)=>{
      const b=buyers[i]
      const flow=r.funded.map((n,j)=>n*ports[j].ratio)
      const quantity=sum(flow),paid=(236*flow[0]+200*flow[1])/100
      const income=Math.min(quantity,b.demand)*b.value/100
      check(paid<=b.cash+1e-9&&paid>=0,'现金约束校验失败。')
      Object.assign(r,{flow,quantity,paid,income,profit:income-paid,gap:Math.max(0,b.demand-quantity)})
    })
    const total=k=>sum(rows.map(r=>r[k]))
    check(Math.abs(total('quantity')-sum(ports.map(p=>p.quantity)))<1e-8,'货量守恒校验失败。')
    return {rows,ports,quantity:total('quantity'),gap:total('gap'),profit:total('profit')}
  }
  // Compare potential ties as exact rationals. Scale their two opponents onto
  // a shared denominator before applying each port's separate rationing factor.
  function exactScorer(orders,i,metric){
    let dn=1n,n=0n,w=0n
    buyers.forEach((b,j)=>{
      if(i===j)return
      const [x,y]=orders[j],cash=100*b.cash,d=BigInt(Math.max(cash,236*x+200*y))
      n=n*d+dn*BigInt(cash*x);w=w*d+dn*BigInt(cash*y);dn*=d
    })
    const b=buyers[i],cash=100*b.cash,cap=BigInt(b.demand),value=BigInt(b.value)
    const delivery=(a,d,others,capacity)=>{
      const total=others*d+dn*a
      return total>capacity*dn*d?[capacity*dn*a,total]:[a,d]
    }
    return (x,y)=>{
      const d=BigInt(Math.max(cash,236*x+200*y))
      const [nx,dx]=delivery(BigInt(cash*x),d,n,160n)
      const [ny,dy]=delivery(BigInt(cash*y),d,w,78n)
      const fx=nx*dy,fy=ny*dx,den=dx*dy,q=fx+fy
      if(metric==='quantity')return [q,den]
      return [value*(q>cap*den?cap*den:q)-236n*fx-200n*fy,100n*den]
    }
  }
  const compare=([a,b],[x,y])=>a*y-x*b
  // Scan all 301² grid points without rounding funded volumes. The float pass
  // supplies the interactive raster. Recompare near maxima exactly using BigInt.
  function bestResponse(orders,ledger,i,metric){
    check(objectives.includes(metric),'未知检验指标。')
    const others=ledger.rows.filter((_,j)=>j!==i)
    const otherN=sum(others.map(r=>r.funded[0])),otherW=sum(others.map(r=>r.funded[1]))
    const b=buyers[i],cash=100*b.cash
    const scores=new Float64Array(count)
    let max=-Infinity,min=Infinity
    for(let n=0;n<=limit;++n){
      for(let w=0;w<=limit;++w){
        const d=Math.max(cash,n*236+w*200),y=n*cash/d,z=w*cash/d
        const north=otherN+y>160?160*y/(otherN+y):y
        const west=otherW+z>78?78*z/(otherW+z):z
        const quantity=north+west
        const score=metric==='profit'?(Math.min(b.demand,quantity)*b.value-236*north-200*west)/100:quantity
        if(score>max)max=score
        if(score<min)min=score
        scores[n*width+w]=score
      }
    }
    const rational=exactScorer(orders,i,metric)
    let opt=null,best,ties=0
    for(let k=0;k<count;k++){
      if(scores[k]<max-1e-9)continue
      const n=Math.floor(k/width),w=k%width,candidate=rational(n,w)
      const diff=opt===null?1n:compare(candidate,opt)
      if(diff>0n){best=[n,w];opt=candidate;ties=1}
      else if(diff===0n)ties++
    }
    const current=rational(...orders[i]),gain=compare(opt,current)
    check(gain>=0n,'最优反应检验失败。')
    const dx=Number(gain)/Number(opt[1]*current[1])
    return {i,order:best,ties,optimal:Number(opt[0])/Number(opt[1]),score:ledger.rows[i][metric],gain:dx,scores,min,max}
  }
  // Holding rivals fixed, intersect all inequalities Δp + θ·Δq ≤ 0.
  // All three cash / minimum-price ratios are below demand in these archives.
  function interval(lo,hi,valid){
    const low=Number(lo[0])/Number(lo[1]),high=hi===null?Infinity:Number(hi[0])/Number(hi[1])
    const ok=valid&&(hi===null||compare(lo,hi)<=0n)
    return {low,high,ok}
  }
  function support(orders,ledger,i,common){
    const b=buyers[i],cash=100*b.cash,base=ledger.rows[i]
    const others=ledger.rows.filter((_,j)=>j!==i)
    const on=sum(others.map(r=>r.funded[0])),ow=sum(others.map(r=>r.funded[1]))
    const p=exactScorer(orders,i,'profit'),q=exactScorer(orders,i,'quantity')
    const p0=p(...orders[i]),q0=q(...orders[i])
    const diff=(a,b)=>Number(compare(a,b))/Number(a[1]*b[1])
    let lo=[0n,1n],hi=null,low=0,high=Infinity,both=0,fixed=false,witness=null
    // Use integer cross products on all candidate active bounds. Double values
    // only screen constraints which lie clearly outside the current interval.
    function exactSlope(n,w){
      const profit=p(n,w),amount=q(n,w)
      const num=-compare(profit,p0)*amount[1]*q0[1],den=compare(amount,q0)*profit[1]*p0[1]
      return den<0n?[-num,-den]:[num,den]
    }
    for(let n=0;n<=limit;n++)for(let w=0;w<=limit;w++){
      const d=Math.max(cash,n*236+w*200),y=n*cash/d,z=w*cash/d
      const x=on+y>160?160*y/(on+y):y,u=ow+z>78?78*z/(ow+z):z
      const quantity=Math.min(x+u,b.demand),profit=(quantity*b.value-236*x-200*u)/100
      let dp=profit-base.profit,dq=quantity-Math.min(base.quantity,b.demand)
      if(Math.abs(dp)<1e-8||Math.abs(dq)<1e-8){
        dp=diff(p(n,w),p0);dq=diff(q(n,w),q0)
      }
      if(dp>0&&dq>0){both++;if(!witness)witness=[n,w]}
      if(!dq&&dp>0)fixed=true
      if(fixed||both)continue
      const slope=-dp/dq,slack=1e-10*(1+Math.abs(slope))/Math.max(1e-10,Math.min(1,Math.abs(dq)))
      if(dq<0&&slope>=low-slack){
        const t=exactSlope(n,w)
        if(compare(t,lo)>0n){lo=t;low=Number(t[0])/Number(t[1])}
      }
      if(dq>0&&slope<=high+slack){
        const t=exactSlope(n,w)
        if(hi===null||compare(t,hi)<0n){hi=t;high=Number(t[0])/Number(t[1])}
      }
    }
    if(compare(lo,common.lo)>0n)common.lo=lo
    if(hi!==null&&(common.hi===null||compare(hi,common.hi)<0n))common.hi=hi
    const result=interval(lo,hi,!fixed&&!both)
    return {...(result.ok?result:{low:null,high:null,ok:false}),both,witness}
  }
  function inspect(orders,metric='profit'){
    const ledger=settle(orders)
    const reports=buyers.map((_,i)=>bestResponse(orders,ledger,i,metric))
    const common={lo:[0n,1n],hi:null}
    const bounds=buyers.map((_,i)=>support(orders,ledger,i,common))
    const joint=interval(common.lo,common.hi,bounds.every(t=>t.ok))
    const shared=joint.ok?joint:{low:null,high:null,ok:false}
    return {orders:ledger.rows.map(r=>r.order),metric,ledger,reports,bounds,shared,
      sum:sum(reports.map(r=>r.gain)),max:Math.max(...reports.map(r=>r.gain)),
      stable:reports.every(r=>r.gain===0)}
  }
  // Whenever more than one change is selected, each target order is the
  // independently computed reply to the SAME pre-change profile.
  function apply(snapshot,index=null){
    check(index===null||[0,1,2].includes(index),'请选择企业。')
    return snapshot.orders.map((order,i)=>(index===null||i===index)?[...snapshot.reports[i].order]:[...order])
  }
  return {buyers,suppliers,cases,width,limit,count,settle,inspect,apply}
})()
if(typeof module!=='undefined'&&module.exports)module.exports=PortDeviation

