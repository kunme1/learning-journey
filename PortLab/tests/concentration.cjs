'use strict'
// Independent check of the displayed 20-store concentration table.
// Run node tests/concentration.cjs in PortLab. No DOM, packages or model calls.
const assert = require('node:assert/strict')
const path = require('node:path')
const fs = require('node:fs')
const vm = require('node:vm')
const read = file => fs.readFileSync(path.join(__dirname, '../web/evaluation', file), 'utf8')
const source = read('dataset.js')
assert(source.startsWith('const EVALUATION='))
const EVALUATION = JSON.parse(source.slice('const EVALUATION='.length))

// Let the page generate its real HTML. No browser interactions are needed.
const stage = {}
const node = {querySelectorAll:()=>[],querySelector:()=>null}
const document = {...node, getElementById:id=>id==='stage'?stage:node}
const context = vm.createContext({document,EVALUATION})
for (const file of ['core.js','market.js']) vm.runInContext(read(file),context,{filename:file})
const market = vm.runInContext('views.market',context)
const runs = EVALUATION.market.runs
const sequence = ['base','form','aid','rotate','paired','wallet','ref','refwallet']
const available = sequence.filter(id=>runs.some(r=>r.id===id))
const withExample = runs.find(r=>r.id==='refwallet')
const selected = withExample?.sales>0?'refwallet':available.includes('wallet')?'wallet':
  available.filter(id=>id!=='ref'&&id!=='refwallet').at(-1)
market()
const options = stage.innerHTML.match(/<select id="run">([\s\S]*?)<\/select>/)[1]
assert.deepEqual(Array.from(options.matchAll(/<option value="(\w+)"/g),m=>m[1]),available)
assert(options.includes('value="'+selected+'" selected'), 'unexpected default market')
let n = 0, empty = 0
for (const run of EVALUATION.market.runs) {
  market(run.id)
  if (run.id==='ref'||run.id==='refwallet') {
    assert(!stage.innerHTML.includes('id="ceiling"'),'unexpected price ceilings for a vector run')
    assert(stage.innerHTML.includes('本局免收持有费')&&stage.innerHTML.includes('看 12 家店'))
    assert(stage.innerHTML.includes('120 张终标全部超预算'),'missing vector baseline context')
    if (withExample) {
      assert(stage.innerHTML.includes('data-comparison="ref-refwallet"'),'missing paired vector comparison')
      assert(stage.innerHTML.includes('id="control"'),'missing vector control baseline')
    }
  }
  const result = stage.innerHTML.match(/<table class="shares">[\s\S]*?<tbody>([\s\S]*?)<\/tbody>/)
  assert(result,run.id+' missing concentration table')
  const rows = [...result[1].matchAll(/<tr>(.*?)<\/tr>/gs)]
  assert.equal(rows.length,6)
  for (const [i,row] of rows.entries()) {
    const shops = run.agents.map(store=>({
      id:store.id, units:store.steps[i].soldBy.reduce((s,n)=>s+n,0)
    }))
    assert.equal(shops.length,20)
    const units = shops.map(x=>x.units)
    const q = units.reduce((s,x)=>s+x,0)
    assert.equal(q,run.periods[i].sold)
    const count = units.filter(x=>x>0).length
    const sorted = shops.filter(x=>x.units).sort((a,b)=>b.units-a.units||(a.id<b.id?-1:1))
    const top = sorted.slice(0,4)
    const fields = [...row[1].matchAll(/<t[dh]\b[^>]*>(.*?)<\/t[dh]>/gs)].map(m=>m[1])
    const label = run.id+' t'+(i+1)
    assert.equal(fields.length,7,label)
    assert.deepEqual(fields.slice(0,3),['第 '+(i+1)+' 期',String(q),String(count)],label)
    if (!q) {
      assert.deepEqual(fields.slice(3),['','','',''],label)
      empty++
    } else {
      const cr4 = top.reduce((s,x)=>s+x.units,0)/q
      const hhi = units.reduce((s,x)=>s+(x/q)**2,0)
      let distance = 0
      for (const a of units) for (const b of units) distance += Math.abs(a-b)
      const gini = distance/(2*units.length*q)
      for (const [k,v] of [cr4,hhi,gini].entries()) {
        assert(fields[3+k].length && Math.abs(Number.parseFloat(fields[3+k])/(k?1:100)-v)<=.00005000001,
          label+' metric '+k)
      }
      assert(fields[3].endsWith('%'),label+' missing CR4 units')
      const links = [...fields[6].matchAll(/href="([^"]+)"/g)].map(m=>m[1])
      assert.deepEqual(links,top.map(x=>'#market/'+run.id+'/'+x.id+'/'+(i+1)),label+' ledger links')
    }
    n++
  }
}
console.log(n+' period rows checked from soldBy, including '+empty+' without sales.')

