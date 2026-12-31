'use strict'
const $=id=>document.getElementById(id)
const all=(q,el=document)=>Array.from(el.querySelectorAll(q))
const esc=v=>String(v??'').replace(/[<>&"']/g,k=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;',"'":'&#39;'}[k]))
const fmt=(v,n=3)=>v==null?'—':(Math.abs(v)<.5*10**(-n)?0:Number(v)).toFixed(n)
const integer=x=>Number(x).toLocaleString('en-US')
const signed=(v,n=3)=>(v>=.5*10**(-n)?'+':'')+fmt(v,n)
const pct=(v,n=1)=>v==null?'—':fmt(100*v,n)+'%'
const total=xs=>xs.reduce((s,x)=>s+x,0)
const mean=xs=>xs.length?total(xs)/xs.length:null
const table=(head,rows,cls='')=>`<div class="scroll" tabindex="0" role="region" aria-label="${esc(head.slice(0,3).join('、'))}等数据表，可横向滚动"><table class="${cls}"><thead><tr>${head.map(k=>`<th scope="col">${esc(k)}</th>`).join('')}</tr></thead><tbody>${rows.map(cols=>`<tr>${cols.map((v,i)=>i?`<td data-column="${esc(head[i])}">${v}</td>`:`<th scope="row">${v}</th>`).join('')}</tr>`).join('')}</tbody></table></div>`
const select=(id,label,options,value)=>`<label>${esc(label)}<select id="${id}">${options.map(([k,v])=>`<option value="${esc(k)}" ${String(value)===String(k)?'selected':''}>${esc(v)}</option>`).join('')}</select></label>`
const group=(id,label,options,value)=>`<div class="switch" id="${id}" role="group" aria-label="${esc(label)}">${options.map(([k,v])=>`<button data-id="${esc(k)}" ${value===''?`aria-label="${esc((k==='prev'?'上一个':'下一个')+label.replace('切换',''))}"`:`aria-pressed="${String(k)===String(value)}"`}>${esc(v)}</button>`).join('')}</div>`
const onGroup=(id,fn)=>{all('button',$(id)).forEach(b=>b.onclick=()=>fn(b.dataset.id))}
const stats=(pairs,cls='')=>`<dl class="stats ${cls}" style="--n:${pairs.length}">${pairs.map(([k,x,n])=>`<div><dt>${esc(k)}</dt><dd>${esc(x)}</dd>${n?`<small>${esc(n)}</small>`:''}</div>`).join('')}</dl>`
const title=(section,heading,preamble)=>`<div class="heading"><div><div class="eyebrow">${esc(section)}</div><h1>${esc(heading)}</h1><p>${esc(preamble)}</p></div><button class="text" id="export" title="导出该视图的公开实验数据">导出数据 <span aria-hidden="true">↓</span></button></div>`
const tag=(t,kind='')=>`<span class="tag ${kind}">${esc(t)}</span>`
const note=(t,kind='')=>`<p class="note ${kind}">${t}</p>`
const details=(t,html)=>`<details><summary>${esc(t)}</summary>${html}</details>`
const item=(t,v)=>`<div class="pair"><span>${esc(t)}</span><b>${esc(v)}</b></div>`
const legend=groups=>`<div class="legend">${groups.map(([t,c])=>`<span><i style="background:${c}"></i>${esc(t)}</span>`).join('')}</div>`
const track=(fraction,c)=>`<span class="track"><i style="width:${Math.max(0,Math.min(100,fraction*100))}%;background:${c}"></i></span>`
const meter=(name,lines,key,active)=>`<button class="meter" data-key="${esc(key)}" aria-pressed="${!!active}"><span>${esc(name)}</span><span class="series">${lines.map(([fraction,value,color])=>`<span>${track(fraction,color)}<b>${esc(value)}</b></span>`).join('')}</span></button>`
const footnote=(label,html)=>`<div class="explain"><h3>${esc(label)}</h3><p>${html}</p></div>`
const colors=['#0a786c','#a96124','#4a69a2','#8f6470','#54796d','#3f595e']
const darkColors=['#81e4c8','#ffbf76','#accafb','#e8aebf','#d3d994','#ffffff']
function download(name,payload){
 const link=document.createElement('a')
 link.href=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:'application/json'}))
 link.download='PortLab-'+name+'.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1200)
}
const views={}
// Track populated tables only. Closed details get their own resize when opened.
const overflowWatcher=typeof ResizeObserver==='function'?new ResizeObserver(entries=>{
 for(const {target} of entries){
   const wide=target.clientWidth>0&&target.querySelector('table').offsetWidth>target.clientWidth+1
   target.classList.toggle('overflows',wide)
   target.tabIndex=wide?0:-1
 }
}):null
function watchTables(){
 if(!overflowWatcher)return
 overflowWatcher.disconnect()
 all('#stage .scroll').forEach(el=>overflowWatcher.observe(el))
}
function renderHTML(tab,html){
 $('stage').innerHTML=html
 watchTables()
 if($('export'))$('export').onclick=()=>download(tab,EVALUATION[tab])
}
function focusAfter(id,callback){
 const focused=document.activeElement,initial=scrollY
 const keep=focused&&focused!==document.body
 callback()
 const saved=$(id)
 if(keep&&saved&&saved.tagName==='SELECT')saved.focus({preventScroll:true})
 if(Math.abs(scrollY-initial)>1)window.scrollTo(0,initial)
}
function change(id,callback){$(id).onchange=e=>focusAfter(id,()=>callback(e.target.value))}
function wire(q,fn){all(q).forEach(b=>b.onclick=()=>fn(b))}

