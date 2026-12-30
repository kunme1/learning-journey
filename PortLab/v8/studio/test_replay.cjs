'use strict';
// 直接运行实际页面函数，不启动模型、浏览器或服务。仅在内存中替代 DOM 和网络。
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const file = name => fs.readFileSync(path.join(__dirname,name),'utf8');
const load = id => JSON.parse(file('examples/'+id+'.json')).session;
const root=load('8d09c95e7ca9c417'), fork=load('dc274e7c2ea3bb62');
const archives=fs.readdirSync(path.join(__dirname,'examples')).filter(n=>n.endsWith('.json')).map(n=>load(n.slice(0,-5)));
const script=file('web/app.js');
const dom={main:{},pop:{},obContent:{},ca:{},cb:{},cmpRound:{}};
const ctx=vm.createContext({console, structuredClone, document:{getElementById:id=>dom[id]||null}});
const run = src=>vm.runInContext(src,ctx,{timeout:2000});
run(script.slice(0,script.indexOf("document.addEventListener('click'")));
run(file('web/counter.js'));
run("info={models:[{id:'q3',name:'4B'},{id:'q05',name:'0.5B'}]};modal=(title,body,foot)=>{globalThis.dialog={title,body,foot}}");
function setup(r,n,archived){
  const plan=r.events.map(({title,actor,round,stage})=>({title,actor,round,stage}));
  const session=structuredClone(r);
  if(!archived) session.events=session.events.slice(0,n);
  ctx.state={session,plan,next:plan[session.events.length]??null};
  ctx.step=n;
  run('D=state; D.current=configAt(D.session,D.session.events.length);replayCut=step<D.session.events.length?step:null');
}
function readFeed(r,n,archive){
  setup(r,n,archive);
  return run('feed(D.session,atStep())');
}
async function main(){
  let count=0;
  ctx.examples=archives.map(r=>({id:r.id,example:true,name:r.name,parent:r.parent,root:r.root,protocol:r.config.protocol||'v7'}));
  run('D={sessions:examples}');
  const pair=run('examplePair()');
  assert.equal(pair[1].parent,pair[0].id);
  if(archives.some(r=>r.config.protocol==='v8'&&r.parent))assert.equal(pair[0].protocol,'v8');
  for(const branch of archives.filter(r=>r.parent)){
    ctx.pairData={a:archives.find(a=>a.id===branch.parent),b:branch,
      common:{count:branch.cut,changes:0,digest:'测试'},diagnosis:[{ok:false,reason:'首轮核对'},{ok:false,reason:'次轮核对'}]};
    run('cmp=pairData;cmpRound=0;comparePage()');
    assert.match(dom.main.innerHTML,/首轮核对/);
    assert.doesNotMatch(dom.main.innerHTML,/次轮核对/);
    dom.cmpRound.onchange({target:{value:'2'}});
    assert.match(dom.main.innerHTML,/次轮核对/);
  }
  for(const r of archives){
    run('startEditor('+JSON.stringify(r.config)+')');
    assert.equal(run('draft.protocol'),r.config.protocol);
    for(let cut=0;cut<=r.events.length;cut++){
      assert.equal(readFeed(r,cut,false),readFeed(r,cut,true),'同游标实时与归档状态不符 '+cut);
      const choices=run('roleChoices(D.plan,atStep())');
      assert.ok(choices.length && choices.every(([i,s])=>i<=cut && s.actor));
      assert.equal(choices[0][0],r.events.findLastIndex((e,i)=>i<=cut&&e.actor));
      count++;
    }
  }
  const sealed=readFeed(root,8,true);
  assert.ok(sealed.includes('已密封提交')&&!sealed.includes(root.events[7].summary));
  assert.ok(readFeed(root,10,true).includes(root.events[7].summary));
  assert.ok(!readFeed(root,1,true).includes('32 字上限'));
  assert.ok(readFeed(root,2,true).includes('32 字上限'));
  assert.equal(run('textLimit({stage:"voice",action:{声明:"短句"},call:{}})'),'');
  for(const [cut,fund] of [[5,18],[6,0]]){
    setup(fork,cut,true);
    run("roleDetail('B0',atStep())");
    const clicked=ctx.dialog.body.match(/data-act="copyAt" data-v="(\d+)"/);
    assert.equal(+clicked[1],cut);
    await run('handle("copyAt",step)');
    assert.equal(run('draft.fund'),fund);
    assert.equal(run('draft.protocol'),undefined);
    assert.equal(run('D.session.config.fund'),18);
    run('sceneDetails()');
    assert.ok(ctx.dialog.body.includes('共付上限 '+fund+' 点'));
    run('traceHistory()');
    assert.equal(ctx.dialog.body.includes(fork.changes[0].reason),cut===6);
    run('eventDetail(step-1)');
    assert.match(ctx.dialog.foot,/data-act="event" data-v="\d+" disabled/);
  }
  setup(root,8,true);
  run("api=async()=>({source:'model',actor:'B1',fields:[],messages:[{role:'user',content:'角色可见的输入'}]})");
  await run('showObservation(8)');
  assert.ok(dom.obContent.innerHTML.includes('角色可见的输入'));
  assert.ok(!dom.obContent.innerHTML.includes(root.events[7].summary));
  const stable=dom.obContent.innerHTML;
  run("api=async()=>({source:'model',actor:'B1',fields:[],messages:[{role:'user',content:'下一轮'}]})");
  await run('showObservation(18)');
  assert.equal(dom.obContent.innerHTML,stable);
  // 先发起旧请求，后切换角色，新视图不可被迟到结果覆盖。
  run("api=()=>new Promise(resolve=>{globalThis.finishOld=resolve})");
  const pending=run('showObservation(5)');
  run("api=async()=>({source:'human',actor:'B1',fields:[],messages:[{role:'user',content:'新选择'}]})");
  await run('showObservation(8)');
  run("finishOld({source:'model',actor:'M1',fields:[],messages:[{role:'user',content:'已过时'}]})");
  await pending;
  assert.ok(dom.obContent.innerHTML.includes('新选择')&&!dom.obContent.innerHTML.includes('已过时'));
  assert.ok(dom.obContent.innerHTML.includes('未调用模型'));
  assert.ok(run("protocol({protocol:'v8'})").includes('停供单不占预算'));
  assert.ok(run("protocol(D.session.config)").includes('V7 兼容'));
  console.log('页面逻辑通过。'+count+' 个游标状态、历史配置、密封、短句上限、角色输入和迟到响应均已检查。');
}
main().catch(e=>{console.error(e);process.exitCode=1});
