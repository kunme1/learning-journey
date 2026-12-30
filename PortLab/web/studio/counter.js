'use strict';
function renderCounter(cmp,round){
 const d=cmp.diagnosis?.[round-1];
 if(!d)return '';
 const h=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const head=`<section class="paper pad mt cx" id="explainRound"><div class="row"><h2>哪一步改变了结果</h2><small>第 ${round} 轮 · 同源分支</small></div>`;
 if(!d.ok)return head+`<p class="cx-warn">${h(d.reason)}</p><p>两边若有多个已结算轮次，可先选择首次分叉的那一轮。若要单独检验共付，在政府裁决前暂停，只调整财政额度，再让两边完成下单。</p></section>`;
 const fmt=(x,signed=false)=>Math.abs(x)<5e-4?'0':(x>0&&signed?'+':'')+x.toFixed(3);
 const f=x=>fmt(x,true);
 const price=['A','B'],cx=Object.entries({gap:'缺口改善',profit:'买方毛利增量',subsidy:'财政增支',quantity:'到货增量'});
 const change=d.changed.length?h(d.changed.join('、'))+' 改变了订单':'买方原始申报完全相同';
 const card=(c,i)=>`<div class="cx-cell ${[0,3].includes(i)?'cx-real':''}"><small>${i===0||i===3?'实录':'重算'} · 资金 ${price[i>>1]} × 订单 ${price[i%2]}</small><strong>${fmt(c.gap)}</strong> 合计缺口<small>${h(c.aid)} · 财政 ${fmt(c.subsidy)}</small></div>`;
 const table=(t,v)=>`<div class="cx-scroll"><table><thead><tr>${t.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${v.map(row=>`<tr>${row.map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 const rows=m=>[['先换资金',...m.early.map(f),f(m.total)],['先换订单',...m.late.map(f),f(m.total)],['两序平均',...m.average.map(f),f(m.total)]];
 return head+`<p>${change}。财政额度 ${d.budgets.map(x=>fmt(x)).join(' → ')}。${d.manual?'含人工行动。':''}用原报价重算 ${d.replays} 种组合，不另调模型。</p>
 <div class="cx-grid">${d.cells.map(card).join('')}</div>
 <p class="mut">这里的缺口改善按 A 减 B 计算，正值表示短缺减少。其他指标按 B 减 A 计算。资金项包含额度和最终拨付对象。</p>
 ${cx.map(([k,t],i)=>{let m=d.metrics[k];return `<details ${!i?'open':''}><summary>${t}　${f(m.total)}</summary>
 ${table(['替换次序','资金项','订单项','合计'],rows(m))}
 <p>交互项 ${f(m.interaction)}。${Math.abs(m.interaction)>1e-7?'两个因素的增量相互依赖，单列一种次序会改变解释。':'在这组端点上，两种次序的分项相同。'}</p>
 ${table(['订单分摊','资金 A 下','资金 B 下','两序平均'],m.byBuyer.map(b=>[h(b.actor),f(b.underA),f(b.underB),f(b.avg)]))}</details>`}).join('')}
 <small>订单项在每套资金条件下，按全部买方替换次序的边际变化取平均，再对两种资金条件等权。零值也可能来自预算缩单或配给。跨条件格子是假设重算，不表示买方真实动机。尾数差来自显示舍入。</small></section>`;
}
