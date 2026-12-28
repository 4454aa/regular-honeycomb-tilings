/* Offline, data-driven viewer. No network libraries. Color ids are mathematical region ids. */
const $=id=>document.getElementById(id), palette=['#df3e43','#2aaac5','#f7c62f','#6158ba','#a2397d','#13805c','#f18019'];
const color=(i,n)=>n<=7?palette[i%palette.length]:`hsl(${(i*137.50776)%360} 67% 55%)`;
let item,data,caze,n=0,sel=0,ax=.35,ay=-.6,version=0,drag=null;
const catalog=window.__CATALOG__||[];
function list(){
 let last='',parent=$('list');parent.replaceChildren();
 for(const a of catalog){if($('filter').value!=='all'&&a.curvature!==$('filter').value)continue;
  const section=a.curvature+' · '+a.dimension+'D';
  if(section!==last){const h=document.createElement('div');h.className='section';h.textContent=section;parent.append(h);last=section}
  const b=document.createElement('button');b.className='item'+(item===a?' active':'');b.textContent=a.name;const sm=document.createElement('small');sm.textContent=a.schlafli+' · '+a.parts.join(', ')+' parts';b.append(sm);b.onclick=()=>load(a);parent.append(b)
 }
}
function load(a){
 item=a;list();$('title').textContent=a.name.includes(a.schlafli)?a.name:a.name+' '+a.schlafli;$('subtitle').textContent=a.note;
 const tag=++version,s=document.createElement('script');s.src=a.slug+'/geometry.js';s.onload=()=>{if(tag!==version)return;data=window.__PARTITION__;s.remove();init()};s.onerror=()=>{$('status').textContent='Data unavailable';s.remove()};document.head.append(s);
 history.replaceState(null,'','#'+a.slug);
}
function init(){
 $('parts').replaceChildren();for(const c of data.cases){const o=document.createElement('option');o.value=c.parts;o.textContent=c.parts;$('parts').append(o)}
 let def=data.cases.find(c=>c.parts===(item.schlafli==='{4,5}'?7:item.name==='600-cell'?75:3))||data.cases.find(c=>c.parts>1)||data.cases[0];
 $('parts').value=def.parts;sel=0;change()
}
function change(){
 caze=data.cases.find(c=>c.parts===+$('parts').value);n=caze.parts;sel=Math.min(sel,n-1);$('region').replaceChildren();
 for(let i=0;i<n;i++){let o=document.createElement('option');o.value=i;o.textContent='Region '+(i+1);$('region').append(o)}$('region').value=sel;
 $('status').textContent=(caze.orientation||data.orientation||'preserving')==='preserving'?'Orientation-preserving / 保向':'Reflections allowed / 允许反射';
 $('wctl').hidden=data.kind!=='graph4';$('zctl').hidden=data.kind!=='voxels';
 if(data.kind==='voxels'){$('zslice').min=Math.min(...caze.voxels.map(v=>v[3]));$('zslice').max=Math.max(...caze.voxels.map(v=>v[3]));$('zslice').value=$('zslice').max}
 $('gesture').textContent=['surface','graph4','paths','voxels'].includes(data.kind)?'Drag to rotate / 拖动旋转':'';
 $('compareTitle').textContent='Selected region / 单份区域';legend();draw()
}
function legend(){let p=$('legend');p.replaceChildren();for(let i=0;i<n;i++){const b=document.createElement('button');b.className='chip'+(sel===i?' selected':'');const d=document.createElement('span');d.className='swatch';d.style.background=color(i,n);b.append(d,document.createTextNode(String(i+1)));b.title='Isolate region '+(i+1);b.onclick=()=>{sel=i;$('region').value=i;legend();draw()};p.append(b)}}
function context(canvas){const w=Math.max(220,canvas.clientWidth),h=w,dpr=Math.min(2,devicePixelRatio||1);if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr)}const ctx=canvas.getContext('2d');ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);return {ctx,w,h}}
function polygon(ctx,pts,fill,stroke,lw=.7){if(!pts.length)return;ctx.beginPath();ctx.moveTo(...pts[0]);for(let p of pts.slice(1))ctx.lineTo(...p);ctx.closePath();if(fill){ctx.fillStyle=fill;ctx.fill()}if(stroke){ctx.lineWidth=lw;ctx.strokeStyle=stroke;ctx.stroke()}}
function line(ctx,pts,stroke,width=.8){if(pts.length<2)return;ctx.beginPath();ctx.moveTo(...pts[0]);for(let p of pts.slice(1))ctx.lineTo(...p);ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke()}
const point=(ctx,p,c,r)=>{ctx.beginPath();ctx.arc(p[0],p[1],r,0,Math.PI*2);ctx.fillStyle=c;ctx.fill()};
function fg(i,iso){return iso&&i!==sel?'#f3f5f5':color(i,n)}
function geo(a,b){const K=p=>{let d=1+p[0]*p[0]+p[1]*p[1];return [2*p[0]/d,2*p[1]/d]},u=K(a),v=K(b),out=[];for(let i=0;i<=8;i++){let x=u[0]+(v[0]-u[0])*i/8,y=u[1]+(v[1]-u[1])*i/8,t=1+Math.sqrt(Math.max(0,1-x*x-y*y));out.push([x/t,y/t])}return out}
function gpoly(p){return p.flatMap((a,i)=>geo(a,p[(i+1)%p.length]).slice(0,-1))}
function drawPlane(v,iso){
 const {ctx,w,h}=v,isk=data.kind==='disk',r=isk?(caze.radius||1):Math.max(...caze.window.map(Math.abs)),scale=.46*w/r,proj=p=>[w/2+scale*p[0],h/2-scale*p[1]];
 ctx.save();ctx.beginPath();if(isk)ctx.arc(w/2,h/2,scale*r,0,Math.PI*2);else ctx.rect(w/2-scale*r,h/2-scale*r,2*scale*r,2*scale*r);ctx.clip()
 const grid=$('grid').checked,boundary=$('boundary').checked,em=new Map();
 for(const [i,poly] of caze.cells){
   polygon(ctx,(isk?gpoly(poly):poly).map(proj),fg(i,iso),null);
   if(!isk) for(let j=0;j<poly.length;j++){let a=poly[j],b=poly[(j+1)%poly.length],k=[a.map(x=>x.toFixed(6)).join(','),b.map(x=>x.toFixed(6)).join(',')].sort().join('|');let e=em.get(k);if(e)e.ids.add(i);else em.set(k,{line:[a,b],ids:new Set([i])})}
 }
 const edges=isk?caze.edges:[...em.values()].map(e=>e.line);
 const borders=isk?caze.boundaries:[...em.values()].filter(e=>e.ids.size>1).map(e=>e.line);
 if(grid)for(let e of edges)line(ctx,(isk?geo(e[0],e[1]):e).map(proj),'rgba(32,44,52,.64)',Math.max(.58,w/800));
 if(boundary)for(let e of borders){line(ctx,(isk?geo(e[0],e[1]):e).map(proj),'#263746',Math.max(2.4,w/205));line(ctx,(isk?geo(e[0],e[1]):e).map(proj),'white',Math.max(1.35,w/350))}
 ctx.restore();ctx.strokeStyle='#263746';ctx.lineWidth=1;ctx.beginPath();if(isk)ctx.arc(w/2,h/2,scale*r,0,Math.PI*2);else ctx.rect(w/2-scale*r,h/2-scale*r,2*scale*r,2*scale*r);ctx.stroke();
}
function rotation(p){
 let [x,y,z]=p,tw=p.length>3?+$('w').value/100:0;if(p.length>3){let u=p[3];x=x*Math.cos(tw)+u*Math.sin(tw)}
 let c=Math.cos(ay),s=Math.sin(ay),u=x*c+z*s,zz=-x*s+z*c;c=Math.cos(ax);s=Math.sin(ax);return [u,y*c-zz*s,y*s+zz*c]
}
function project3(points,w,h){
 let ps=points.map(rotation),xs=ps.map(p=>p[0]),ys=ps.map(p=>p[1]),minx=Math.min(...xs),maxx=Math.max(...xs),miny=Math.min(...ys),maxy=Math.max(...ys),cx=(minx+maxx)/2,cy=(miny+maxy)/2,k=.89*w/Math.max(maxx-minx,maxy-miny,.1);
 return ps.map(p=>[w/2+(p[0]-cx)*k,h/2-(p[1]-cy)*k,p[2]]);
}
function surface(v,iso){
 const {ctx,w,h}=v,pp=project3(data.vertices,w,h),ids=Array(data.N);
 caze.groups.forEach((g,i)=>g.forEach(x=>ids[x]=i));
 const faces=data.faces.map((f,i)=>[f,i,f.reduce((s,j)=>s+pp[j][2],0)/f.length]);faces.sort((a,b)=>a[2]-b[2]);
 for(const [f,i,z] of faces){let pts=f.map(j=>pp[j].slice(0,2));if(iso&&ids[i]!==sel)ctx.globalAlpha=.28;polygon(ctx,pts,fg(ids[i],iso),$('grid').checked?'#31444d':null,.9);ctx.globalAlpha=1}
 if($('boundary').checked){const E=new Map();for(const [f,i] of faces)for(let j=0;j<f.length;j++){let a=f[j],b=f[(j+1)%f.length],k=[a,b].sort((a,b)=>a-b).join(':');let e=E.get(k);if(e){if(e.i!==ids[i])e.border=true}else E.set(k,{a,b,i:ids[i]})}
  // Only front-visible face edges, avoiding hidden-line overdraw on the opaque surface.
  const front=new Set(faces.filter(f=>f[2]>0).flatMap(([f])=>f.map((a,i)=>[a,f[(i+1)%f.length]].sort((a,b)=>a-b).join(':'))));
  for(const [k,e] of E)if(e.border&&front.has(k))line(ctx,[pp[e.a].slice(0,2),pp[e.b].slice(0,2)],'#243744',2.1);
 }
}
function graph4(v,iso){
 const {ctx,w,h}=v,pp=project3(data.nodes,w,h),ids=Array(data.N);caze.groups.forEach((g,i)=>g.forEach(x=>ids[x]=i)); 
 if($('grid').checked)for(const [a,b] of data.edges){if(iso&&ids[a]!==sel&&ids[b]!==sel)continue;line(ctx,[pp[a].slice(0,2),pp[b].slice(0,2)],ids[a]===ids[b]?color(ids[a],n):'#bac5ca',ids[a]===ids[b]?1.4:.55)}
 if($('boundary').checked&&iso)for(const [a,b] of data.edges)if((ids[a]===sel)!==(ids[b]===sel))line(ctx,[pp[a].slice(0,2),pp[b].slice(0,2)],'#627984',.75)
 const rr=Math.max(2.1,Math.min(12,w/(4*Math.sqrt(data.N))));for(const [i,p] of pp.map((p,i)=>[i,p]).sort((a,b)=>a[1][2]-b[1][2])){if(iso&&ids[i]!==sel)continue;point(ctx,p,fg(ids[i],iso),rr)}
}
const cubeFaces=[[[0,0,-1],[[0,0,0],[1,0,0],[1,1,0],[0,1,0]]],[[0,0,1],[[0,0,1],[0,1,1],[1,1,1],[1,0,1]]],[[0,-1,0],[[0,0,0],[0,0,1],[1,0,1],[1,0,0]]],[[0,1,0],[[0,1,0],[1,1,0],[1,1,1],[0,1,1]]],[[-1,0,0],[[0,0,0],[0,1,0],[0,1,1],[0,0,1]]],[[1,0,0],[[1,0,0],[1,0,1],[1,1,1],[1,1,0]]]];
function voxel(v,iso){
 const {ctx,w,h}=v,cut=+$('zslice').value,all=caze.voxels.filter(x=>x[3]<=cut),cells=all.filter(x=>!iso||x[0]===sel),M=new Set(cells.map(x=>x.slice(1).join(','))),polys=[];
 for(let [i,x,y,z] of cells)for(let [a,vs] of cubeFaces){if(M.has([x+a[0],y+a[1],z+a[2]].join(',')))continue;polys.push([i,vs.map(p=>[x+p[0],y+p[1],z+p[2]])])}
 // Fit both views to the full displayed voxel box, not separately deforming them.
 let bounds=[...all.map(x=>x.slice(1)),...all.map(x=>x.slice(1).map(a=>a+1))];if(!bounds.length)return;
 let pp=project3(polys.flatMap(x=>x[1]).concat(bounds),w,h),faces=polys.map(([i,p],j)=>[i,pp.slice(4*j,4*j+4)]);faces.sort((a,b)=>a[1].reduce((s,p)=>s+p[2],0)-b[1].reduce((s,p)=>s+p[2],0));
 for(let [i,pts] of faces)polygon(ctx,pts.map(p=>p.slice(0,2)),color(i,n),$('grid').checked?'rgba(38,55,70,.65)':null,.65);
}
function paths(v,iso){
 const {ctx,w,h}=v,P=caze.paths.flatMap(x=>x[1]),M=caze.markers||[],pp=project3(P.concat(M.map(x=>x[1])),w,h);let k=0;
 for(const [i,path] of caze.paths){let pts=pp.slice(k,k+path.length);k+=path.length;if(!iso||i===sel)line(ctx,pts.map(p=>p.slice(0,2)),color(i,n),2.3)}
 for(let j=0;j<M.length;j++){let [i]=M[j];if(!iso||i===sel)point(ctx,pp[k+j],color(i,n),3)}
}
function draw(){
 if(!data||!caze)return;
 for(const [id,iso] of [['all',$('isolate').checked],['one',true]]){let v=context($(id));if(data.kind==='plane'||data.kind==='disk')drawPlane(v,iso);else if(data.kind==='surface')surface(v,iso);else if(data.kind==='graph4')graph4(v,iso);else if(data.kind==='voxels')voxel(v,iso);else paths(v,iso)}
 $('regionNumber').textContent=(sel+1)+' / '+n;
 let lines=[item.note];
 if(caze.parameters)lines.push('Construction parameters / 构造参数: '+JSON.stringify(caze.parameters));
 if(caze.window_check)lines.push('Numerical window check / 数值视窗校验: '+caze.window_check.flags+' flag triangles; gap '+(caze.window_check.gap===0?'<1e-7':caze.window_check.gap.toExponential(2))+', overlap '+(caze.window_check.overlap===0?'<1e-7':caze.window_check.overlap.toExponential(2))+'.');
 if(caze.maps)lines.push('Actual placement / 对应刚体运动: '+caze.maps[sel]+' (prototype coordinates)');
 if(caze.groups){lines.push('Cells per part / 每份胞数: '+caze.groups[sel].length);const b=caze.prototype,im=caze.correspondence[sel];lines.push('Exact prototype correspondence / 原型胞 → 目标胞: '+b.slice(0,24).map((x,i)=>x+'→'+im[i]).join(', ')+(b.length>24?' …':''));}
 if(data.kind==='graph4')lines.push('4D facet adjacency; orthographic projection of actual 4D unit facet-center coordinates. Projection overlap is not geometric overlap.');
 if(data.kind==='paths')lines.push(caze.sample);
 if(data.kind==='voxels')lines.push('Periodic voxel seed and equivariant graph-distance fill. Change the slice to expose interior regions.');
 $('meta').textContent=lines.join('\n');
}
$('parts').onchange=change;$('region').onchange=()=>{sel=+$('region').value;legend();draw()};$('filter').onchange=list;for(let id of ['grid','boundary','isolate','w','zslice'])$(id).oninput=draw;$('reset').onclick=()=>{ax=.35;ay=-.6;$('w').value=35;draw()};
for(const id of ['all','one']){let c=$(id);c.onpointerdown=e=>{if(!data||['plane','disk'].includes(data.kind))return;c.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY]};c.onpointermove=e=>{if(!drag)return;ay+=(e.clientX-drag[0])*.008;ax+=(e.clientY-drag[1])*.008;drag=[e.clientX,e.clientY];draw()};c.onpointerup=c.onpointercancel=()=>{drag=null}}
window.addEventListener('resize',draw);list();const first=catalog.find(a=>a.slug===decodeURIComponent(location.hash.slice(1)))||catalog.find(a=>a.schlafli==='{4,5}'&&a.curvature==='hyperbolic')||catalog[0];if(first)load(first);

window.addEventListener('hashchange',()=>{const a=catalog.find(x=>x.slug===decodeURIComponent(location.hash.slice(1)));if(a&&a!==item)load(a)});
