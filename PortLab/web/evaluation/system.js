'use strict'
;(()=>{
 const failColors=[colors[0],colors[1]]
 function failures(key){
   const {summary:q,rules,sessions,limits,paper,blindspots}=EVALUATION.failures
   const current=rules.find(r=>r.id===key)||rules[0]
   const maximum=Math.max(1,...rules.map(x=>x.positive))
   const cases=sessions.map(s=>[
     `<a class="inline" href="../studio/index.html#room/${s.id}">${esc(s.label)} ↗</a>`,
     s.rounds,s.events,s.calls,s.reused,s.alerts,s.losses,s.zeroOrders])
   const chart=rules.map((r,i)=>meter(
     r.title,[[r.detected/maximum,r.detected,failColors[0]],[r.coarseDetected/maximum,r.coarseDetected,failColors[1]]],r.id,r===current)).join('')
   const loss=total(sessions.map(x=>x.losses)),zeros=total(sessions.map(x=>x.zeroOrders))
   renderHTML('failures',
      title('协议检查　 /　 受控故障注入','亏损订单也算系统出错吗？',
       `检查两港、东港各一组原局和分支。${loss} 张亏损单和 ${zeros} 张零订单并未触发协议告警。另在这 ${sessions.length} 份档案上注入 ${q.positive} 个预设故障，构造 ${q.negative} 个配对对照。`)+
      `<div class="split failures">
       <section class="paper">
        <div class="bar"><h2>各规则检出的故障数</h2>${tag('点击查看注入方式')}</div>
        ${legend([['分项检查',failColors[0]],['仅检查结束状态与现金平衡',failColors[1]]])}
        <div class="meterset" id="rulebars">${chart}</div>
        <p class="muted">条长表示检出次数。不同规则的可注入位置数不同，同一条记录可用于多项测试。</p><a href="#failures/blind" class="inline">再看七项规则漏掉的 ${blindspots.summary.n} 个样本 ↓</a>
       </section>
       <section class="paper dark detail" aria-live="polite" id="ruleInfo">
         <div class="bar"><span class="eyebrow">检查项 ${String(rules.indexOf(current)+1).padStart(2,'0')} / ${String(rules.length).padStart(2,'0')}</span>
         ${group('ruleDirection','切换检查项',[['prev','←'],['next','→']],'')}</div>
         <h2>${esc(current.title)}</h2><p>${esc(current.check)}</p>
         ${stats([['分项检出',current.detected+' / '+current.positive],['简单对照',current.coarseDetected+' / '+current.positive],['误报',current.falseAlarms+' / '+current.negative]])}
         <div><h3><i class="dot warm"></i>故障样本</h3><p>${esc(current.mutation)}</p></div>
         <div><h3><i class="dot"></i>阴性对照</h3><p>${esc(current.control)}</p></div>
         <p class="muted">参考分类　${esc(current.mast)}</p>
       </section>
      </div>
      ${footnote('怎样解释检出率',`分项检查检出 ${q.detected} / ${q.positive} 个预设故障，简单对照检出 ${q.coarseDetected} / ${q.positive} 个。在 ${q.negative} 个对照样本中，分项检查误报 ${q.falseAlarms} 次，简单对照误报 ${q.coarseFalseAlarms} 次。覆盖面取决于注入方式，不能据此推断实际运行时的故障率。`)}
      <section class="full" id="blind">
        <div class="bar"><h2>哪些问题还要靠完整重放？</h2>${tag('另测 '+blindspots.summary.n+' 个样本','amber')}</div>
        <p>再有意改变七项规则没有覆盖的细节，对照逐步重放的结果。完整重放核对原协议、原提示模板和原始回复。</p>
        ${table(['故障类型','修改方式','样本','七项检出','重放检出'],blindspots.tests.map(r=>[esc(r.title),esc(r.change),r.n,r.local,r.replay]),'blind')}
        ${note('在这组刻意选择的盲区中，七项规则检出 '+blindspots.summary.local+' 个，完整重放检出 '+blindspots.summary.replay+' 个。这里的两批样本分别回答不同问题，不能合并推算总体检出率。','warn')}
      </section>
      <section class="full">
       <div class="bar"><div><div class="eyebrow">原始档案</div><h2>回到每场推演</h2></div>${tag(q.rounds+' 轮 · '+q.events+' 步')}</div>
       <p>原记录中有 ${q.alerts} 条协议告警、${loss} 张亏损订单和 ${zeros} 张零订单。亏损和停购是市场结果。只有违反权限、信息边界、结算等协议约束时才记录告警。</p>
       ${table(['档案','轮次','步骤','模型记录','继承记录','告警','亏损单','零单'],cases)}
       <p class="muted">${q.calls} 条模型记录中包含 ${q.reused} 条分支继承记录，去重后为 ${q.uniqueCalls} 次调用。点选档案可在工作台逐步回看。</p>
       ${details('检查范围和研究依据',
          limits.map(x=>`<p>${esc(x)}</p>`).join('')+
          `<p>分类借鉴 MAST 对协作任务的故障研究。这里检查交易协议中的可见记录，无法直接复现论文中的语义分类。</p>`+
          (paper?.url?`<p><a class="inline" href="${esc(paper.url)}" rel="noreferrer" target="_blank">${esc(paper.title)} ↗</a></p>`:''))}
      </section>`)
   const pick=id=>{
     recordHash('failures/'+id)
     const y=scrollY
     failures(id);window.scrollTo(0,y)
   }
   wire('#rulebars button',b=>{pick(b.dataset.key);all('#rulebars button').find(x=>x.dataset.key===b.dataset.key)?.focus({preventScroll:true})
     if(innerWidth<=780)$('ruleInfo').scrollIntoView({block:'nearest'})})
   onGroup('ruleDirection',dir=>pick(rules[(rules.indexOf(current)+rules.length+(dir==='next'?1:-1))%rules.length].id))
 }
 views.failures=failures
 const metricNames={p50:'P50',p95:'P95',p99:'P99',rate:'吞吐量'}
 const kinds={state:'读取场次',game:'完成新局',fork:'建立分支'}
 const taskText={state:'在不同长度的场次列表中反复读取同一场两港推演。每个客户端收到响应后再发下一次请求。',game:'创建一场新局，人工重放 20 次既有行动，每步读回状态，完成两轮结算和结果核对。',fork:'从既有档案创建一条分支，读取并核对分支结果。'}
 const loadKey=r=>r.kind+'-'+r.sessions+'-'+r.clients
 const loadLabel=r=>r.kind==='state'?`${r.sessions} 档 · ${r.clients} 并发`:kinds[r.kind]
 let metric='p95'
 function load(raw=''){
   const [key,mode]=raw.split('/')
   if(Object.hasOwn(metricNames,mode))metric=mode
   const {rounds,rows}=EVALUATION.load
   const count=k=>total(rows.filter(x=>x.kind===k).map(x=>x.base.ok+x.patch.ok))
   const tail=rows.find(r=>r.kind==='state'&&r.sessions===64&&r.clients===8)
   const current=rows.find(r=>loadKey(r)===key)||rows.find(r=>r.kind==='state'&&r.sessions===64&&r.clients===4)||rows[0]
   const isRate=metric==='rate'
   const units=isRate?'次 / 秒':'毫秒'
   const a=current.base[metric],b=current.patch[metric],delta=a?b/a-1:null
   const ceiling=Math.max(...rows.flatMap(r=>[r.base[metric],r.patch[metric]]),1e-9)
   const name=metricNames[metric]
   const readable=x=>fmt(x,isRate?1:3)
   const changeText=delta===null?'无法计算变化率':(delta===0?'保持不变':(delta>0?'增加 ':'减少 ')+pct(Math.abs(delta)))
   const chart=rows.map(r=>meter(loadLabel(r),[[r.base[metric]/ceiling,readable(r.base[metric]),colors[2]],[r.patch[metric]/ceiling,readable(r.patch[metric]),colors[0]]],loadKey(r),r===current)).join('')
   const meta=[['成功操作',['ok','n']],['成功操作 / 秒','rate'],['P50 · 毫秒','p50'],['P95 · 毫秒','p95'],['P99 · 毫秒','p99']]
   const cell=(r,k)=>Array.isArray(k)?r.ok+' / '+r.n:fmt(r[k],3)
   const deltaNote=isRate?`吞吐量为原版的 ${fmt(b/a,2)} 倍`:`${name} 延迟${changeText}`
   renderHTML('load',
     title('系统性能　 /　 本地工作台','缓存总步数后，读取有多快？',
      '每份档案的轮数和参与者在创建时确定。缓存版只保存由此算出的总步数，避免每次读取场次列表时重复计算。测试未调用大模型。')+
     `<div class="split loading">
       <section class="paper">
         <div class="bar metricbar"><h2>${name}${isRate?'':' 延迟'}</h2>
           ${group('metric','性能指标',Object.entries(metricNames),metric)}
         </div>
         <div class="bar">${legend([['原版',colors[2]],['缓存版',colors[0]]])}<span class="muted">${units} · ${isRate?'越高越好':'越低越好'}</span></div>
         <div class="meterset" id="benchbars">${chart}</div>
         <p class="muted">选择上方任一组，查看样本数与完整的延迟分位数。各组操作的工作量不同，请在组内比较。</p>
       </section>
       <section class="paper dark detail" aria-live="polite" id="perf">
         <div class="eyebrow">当前测试　 /　 ${kinds[current.kind]}</div><h2>${current.kind==='state'?current.sessions+' 份档案 · '+current.clients+' 个客户端':kinds[current.kind]+' · 单客户端'}</h2>
         <p>${taskText[current.kind]}</p>
         ${stats([['原版 · '+units,readable(a)],['缓存版 · '+units,readable(b)]])}
         <p class="signal">${deltaNote}</p>
         ${table(['指标','原版','缓存版'],meta.map(([t,k])=>[t,cell(current.base,k),cell(current.patch,k)]))}
       </section>
     </div>
     ${footnote('读懂分位数','将该组操作按耗时排序，P95 表示约 95% 的操作在该时间内完成。查看 P99 可以观察少量慢请求。吞吐量按单位时间内成功完成的操作计。')}
     <section class="full">
       <div class="bar"><h2>各组成功数和计时</h2>${tag(rounds+' 轮测试')}</div>
       <p>两版共完成 ${integer(count('state'))} 次读取、${count('game')} 场整局和 ${count('fork')} 次分支。64 份档案下增加到 8 个客户端后，缓存版 P95 为 ${fmt(tail.patch.p95)} 毫秒，P99 仍为 ${fmt(tail.patch.p99)} 毫秒。<a class="inline" href="#load/${loadKey(tail)}/p99">查看慢请求 ↑</a></p>
       ${table(['测试组','原版成功数','缓存版成功数','原版耗时 / 秒','缓存版耗时 / 秒','原版 P95 / 毫秒','缓存版 P95 / 毫秒'],
          rows.map(r=>[loadLabel(r),r.base.ok+' / '+r.base.n,r.patch.ok+' / '+r.patch.n,fmt(r.base.seconds),fmt(r.patch.seconds),fmt(r.base.p95),fmt(r.patch.p95)]))}
       <p class="muted">读取测试固定档案数量。新局和分支测试在同一轮中交替进行，每轮从 4 份档案增加到 54 份。结果只描述本地工作台的服务与存储开销，不能代表模型生成速度、在线站点性能或公网承载能力。</p>
       ${details('测试环境与计时边界','<p>客户端与服务端运行在同一台机器上。每次 HTTP 请求单独建连。小组为 4 份示例，大组额外复制 60 份档案，增加列表长度。复制的档案不增加独立市场样本。</p><p>原版与缓存版交替先测。每个读取组先预热，再分四轮共测 640 次，分位数由合并后的耗时排序得到。吞吐量按成功操作数除以各批总时长，计入请求之间的响应核对时间。公开汇总只含分组统计，无法从中还原逐次计时。</p>')}
     </section>`)
   onGroup('metric',m=>{metric=m;recordHash('load/'+loadKey(current)+'/'+metric);load(loadKey(current));all('#metric button').find(b=>b.dataset.id===metric)?.focus({preventScroll:true})})
   wire('#benchbars button',b=>{
     recordHash('load/'+b.dataset.key+'/'+metric)
     const y=scrollY;load(b.dataset.key);window.scrollTo(0,y)
     all('#benchbars button').find(x=>x.dataset.key===b.dataset.key)?.focus({preventScroll:true})
     if(innerWidth<=780)$('perf').scrollIntoView({block:'nearest'})
   })
 }
 views.load=load
})()
