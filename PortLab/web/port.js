'use strict';
const el=id=>document.getElementById(id), fmt=x=>Math.abs(x)<.0005?'0.000':x.toFixed(3)
function calc(n,w) {
 const bill=2.36*n+2*w,scale=bill>126?126/bill:1
 const x=167/4.36,y=88/4.36, a=n*scale,b=w*scale,rate=Math.min(1,78/(x+y+b))
 const flows=[[x,y,a],[x*rate,y*rate,b*rate]],gain=-.21*a+.15*b*rate,amount=a+b*rate
 return {flows,gain,amount,bill,scale,rate,gap:270-(x+y)*(1+rate)-amount}
}
function diagram({flows}){
 const sum=a=>a.reduce((x,y)=>x+y,0),d=[0,1,2].map(i=>flows[0][i]+flows[1][i])
 const k=.78,c=['#69dcc2','#f4bd76'],sy=[63,177],ty=[42,120,198],names=['设备厂','精炼厂','线材厂']
 const left=sy.map((y,i)=>y-sum(flows[i])*k/2),right=ty.map((y,i)=>y-d[i]*k/2)
 let f='',labels=''
 const tag=(x,y,t,v,anchor,color)=>`<g text-anchor="${anchor}" fill="${color}"><text x="${x}" y="${y-5}" font-size="23" font-weight="600">${t}</text><text x="${x}" y="${y+21}" font-size="21" font-family="monospace">${fmt(v)}</text></g>`
 flows.forEach((ar,i)=>{
  labels+=tag(4,sy[i],i?'西港':'北港',sum(ar),'start',c[i])
  ar.forEach((v,j)=>{
   const a=left[i],b=right[j],h=v*k
   if(v>0)f+=`<path d="M104 ${a} C254 ${a} 322 ${b} 472 ${b} v${h} C322 ${b+h} 254 ${a+h} 104 ${a+h}Z" fill="${c[i]}" fill-opacity="${j==2?.88:.49}"><title>${i?'西港':'北港'}交付给${names[j]} ${fmt(v)}</title></path><path d="M104 ${a}v${h}M472 ${b}v${h}" stroke="${c[i]}" stroke-width="7"/>`
   left[i]+=h;right[j]+=h
  })
 })
 d.forEach((v,j)=>{labels+=tag(576,ty[j],names[j],v,'end',j===2?'#fff':'#d4e6e5')})
 el('sankey').innerHTML=f+labels
}
function render(){
 let n=+el('n').value,w=+el('w').value,z=calc(n,w),base=calc(300,300),diff=z.gap-base.gap
 for(let [k,v] of Object.entries({nv:n,wv:w,in:fmt(z.amount),profit:(z.gain>.0005?'+':'')+fmt(z.gain),gap:fmt(z.gap)}))el(k).textContent=v
 el('profit').style.color=z.gain>=0?'#7fe7ce':'#ffc085'
 el('budget').textContent=z.bill>126+1e-9?`申报总额 ${z.bill.toFixed(2)}，超过预算。两笔订单按原量的 ${(100*z.scale).toFixed(1)}% 参与分配。`:z.bill?`申报总额 ${z.bill.toFixed(2)}，在预算内。西港按申报量的 ${(100*z.rate).toFixed(1)}% 交付。`:'未购买原料，线材厂的资金全部保留。'
 el('why').textContent=!n&&w>=63?'只买西港 63 单位就能用完预算。毛利达到本轮单方最高值，市场缺口却比两港满单多 28.899。':!n&&!w?'停购避免了亏损，但另两家只能补回部分交付，市场缺口比满单多 48.413。':n===300&&w===300?'北港每单位亏 0.21，西港每单位赚 0.15。西港供给有限，实际收入无法抵消北港的亏损。':`与满单相比，企业毛利${z.gain>=base.gain?'增加':'减少'} ${fmt(Math.abs(z.gain-base.gain))}，市场缺口${diff>=0?'增加':'减少'} ${fmt(Math.abs(diff))}。`
 document.querySelectorAll('[data-ord]').forEach(a=>a.setAttribute('aria-pressed',a.dataset.ord===n+','+w))
 diagram(z)
}
function set(n,w){el('n').value=n;el('w').value=w;render()}
for(let id of ['n','w'])el(id).oninput=render
el('reset').onclick=()=>set(300,300)
document.querySelectorAll('[data-ord]').forEach(a=>a.onclick=()=>set(...a.dataset.ord.split(',')))
render()
