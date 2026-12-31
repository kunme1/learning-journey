'use strict'
// Independently use a moving book-value ledger and compare the actual HTML
// for each shop, period and product. No network, model calls or packages.
const fs=require('node:fs')
const path=require('node:path')
const vm=require('node:vm')
const assert=require('node:assert/strict')
const read=f=>fs.readFileSync(path.join(__dirname,'../web/evaluation',f),'utf8')
const EVALUATION=JSON.parse(read('dataset.js').split(/^const EVALUATION=/)[1])
const stage={}
const node={querySelectorAll:()=>[],querySelector:()=>null}
const document={...node,getElementById:id=>id==='stage'?stage:node}
const env=vm.createContext({document,EVALUATION})
for(const file of ['core.js','market.js']) vm.runInContext(read(file),env,{filename:file})
const market=vm.runInContext('views.market',env)
const value=s=>Number(s.replaceAll(',',''))
const approx=(actual,target,k)=>assert(Math.abs(actual-target)<.005001,k+' got '+actual+', expected '+target)
for(const run of EVALUATION.market.runs){
  let items=0,loss=0,lines=0,periods=0
  const entries=new Set()
  for(const a of run.agents){
    const stock=Array(8).fill(0),book=Array(8).fill(0)
    for(const s of a.steps){
      const key=run.id+'/'+a.id+'/'+s.t
      market(key)
      const raw=stage.innerHTML.match(/<table class="lossLines">[\s\S]*?<tbody>([\s\S]*?)<\/tbody>/)
      const rows=raw?[...raw[1].matchAll(/<tr>(.*?)<\/tr>/gs)]:[]
      let cost=0
      for(let j=0;j<8;j++){
        const n=s.wonBy[j],q=s.soldBy[j],price=s.prices[j]
        if(n){
          const bids=s.bids.filter(b=>b[0]===j+1)
          assert.equal(bids.length,1,key)
          assert.equal(s.status,'ok',key)
          book[j]+=n*bids[0][2];stock[j]+=n
        }
        if(!q)continue
        assert(q<=stock[j],key)
        const avg=book[j]/stock[j],spent=avg*q
        if(avg-price>1e-8){
          assert(rows.length,key+' missing loss warning')
          const fields=[...rows.shift()[1].matchAll(/<t[dh]\b[^>]*>(.*?)<\/t[dh]>/gs)].map(m=>m[1])
          assert.equal(fields[0],'商品 '+(j+1),key)
          assert.equal(value(fields[1]),q,key)
          assert.equal(value(fields[2]),price,key)
          approx(value(fields[3]),avg,key)
          approx(value(fields[4]),spent-q*price,key)
          assert.equal(value(fields[5]),Math.ceil(avg-1e-8),key)
          loss+=spent-q*price;items+=q;lines++
          entries.add('#market/'+key+'/loss')
        }
        stock[j]-=q;book[j]-=spent;cost+=spent
      }
      assert.equal(rows.length,0,key+' unexpected loss warning')
      approx(s.cogs,cost,key)
      if(raw)periods++
    }
  }
  if(items){
    const summary=stage.innerHTML.match(/<section class="paper marginSummary"[^>]*>([\s\S]*?)<\/section>/)
    assert(summary,run.id)
    const links=new Set([...summary[1].matchAll(/href="([^"]+)"/g)].map(m=>m[1]))
    assert.deepEqual(links,entries,run.id+' missing shop link')
    assert(summary[1].includes(items.toLocaleString('en-US')+' 件低于成本售出'))
    approx(value(summary[1].match(/毛损 <b>(.*?)<\/b>/)[1]),loss,run.id)
  }else assert(!stage.innerHTML.includes('id="losses"'),run.id)
  console.log(run.id,items+' units below cost, '+lines+' line items, '+periods+' shop-periods, gross loss '+loss.toFixed(2))
}

