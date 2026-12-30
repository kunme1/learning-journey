/* 离线协商舞台。只画已提交的记录和已结算的实物流。 */
(() => {
  'use strict';
  const ns = 'http://www.w3.org/2000/svg', registry = new WeakMap();
  const ink = '#122f42', muted = '#536c78', green = '#006e62', clay = '#b95427';
  const names = {G:'机构', S:'供方', B:'买方', M:'媒体'};
  const colors = {G:'#193e54', S:'#00766b', B:'#4267a0', M:'#986422'};
  const icons = {
    G:'M-9 -4L0 -9L9 -4Z M-8 7H8 M-6 -1V4 M-2 -1V4 M2 -1V4 M6 -1V4',
    S:'M-8 7V-7H-5V-1L1 -5V-1L8 -5V7Z M-5 3H-3 M0 3H2 M5 3H5.5',
    B:'M-9 -3H9L6 7H-6Z M-6 -3L-2 -8 M6 -3L2 -8 M-3 0L-2 4 M3 0L2 4',
    M:'M-8 -7H5V5Q5 7 7 7H-6Q-8 7 -8 5Z M5 -3H9V5Q9 7 7 7 M-5 -4H2 M-5 0H-2V3H-5Z M1 0H2 M1 3H2'
  };
  const stages = {voice:'机构表态', quote:'供应报价', press:'媒体报道', policy:'共付裁决', order:'采购申报', settle:'市场结算'};
  const stageGroup = {voice:'G', quote:'S', press:'M', policy:'G', order:'B'};
  const clamp = (x,a,b) => Math.max(a,Math.min(b,x));
  const fmt = x => !Number.isFinite(x) ? '—' : x>0 && x<.01 ? '<0.01' : String(+x.toFixed(2));
  const short = (s,limit) => {
    let len=0, out='';
    for(const ch of String(s||'')){
      len += /[ -~]/.test(ch) ? .58 : 1;
      if(len > limit) return Array.from(out).slice(0,-1).join('')+'…';
      out+=ch;
    }
    return out;
  };
  function draw(el,tag,attrs={},content=null){
    const node=document.createElementNS(ns,tag);
    for(const [key,value] of Object.entries(attrs))if(value!=null)node.setAttribute(key,String(value));
    if(content!==null)node.textContent=String(content);
    el.appendChild(node);
    return node;
  }
  function html(el,tag,cls='',content=null){
    const node=document.createElement(tag);
    if(cls)node.className=cls;
    if(content!==null)node.textContent=String(content);
    el.appendChild(node);
    return node;
  }
  const text=(el,x,y,s,size=12,fill=ink,weight=500,anchor='middle',cls='')=>
    draw(el,'text',{x,y,fill,'text-anchor':anchor,'font-size':size,'font-weight':weight,class:cls},s);
  const circle=(el,x,y,r,fill,style={})=>draw(el,'circle',{cx:x,cy:y,r,fill,...style});
  const line=(el,d,stroke,width,attrs={})=>draw(el,'path',{d,stroke,'stroke-width':width,fill:'none',...attrs});
  const byKind=(agents,k)=>agents.filter(a=>a.kind===k);
  let serial=0;

  function roundState(config,events,next,active){
    const agents=config.agents||[], last=events.at(-1), settled=last?.stage==='settle'&&!!last.ledger;
    const round=(settled?last.round:next?.round||last?.round)||1;
    const current=events.filter(e=>e.round===round);
    const info={agents,last,ledger:settled?last.ledger:null,next,active,round,current,
      rounds:config.rounds||1, product:config.product||'市场',rate:config.rate,fund:config.fund};
    const actions=new Map();
    const published=new Set();
    for(const [stage,k] of Object.entries(stageGroup)){
      const records=current.filter(e=>e.stage===stage);
      const required=stage==='policy'?['G0']:byKind(agents,k).map(a=>a.id);
      // 阶段内密封。采购订单从不进入参与者的公共看板。
      if(stage!=='order'&&required.length&&required.every(id=>records.some(e=>e.actor===id)))published.add(stage);
    }
    for(const e of current)if(e.actor)actions.set(e.actor,e);
    return {...info,actions,published};
  }

  function badge(agent,state){
    const {actions,ledger,published}=state;
    const e=actions.get(agent.id),a=e?.action;
    if(ledger&&['S','B'].includes(agent.kind)){
      const row=(agent.kind==='S'?ledger.sellers:ledger.buyers)?.find(r=>r.id===agent.id);
      if(row)return (agent.kind==='S'?'发 ':'收 ')+fmt(row.quantity);
    }
    if(!e||!a)return '';
    if(e.stage==='order')return '已封单';
    if(!published.has(e.stage))return '已密封';
    if(e.stage==='voice')return a.立场||'已表态';
    if(e.stage==='quote')return '价'+fmt(a.报价)+' 量'+fmt(a.供量);
    if(e.stage==='policy')return a.对象==='不拨付'?'不拨付':'选 '+a.对象;
    if(e.stage==='press')return a.建议==='不拨付'?'不拨付':'荐 '+a.建议;
    return '';
  }

  function positions(W,agents){
    const small=W<565,compact=W<740;
    const G=byKind(agents,'G'),S=byKind(agents,'S'),B=byKind(agents,'B'),M=byKind(agents,'M');
    const n=Math.max(B.length,S.length);
    const H=small ? Math.max(386,(n-1)*64+(M.length?234:163)) :
      Math.round(clamp(W*.455,Math.max(366,(n-1)*46+205),438));
    const cx=W/2,cy=H/2+(M.length?0:18);
    const sideX=small?clamp(W*.132,36,56):clamp(W*.182,101,290);
    const r=small?14:compact?16:18;
    const nodes=[];
    for(const group of [G,M]){
      const count=group.length;
      if(!count)continue;
      const span=small?Math.min(113,(W-10)/count):Math.min(129,(W-sideX*2-4)/count);
      group.forEach((agent,i)=>{
        const col=i-(count-1)/2,high=agent.kind==='G';
        const y=high?31+Math.abs(col)*3:H-58-Math.abs(col)*3;
        nodes.push({agent,x:cx+span*col,y,side:false,r,
          nameWidth:span-5,high});
      });
    }
    // 保留上下两排角色的独立文字带。即使 5×6 笔交付全非零，曲线也不穿过机构和媒体。
    const y0=small?108:110, y1=H-(M.length?(small?125:100):(small?55:40));
    for(const group of [S,B]){
      const count=group.length;
      const gap=Math.min(small?111:118,(y1-y0)/Math.max(1,count-1));
      group.forEach((agent,i)=>{
        const left=agent.kind==='S',off=(i-(count-1)/2)*gap;
        const shift=small?0:Math.pow(Math.abs(off)/((y1-y0)/2),1.65)*(W*.035);
        const x=sideX+shift;
        nodes.push({agent,x:left?x:W-x,y:(y0+y1)/2+off,side:true,left,r,
                    nameWidth:small?x*2-7:x-r-25});
      });
    }
    const radius=Math.floor(Math.min(small?70:87,(H-(M.length?192:157))/2,
                                      (W-sideX*2-2*r-32)/2));
    return {W,H,cx,cy,nodes,r,small,compact,radius};
  }

  function surface(svg,geom,uid,settled){
    const {W,H,cx,cy,radius,small}=geom;
    const defs=draw(svg,'defs');
    const pattern=draw(defs,'pattern',{id:uid,width:19,height:19,patternUnits:'userSpaceOnUse'});
    circle(pattern,9,9,.85,'#83a69b',{opacity:.19});
    draw(svg,'rect',{width:W,height:H,fill:'url(#'+uid+')'});
    if(settled)return;
    // 周圈与刻度只是座位与阶段指示，不表示角色间的消息传递。
    for(let i=0;i<2;i++){
      draw(svg,'ellipse',{cx,cy,rx:Math.max(radius+8,W*(small?.345:.331))-i*12,
        ry:H*(small?.316:.368)-i*12,stroke:i?'#e2ebe6':'#ccded7',fill:'none',
        'stroke-width':1,'stroke-dasharray':i?'2 6':'none',opacity:.86});
    }
  }

  function middle(svg,geom,state){
    const {cx,cy,radius:R,small,nodes}=geom;
    const {last,next,active,round,current,agents,rounds}=state;
    const recent=last?.round===round?last:null;
    const prev=nodes.find(p=>p.agent.id===recent?.actor),now=nodes.find(p=>p.agent.id===next?.actor);
    const serverBusy=active&&next?.stage==='settle';
    for(const [n,color,moving] of [[prev,clay,false],[now,green,true]]){
      if(!n)continue;
      const qx= (n.x+cx)/2+(n.y-cy)*.1,qy=(n.y+cy)/2-(n.x-cx)*.1;
      const path='M'+n.x+' '+n.y+' Q'+qx+' '+qy+' '+cx+' '+cy;
      line(svg,path,'#fffefa',5);
      line(svg,path,color,1.85,{opacity:moving?.87:.62,
        class:moving&&active?'ar-thread':'','stroke-dasharray':moving?'3 6':null});
    }
    const g=draw(svg,'g',{transform:'translate('+cx+' '+cy+')','aria-hidden':'true'});
    circle(g,0,2,R+6,'#adc7bc',{opacity:.2});
    circle(g,0,0,R+5,'#fffefa',{stroke:'#ccded6'});
    const total=agents.length+2,f=clamp(current.length/total,0,1),c=2*Math.PI*R;
    circle(g,0,0,R,'#fff',{stroke:'#e5ede8','stroke-width':3});
    if(f>0)circle(g,0,0,R,'none',{stroke:green,'stroke-width':3,'stroke-linecap':'round',
                            'stroke-dasharray':c*f+' '+c*(1-f),transform:'rotate(-90)'});
    const stage=next?.stage||recent?.stage;
    const headline=stage?stages[stage]:short(state.product,6);
    const mode=serverBusy?'核算中':next?.stage==='settle'?'待结算':active&&now?'决策中':now?'下一位':'已提交';
    const main=now?now.agent.id+' · '+mode:mode;
    text(g,0,-R*.58,'第 '+round+' / '+rounds+' 轮',small?10.5:12,muted,550);
    text(g,0,-R*.22,headline,small?16:18.5,ink,700);
    text(g,0,R*.1,main,small?12:14,green,650);
    line(g,'M-'+R*.55+' '+R*.26+' H'+R*.55,'#dce7e2',1);
    if(prev){
      const b=badge(prev.agent,state);
      text(g,0,R*.47,'上步 '+prev.agent.id+' · '+stages[recent.stage],small?10:11,clay,580);
      text(g,0,R*.68,b||'已提交',small?10.5:12,ink,590);
    }else{
      text(g,0,R*.48,short(state.product,small?7:10),small?11:12,ink,600);
      text(g,0,R*.67,'S0 附加税 '+fmt(state.rate)+'%',small?9.5:11,muted,500);
    }
  }

  function routesFor(geom,ledger){
    const {nodes,small,r}=geom;
    const index=new Map(nodes.map(n=>[n.agent.id,n]));
    const flows=(ledger?.flows||[]).filter(f=>f.quantity>0&&index.get(f.from)?.agent.kind==='S'
      &&index.get(f.to)?.agent.kind==='B');
    const max=Math.max(1,...flows.map(f=>f.quantity));
    const sourceColors=['#007a68','#376b9a','#995d2b','#596a89','#427b44'];
    const offset=(key,f)=>{
      const peers=flows.filter(item=>item[key]===f[key]);
      return peers.length>1?(peers.indexOf(f)/(peers.length-1)-.5)*r*1.4:0;
    };
    return flows.map(f=>{
      const p=index.get(f.from),q=index.get(f.to);
      const x1=p.x+r+3,x2=q.x-r-4,y1=p.y+offset('from',f),y2=q.y+offset('to',f);
      const w=x2-x1;
      const t=small?.32:.365;
      const path='M'+x1+' '+y1+' C'+(x1+t*w)+' '+y1+' '+(x2-t*w)+' '+y2+' '+x2+' '+y2;
      const color=sourceColors[Number(f.from.slice(1))]||green;
      const width=1.4+(small?4.1:6.5)*Math.sqrt(f.quantity/max);
      const at=u=>{
        const v=1-u;
        return {x:x1+w*(3*t*v*v*u+3*(1-t)*u*u*v+u*u*u),y:y1+(y2-y1)*u*u*(3-2*u)};
      };
      return {f,path,color,width,at};
    }).sort((a,b)=>b.f.quantity-a.f.quantity);
  }

  function drawFlows(layer,geom,routes,focus=''){
    const {small,cx,cy,nodes,W,H,r}=geom;
    const targets=routes.filter(b=>!focus||b.f.from===focus||b.f.to===focus);
    layer.replaceChildren();
    if(!routes.length){
      text(layer,cx,cy-3,'本轮没有交付',small?15:18,ink,640);
      text(layer,cx,cy+19,'实交数量为零',12,muted);
      return;
    }
    for(const b of routes){
      if(!targets.includes(b))line(layer,b.path,'#bccbc7',1.4,{opacity:.37});
    }
    for(const {f,path,color,width,at} of targets){
      const g=draw(layer,'g',{class:'ar-wire','data-route':f.from+'-'+f.to});
      const alpha=targets.length<8?.82:.53;
      line(g,path,'#fff',width+1.5,{opacity:.86});
      line(g,path,color,width,{opacity:alpha,'stroke-linecap':'round'});
      if(targets.length<10)line(g,path,'#fff',1.15,{class:'ar-flow-motion',opacity:.72});
      // 箭头是账本中的实际交付方向，不表示建议、表态或心理影响。
      const tip=at(1),h=clamp(width,3,6);
      draw(g,'path',{d:'M'+tip.x+' '+tip.y+' l-'+(h+2)+' -'+h+' v'+(2*h)+' Z',fill:color});
    }
    const boxes=[];
    const dense=!focus&&targets.length>(small?4:7);
    const labelLimit=dense?(small?3:5):targets.length;
    // 高密度结算图按货量优先贴数值，完整矩阵始终可查。聚焦单点时标在对端。
    for(const {f,color,at} of targets){
      if(boxes.length>=labelLimit)break;
      const label=fmt(f.quantity),size=small?10.5:11.5;
      const w=Math.ceil(size*.63*label.length)+11,h=small?17:19;
      const candidates=focus?(focus===f.from?[.82,.75,.6,.45]:[.18,.25,.4,.55]):
        [.5,.34,.66,.21,.79,.42,.58,.12,.88];
      for(const t of candidates){
        const {x,y}=at(t);
        if(x-w/2<6||x+w/2>W-6||y-h/2<5||y+h/2>H-5)continue;
        if(nodes.some(n=>small
          ? Math.abs(n.x-x)<n.nameWidth/2+w/2+4 && y>n.y-r-4-h/2 && y<n.y+r+32+h/2
          : Math.abs(n.x-x)<r+5+w/2 && Math.abs(n.y-y)<r+6+h/2))continue;
        if(boxes.some(b=>Math.abs(b.x-x)<(w+b.w)/2+6&&Math.abs(b.y-y)<h+5))continue;
        const g=draw(layer,'g',{class:'ar-number','aria-label':f.from+' 交付 '+f.to+' '+label});
        draw(g,'rect',{x:x-w/2,y:y-h/2,rx:5,width:w,height:h,fill:'#fffefa',stroke:color,'stroke-opacity':.38});
        text(g,x,y+size*.34,label,size,color,680);
        boxes.push({x,y,w});break;
      }
    }
    if(!targets.length)text(layer,cx,cy,'该方本轮无实交量',13,muted,600,'middle','ar-accent');
  }

  function actorNode(svg,node,geom,state,onPick,highlight){
    const {agent,x,y,side,left,r,nameWidth}=node,{small}=geom;
    const id=agent.id,base=colors[agent.kind]||ink;
    const pending=state.next?.actor===id,working=pending&&state.active;
    const previous=state.last?.actor===id;
    const value=badge(agent,state);
    const tail=working?'决策中':pending?'待决策':value;
    const title=id+' '+agent.name+' · '+names[agent.kind]+(tail?' · '+tail:'')+
      (previous?' · 上一步':'')+'。查看角色记录';
    const group=draw(svg,'g',{class:'ar-agent',role:'button',tabindex:0,'data-actor':id,
      'aria-label':title,transform:'translate('+x+' '+y+')'});
    draw(group,'title',{},title);
    const stack=small||!side;
    const labelSize=small?10.5:geom.compact?12:13;
    const subSize=small?10:11.5;
    const fullWidth=r+10+nameWidth;
    draw(group,'rect',{class:'ar-hit',x:stack?-nameWidth/2:left?-fullWidth:-r-6,y:-r-6,
      width:stack?Math.max(nameWidth,40):fullWidth+r+6,height:stack?r*2+38:r*2+12,rx:7});
    if(working)circle(group,0,0,r+4,'none',{stroke:green,'stroke-width':2,class:'ar-node-pulse'});
    if(pending||previous)circle(group,0,0,r+4,'#fffefa',{stroke:previous?clay:green,
        'stroke-width':previous||working?2.1:1.45,'stroke-dasharray':pending&&!working?'3 3':null});
    circle(group,0,0,r+7,'none',{stroke:base,'stroke-width':1.5,class:'ar-keyline'});
    circle(group,0,0,r,base,{class:'ar-core'});
    const mark=draw(group,'g',{transform:'scale('+(r/17)+')'});
    line(mark,icons[agent.kind], '#fff',1.62,{'stroke-linecap':'round','stroke-linejoin':'round'});
    if(previous){
      circle(group,r*.78,-r*.86,6.25,clay,{stroke:'#fffefa','stroke-width':1.5});
      line(group,'M'+(r*.78-2.7)+' '+(-r*.86)+' l2 2 l3.8 -4','#fff',1.3,{'stroke-linecap':'round'});
    }
    const xLabel=stack?0:(left?-1:1)*(r+12);
    const anchor=stack?'middle':left?'end':'start';
    const label=short(agent.name,nameWidth/labelSize-.17);
    const lines=stack?[r+15,r+15+(small?12.5:15)]:[-2.8,13];
    text(group,xLabel,lines[0],label,labelSize,ink,650,anchor,'ar-label ar-accent');
    let status=id+(tail?' · '+tail:'');
    if(status.length*subSize*.69>nameWidth){
      if(state.ledger&&side)status=id+' '+fmt((agent.kind==='S'?state.ledger.sellers:state.ledger.buyers)?.find(a=>a.id===id)?.quantity);
      else if(agent.kind==='S'&&value.startsWith('价')&&!pending){
        status=id+' '+(nameWidth<76?value.split(' ')[0]:value.replaceAll(' ',''));
      }
      else status=id+' '+tail;
    }
    text(group,xLabel,lines[1],short(status,Math.max(5,nameWidth/subSize)),subSize,previous?clay:pending?green:muted,
         pending||previous?650:520,anchor,'ar-accent');
    group.addEventListener('click',()=>onPick(id));
    group.addEventListener('keydown',e=>{
      if(e.key==='Enter'||e.key===' '){e.preventDefault();if(!e.repeat)onPick(id)}
    });
    group.addEventListener('pointerenter',e=>{if(e.pointerType!=='touch')highlight(id)});
    group.addEventListener('pointerleave',()=>highlight(''));
    group.addEventListener('focus',()=>highlight(id));
    group.addEventListener('blur',()=>highlight(''));
    return group;
  }

  function matrix(parent,ledger,uid,onPick){
    const pane=html(parent,'div','ar-breakdown');
    pane.hidden=true;
    pane.id=uid+'-flow';
    const scroll=html(pane,'div','ar-scroll');
    const t=html(scroll,'table','ar-matrix');
    t.setAttribute('aria-label','本轮供买实际交付数量');
    const head=html(html(t,'thead'),'tr');
    const col=(tr,who,scope)=>{
      const th=html(tr,'th');
      th.scope=scope;
      const b=html(th,'button','',who);b.type='button';b.onclick=()=>onPick(who);
    };
    html(head,'th','','供方 → 买方');
    for(const buyer of ledger.buyers||[])col(head,buyer.id,'col');
    html(head,'th','','发出合计');
    const body=html(t,'tbody');
    for(const seller of ledger.sellers||[]){
      const tr=html(body,'tr');
      col(tr,seller.id,'row');
      for(const buyer of ledger.buyers||[]){
        const q=ledger.flows.find(f=>f.from===seller.id&&f.to===buyer.id)?.quantity;
        const td=html(tr,'td','',fmt(q));
        if(q===0)td.style.color='#698184';
        if(q!=null)td.title=String(q);
      }
      html(tr,'th','',fmt(seller.quantity));
    }
    const foot=html(html(t,'tfoot'),'tr');
    html(foot,'th','','实收合计');
    for(const b of ledger.buyers||[])html(foot,'th','',fmt(b.quantity));
    html(foot,'th','',fmt(ledger.quantity));
    html(pane,'p','','图线只表示实际交付，密集时优先标注大额。行列合计按原值计算。点击编号查看角色。');
    return pane;
  }

  function legend(shell,state,uid,onPick,ctx){
    const root=html(shell,'div','ar-key');
    const left=html(root,'div','ar-key-items');
    function chip(target,label,cls='',color=''){
      const item=html(target,'span','ar-key-item');
      const point=html(item,'i',cls);
      if(color)point.style.backgroundColor=color;
      html(item,'span','',label);
    }
    for(const k of ['G','S','B','M']){
      const members=byKind(state.agents,k);
      if(members.length)chip(left,names[k]+' '+members.length,'',colors[k]);
    }
    const right=html(root,'div','ar-key-status');
    if(state.ledger){
      const ledger=state.ledger;
      html(right,'span','ar-quantity','第 '+state.round+' 轮实交 '+fmt(ledger.quantity));
      html(right,'span','','缺口 '+fmt(ledger.gap));
      if(ledger.flows?.filter(f=>f.quantity>0).length>4)html(right,'span','','优先标注大额');
      const btn=html(right,'button','ar-toggle');btn.type='button';
      const pane=matrix(shell,ledger,uid,onPick);
      const set=open=>{
        pane.hidden=!open;
        btn.textContent=open?'收起交付表 ↑':'交付明细 ↓';
        btn.setAttribute('aria-expanded',String(open));
        ctx.open=open;
      };
      btn.setAttribute('aria-controls',pane.id);
      set(ctx.open===true);
      btn.onclick=()=>set(pane.hidden);
    }else{
      if(state.last?.actor)chip(right,'上一步','ar-previous');
      if(state.next?.actor)chip(right,state.active?'决策中':'下一位',state.active?'ar-processing':'ar-upcoming');
      html(right,'span','','点角色查看记录');
    }
  }

  function render(ctx){
    const {el,state,uid,onPick}=ctx;
    const W=Math.max(244,Math.round(el.clientWidth||el.getBoundingClientRect().width||800));
    ctx.width=W;
    const geo=positions(W,state.agents);
    const focusId=el.contains(document.activeElement)?document.activeElement?.getAttribute('data-actor'):null;
    const box=document.createDocumentFragment();
    const shell=html(box,'div','ar-board'+(geo.small?' ar-small':''));
    const svg=draw(shell,'svg',{class:'ar-map',viewBox:'0 0 '+W+' '+geo.H,width:W,height:geo.H,
      role:'group','aria-label':state.ledger?'第 '+state.round+' 轮实交网络，左侧供方向右侧买方交付。':'第 '+state.round+' 轮角色协商台，点击任一角色查阅记录。'});
    surface(svg,geo,uid,!!state.ledger);
    const layer=draw(svg,'g');
    const routes=routesFor(geo,state.ledger);
    if(state.ledger)drawFlows(layer,geo,routes);
    else middle(svg,geo,state);
    const groups=new Map();
    let highlighted='';
    function highlight(id){
      if(!state.ledger||id===highlighted)return;
      const filter=id&&/^[SB]/.test(id)?id:'';
      highlighted=filter;
      for(const [key,g] of groups)g.classList.toggle('ar-highlight',filter===key);
      drawFlows(layer,geo,routes,filter);
    }
    for(const n of geo.nodes)groups.set(n.agent.id,actorNode(svg,n,geo,state,onPick,highlight));
    legend(shell,state,uid,onPick,ctx);
    el.replaceChildren(box);
    if(focusId&&groups.has(focusId))groups.get(focusId).focus({preventScroll:true});
  }

  window.renderArena=function(el,config,events=[],next=null,active=false,onPick=()=>{}){
    if(!el)return;
    let ctx=registry.get(el);
    if(!ctx){
      ctx={el,uid:'v8-ar-'+(++serial),width:0,open:false};
      registry.set(el,ctx);
      if(typeof ResizeObserver!=='undefined'){
        ctx.observer=new ResizeObserver(()=>{
          if(el.isConnected&&el.clientWidth>0&&Math.abs(Math.max(244,el.clientWidth)-ctx.width)>1)render(ctx);
        });
        ctx.observer.observe(el);
      }
    }
    ctx.onPick=typeof onPick==='function'?onPick:()=>{};
    ctx.state=roundState(config,events,next,!!active);
    if(!ctx.state.ledger)ctx.open=false;
    render(ctx);
  };
})();
