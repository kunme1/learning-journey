'use strict'
// node tests/deviation.cjs [deviation dir] [path to studio/examples]
// Test fixture reads both complete archive documents, never private sessions.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const engine=require(path.resolve(process.argv[2]||path.join(__dirname,'../web/deviation'),'engine.js'))
const {buyers,cases,width,inspect,apply,settle}=engine
const examples=process.argv[3]||path.join(__dirname,'../v8/studio/examples')
const close=(x,y)=>assert.ok(Math.abs(x-y)<1e-8,x+' != '+y)
const casesMeta={
  a:{max:14.905901899877195,total:35.79338140510332,quantity:5.093893915131588,orders:[[48,30],[135,56],[287,152]],ties:[32,2,1]},
  b:{max:15.339449541284404,total:34.506327753854194,quantity:62.319400934725316,orders:[[32,85],[26,283],[287,152]],ties:[3,1,1]}
}
const seedGoals=[[0,84],[0,0],[0,63]]
let count=0
for(let j=0;j<2;j++){
  const seed=cases[j],reference=j===0?casesMeta.a:casesMeta.b
  const archive=JSON.parse(fs.readFileSync(path.join(examples,seed.id+'.json'),'utf8')).session
  assert.equal(archive.phase,'finished');assert.equal(archive.id,seed.id)
  const first=archive.events.filter(e=>e.round===1)
  assert.equal(first.length,11)
  const [north,west]=first.filter(e=>e.stage==='quote').map(e=>e.action)
  close(north.报价*(100+archive.config.rate)/100,236);close(west.报价,200)
  assert.equal(north.供量,160);assert.equal(west.供量,78)
  assert.equal(first.find(e=>e.stage==='policy').action.对象,seed.aid)
  assert.equal(archive.changes[0]?.patch?.fund??archive.config.fund,seed.fund)
  for(const x of buyers){
    const a=archive.config.agents.find(t=>t.id===x.id)
    for(let key of ['name','cash','demand','value'])assert.equal(a[key],x[key])
    assert.ok(x.cash/2<x.demand)
  }
  assert.deepEqual(first.filter(e=>e.stage==='order').map(e=>[e.action.向S0,e.action.向S1]),seed.orders)
  const p=inspect(seed.orders),expected=first.at(-1).ledger
  for(const key of ['gap','quantity','profit'])close(p.ledger[key],expected[key])
  p.ledger.rows.forEach((row,i)=>{
    for(const key of ['paid','profit','quantity','gap','scale'])close(row[key],expected.buyers[i][key])
    for(let h=0;h<2;h++)close(row.flow[h],expected.flows.find(f=>f.from==='S'+h&&f.to==='B'+i).quantity)
  })
  close(p.max,reference.max);close(p.sum,reference.total)
  assert.deepEqual(apply(p),seedGoals)
  assert.deepEqual(p.reports.map(r=>r.ties),[217,1,238])
  if(j===0){
    const truth=[[.830475,.832498],[2.091293,2.098036],[1.06836,1.071844]]
    assert.deepEqual(p.bounds.map(r=>[Number(r.low.toFixed(6)),Number(r.high.toFixed(6))]),truth)
    assert.ok(p.bounds.every(r=>r.ok&&!r.both))
  }else{
    assert.deepEqual(p.bounds.map(r=>r.both),[31536,44729,26446])
    assert.ok(p.bounds.every(r=>!r.ok))
  }
  assert.equal(p.shared.ok,false)
  const P=inspect(apply(p))
  assert.equal(P.stable,true);assert.equal(P.sum,0)
  close(P.ledger.gap,192);close(P.shared.high,.2);close(P.shared.low,0)
  const q=inspect(seed.orders,'quantity')
  close(q.sum,reference.quantity);assert.deepEqual(apply(q),reference.orders)
  assert.deepEqual(q.reports.map(r=>r.ties),reference.ties)
  let next=inspect(apply(q),'quantity')
  assert.equal(next.stable,false)
  if(j===0){close(next.sum,8.294882354364775);close(next.ledger.gap,99.42602929532042)}
  for(let metric of ['profit','quantity']){
    const z=metric==='profit'?p:q
    for(let m of z.reports){
      // Compare each point of the optimized scoring raster to a fresh full market settlement.
      for(let n=0;n<width;n++)for(let w=0;w<width;w++){
        const orders=seed.orders.map((a,i)=>i===m.i?[n,w]:a)
        const result=settle(orders).rows[m.i][metric]
        close(result,m.scores[n*width+w]);assert.ok(result<=m.optimal+1e-8)
        count++
      }
    }
  }
  const seen=new Set()
  while(!seen.has(String(next.orders))){
    assert(seen.size<10);seen.add(String(next.orders));next=inspect(apply(next),'quantity')
  }
  assert.deepEqual(next.orders,[[71,0],[38,0],[54,0]])
  assert.deepEqual(apply(inspect(apply(next),'quantity')),next.orders)
}
const Q=inspect([[117,59],[38,59],[125,118]],'quantity')
assert(Q.stable);close(Q.sum,0);close(Q.ledger.gap,270-409.08/2.36)
close(Q.shared.low,2.0161930891303);assert.equal(Q.shared.high,Infinity)
assert.deepEqual(Q.ledger.rows.map(b=>b.flow[1]),[25,25,28])
for(const invalid of [-1,301,0.5,NaN,'1',null])assert.throws(()=>inspect([[1,invalid],[1,1],[1,2]]))
console.log('两份完整首轮档案和全域重算一致，共 '+count.toLocaleString('en-US')+' 个搜索点。')
console.log('P / Q 复验、权重区间、双改进计数、到货同步改报循环和异常输入测试均通过。')
