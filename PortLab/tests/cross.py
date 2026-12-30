"""Cross-check JS settlement on public records and deterministic random markets against Python fractions."""
from pathlib import Path
import json,random,subprocess,sys,os
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'v8/studio'))
import game,scenarios,studio,counter
rng=random.Random(20261230)
def scenarios_to_test():
    for i in range(320):
        sample=scenarios.templates()[-1]
        if i%2:sample.pop('protocol')
        sample['rounds']=1
        sample['rate']=rng.choice([0,100,rng.randint(0,100)])
        sample['fund']=rng.choice([0,100,rng.randint(0,100)])
        ns,nb=rng.randint(1,5),rng.randint(1,6)
        agents=[scenarios.actor('G0','政府','')]
        for j in range(ns):
            agents.append(scenarios.actor('S'+str(j),'供应商','',capacity=rng.randint(1,1000),cost=rng.randint(20,150)))
        for j in range(nb):
            agents.append(scenarios.actor('B'+str(j),'采购商','',cash=rng.randint(1,300),demand=rng.randint(1,300),value=rng.randint(30,250)))
        sample['agents']=agents
        base={'config':sample,'events':[],'changes':[]}
        for step in game.plan(sample):
            fields=game.task(sample,base['events'])['fields']
            opts={}
            for f in fields:
                k=f['key']
                if f['type']=='choice':x=rng.choice(f['options'])
                elif f['type']=='int':x=rng.choice([f['min'],f['max'],rng.randint(f['min'],f['max'])])
                else:x='研究'
                opts[k]=x
            src='human' if step['actor'] else 'engine'
            base['events'].append(studio.event_for(base,opts,src))
        yield base
def run():
    folder=root/'web/studio'
    f=[studio.decode(json.loads((root/'v8/studio/examples'/(i+'.json')).read_text()))for i in ['7ec1462cf3af57f4','1cb481a87f305d09','8d09c95e7ca9c417','dc274e7c2ea3bb62']]
    cases=[counter.diagnose(a,b,studio.common(a,b))for a,b in zip(f[::2],f[1::2])]
    text=(folder/'market.js').read_text()+r'''
const publicRecords=JSON.parse(require('fs').readFileSync('records.js','utf8').split('publicRecords=')[1].trim().slice(0,-1))
const {cases,markets}=JSON.parse(require('fs').readFileSync(0,'utf8'))
const assert=require('node:assert/strict')
const {sessions:s}=publicRecords
let ledgers=0
for(const r of s.concat(markets)){
  for(let i=0;i<r.events.length;i++){
    const e=r.events[i]
    if(!e.ledger)continue
    const got=Market.settle(Market.current(r,i),r.events.slice(0,i),e.round)
    assert.ok(Market.same(e.ledger,got),JSON.stringify(got));ledgers++
  }
}
for(const i of [0,1]){
  const k=Market.compare(s[2*i],s[2*i+1])
  assert.equal(k.common.count,6)
  for(let j=0;j<cases[i].length;j++){
    let a=cases[i][j],b=k.diagnosis[j]
    assert.equal(a.ok,b.ok)
    if(!a.ok)continue
    for(const prop of ['metrics','budgets','actors','replays','changed','manual'])assert.ok(Market.same(a[prop],b[prop]),prop)
    for(let k=0;k<4;k++)for(const prop in a.cells[k])assert.ok(Market.same(a.cells[k][prop],b.cells[k][prop]))
  }
}
console.log(ledgers,'组逐笔账本核对通过，包括 8 个公开轮次、320 个确定性随机市场。')
console.log('两组实录的首轮分摊值、四格账本与第二轮拒绝分解一致。数值绝对误差阈值 1e-8。')
'''
    subprocess.run([os.getenv('NODE','node'),'-e',text],
                   cwd=folder,input=json.dumps({'markets':list(scenarios_to_test()),'cases':cases}),text=True,check=True)
if __name__=='__main__':run()

