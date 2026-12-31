/* Offline, data-driven viewer. No network libraries. Color ids are mathematical region ids. */
const $=id=>document.getElementById(id), palette=['#df3e43','#2aaac5','#f7c62f','#6158ba','#a2397d','#13805c','#f18019'];
const color=(i,n)=>n<=7?palette[i%palette.length]:`hsl(${(i*137.50776)%360} 67% 55%)`;
let item,data,caze,n=0,sel=0,ax=.35,ay=-.6,version=0,drag=null,planePan=[0,0],planeZoom=1.50,diskPose=[{a:[1,0],b:[0,0]},{a:[1,0],b:[0,0]}];
const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),mul=(a,b)=>[a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]],conj=a=>[a[0],-a[1]],div=(a,b)=>{let q=mul(a,conj(b)),d=b[0]*b[0]+b[1]*b[1];return q.map(x=>x/d)};
function mobius(p,index){const {a,b}=diskPose[index];return div(add(mul(a,p),b),add(mul(conj(b),p),conj(a)))}
function diskMove(a,b,index){ const u=z=>Math.hypot(...z)>.96?z.map(x=>x*.96/Math.hypot(...z)):z; a=u(a);b=u(b); const {a:oldA,b:oldB}=diskPose[index],A=sub([1,0],mul(b,conj(a))),B=sub(b,a),na=add(mul(A,oldA),mul(B,conj(oldB))),nb=add(mul(A,oldB),mul(B,conj(oldA))),l=Math.hypot(...na); if(Math.hypot(...nb)/l<.55)diskPose[index]={a:na.map(x=>x/l),b:nb.map(x=>x/l)}}
function resetView(){ax=.35;ay=-.6;planePan=[0,0];planeZoom=1.50;diskPose=[{a:[1,0],b:[0,0]},{a:[1,0],b:[0,0]}];$("w").value=35}
function canonicalData(){return caze?.runtime?.canonical||caze?.canonical}
function standard(){return data?.kind==='disk'&&!!canonicalData()&&$('canonical').checked}
let runtimeStatus=[null,null];
function updateCompare(){$('context3Ctl').hidden=!(data.kind==='paths'&&Poincare3.isCompact(data.schlafli));let enabled=data.kind==='disk'&&!!canonicalData();$('canonicalCtl').hidden=!enabled;$('diskNote').hidden=data.kind!=='disk';$('compareTitle').textContent=standard()?'Standardized prototype / 标准化原型窗':'Selected region / 单份原位置';if(data.kind!=='disk')$('compareTitle').textContent='Selected region / 单份区域';
 if(data.kind==='paths'){
   $('allTitle').textContent=caze.patch_runtime?'Complete local cell patch / 完整局部胞图':$('spine').checked?'Fermi spine diagram / Fermi 螺旋示意':'Certified seed-cell sample / 种子胞有限样本';
   $('compareTitle').textContent=caze.patch_runtime&&$('prototype3').checked?'Same T-orbit prototype / 同源原型对照':$('spine').checked?'Selected spine / 所选螺旋':'Selected finite sample / 所选有限样本'
 }else $('allTitle').textContent='Complete coloring / 整体着色';$('diskNote').textContent=enabled?'Equal hyperbolic regions may occupy unequal Euclidean pixel areas in a finite Poincaré window. The standardized view uses the same prototype window for every color; drag either disk independently. / 双曲全等区域在有限庞加莱圆盘视窗中可能呈现不同的像素面积；右侧标准化对照对各颜色使用同一原型视窗，两侧可独立拖拽。':'A finite Poincaré projection is not an area-preserving map; apparent areas do not measure hyperbolic congruence. / 庞加莱有限投影不是等面积映射，像素面积的差异不代表双曲不全等。'}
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
 item=a;resetView();list();$('title').textContent=a.name.includes(a.schlafli)?a.name:a.name+' '+a.schlafli;$('subtitle').textContent=a.note;
 const tag=++version,s=document.createElement('script');s.src=a.slug+'/geometry.js';s.onload=()=>{if(tag!==version)return;data=window.__PARTITION__;for(let c of data.cases||[]){if(c.seed_vertices)for(let a of c.seed_cells||[]){if(a.f&&!a.polys)a.polys=a.f.map(f=>f.map(i=>c.seed_vertices[i]))}}s.remove();init()};s.onerror=()=>{$('status').textContent='Data unavailable';s.remove()};document.head.append(s);
 history.replaceState(null,'','#'+a.slug);
}
function init(){
 $('parts').replaceChildren();for(const c of data.cases){const o=document.createElement('option');o.value=c.parts;o.textContent=c.parts;$('parts').append(o)}
 let def=data.cases.find(c=>c.parts===(item.schlafli==='{4,5}'?7:item.name==='600-cell'?75:3))||data.cases.find(c=>c.parts>1)||data.cases[0];
 $('parts').value=def.parts;sel=0;change()
}
function change(){
 caze=data.cases.find(c=>c.parts===+$('parts').value);$('subtitle').textContent=caze.patch_runtime?caze.sample:item.note;n=caze.parts;sel=Math.min(sel,n-1);$('region').replaceChildren();
 for(let i=0;i<n;i++){let o=document.createElement('option');o.value=i;o.textContent='Region '+(i+1);$('region').append(o)}$('region').value=sel;
 $('status').textContent=(caze.orientation||data.orientation||'preserving')==='preserving'?'Orientation-preserving / 保向':'Reflections allowed / 允许反射';
 $('wctl').hidden=data.kind!=='graph4';$('zctl').hidden=data.kind!=='voxels';
 $('patchCtl').hidden=!caze.patch_runtime;$('prototype3Ctl').hidden=!caze.patch_runtime;
 $('spineCtl').hidden=!(data.kind==='paths'&&!caze.patch_runtime&&caze.parameters?.fermi_radius);
 $('spine').checked=false;$('prototype3').checked=true;if(caze.patch_runtime){$('patchDepth').max=caze.patch_runtime.depth;$('patchDepth').value=Math.min(2,caze.patch_runtime.depth)}
 if(data.kind==='voxels'){$('zslice').min=Math.min(...caze.voxels.map(v=>v[3]));$('zslice').max=Math.max(...caze.voxels.map(v=>v[3]));$('zslice').value=$('zslice').max}
 $('gesture').textContent=data.kind==='disk'?'Drag inside disk / 拖动圆盘内部':data.kind==='plane'?'Drag · scroll / 拖动 · 滚轮缩放':'Drag to rotate / 拖动旋转';$('opacityCtl').hidden=['plane','disk'].includes(data.kind)||(data.kind==='paths'&&!caze.seed_cells?.length);
 diskPose=[{a:[1,0],b:[0,0]},{a:[1,0],b:[0,0]}];$('canonical').checked=true;updateCompare();legend();draw()
}
function legend(){let p=$('legend');p.replaceChildren();for(let i=0;i<n;i++){const b=document.createElement('button');b.className='chip'+(sel===i?' selected':'');const d=document.createElement('span');d.className='swatch';d.style.background=color(i,n);b.append(d,document.createTextNode(String(i+1)));b.title='Isolate region '+(i+1);b.onclick=()=>{sel=i;$('region').value=i;legend();draw()};p.append(b)}}
function context(canvas){const w=Math.max(220,canvas.clientWidth),h=w,dpr=Math.min(2,devicePixelRatio||1);if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr)}const ctx=canvas.getContext('2d');ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);return {ctx,w,h}}
function polygon(ctx,pts,fill,stroke,lw=.7){if(!pts.length)return;ctx.beginPath();ctx.moveTo(...pts[0]);for(let p of pts.slice(1))ctx.lineTo(...p);ctx.closePath();if(fill){ctx.fillStyle=fill;ctx.fill()}if(stroke){ctx.lineWidth=lw;ctx.strokeStyle=stroke;ctx.stroke()}}
function line(ctx,pts,stroke,width=.8){if(pts.length<2)return;ctx.beginPath();ctx.moveTo(...pts[0]);for(let p of pts.slice(1))ctx.lineTo(...p);ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke()}
const point=(ctx,p,c,r)=>{ctx.beginPath();ctx.arc(p[0],p[1],r,0,Math.PI*2);ctx.fillStyle=c;ctx.fill()};
function fg(i,iso){return i<0?'#d8dcde':iso&&i!==sel?'#f3f5f5':color(i,n)}
function geo(a,b){const K=p=>{let d=1+p[0]*p[0]+p[1]*p[1];return [2*p[0]/d,2*p[1]/d]},u=K(a),v=K(b),out=[];for(let i=0;i<=8;i++){let x=u[0]+(v[0]-u[0])*i/8,y=u[1]+(v[1]-u[1])*i/8,t=1+Math.sqrt(Math.max(0,1-x*x-y*y));out.push([x/t,y/t])}return out}
function gpoly(p){return p.flatMap((a,i)=>geo(a,p[(i+1)%p.length]).slice(0,-1))}
function drawPlane(v,iso,index){
 const {ctx,w,h}=v,isk=data.kind==='disk',canon=index===1&&standard();let source=canon?canonicalData():caze;
 const rt=isk&&(source.runtime||((source.initial&&source.regions)?source:null));
 if(rt&&window.HoneycombHyperbolic){source=window.HoneycombHyperbolic.generate(rt,diskPose[index],Math.max(.975,source.radius||caze.radius||.94));runtimeStatus[index]={flags:source.cells.length,unclassified:source.unclassified,limit:source.limit}}
 const r=isk?1:Math.max(...source.window.map(Math.abs)),scale=.46*w/r*(isk?1:planeZoom),proj=p=>{let q=isk&&!source.viewCoordinates?mobius(p,index):p;return [w/2+scale*q[0]+(isk?0:w*planePan[0]),h/2-scale*q[1]+(isk?0:h*planePan[1])]};
 ctx.save();ctx.beginPath();if(isk)ctx.arc(w/2,h/2,scale*r,0,Math.PI*2);else ctx.rect(0,0,w,h);ctx.clip();ctx.fillStyle="#edf1f3";ctx.fillRect(0,0,w,h)
 const grid=$('grid').checked,boundary=$('boundary').checked,em=new Map();
 for(const [i,poly] of source.cells||[]){
   polygon(ctx,(isk?gpoly(poly):poly).map(proj),canon?(i<0?'#d8dcde':i===(source.region??0)?color(sel,n):'#f3f5f5'):fg(i,iso),null);
   if(!isk) for(let j=0;j<poly.length;j++){let a=poly[j],b=poly[(j+1)%poly.length],k=[a.map(x=>x.toFixed(6)).join(','),b.map(x=>x.toFixed(6)).join(',')].sort().join('|');let e=em.get(k);if(e)e.ids.add(i);else em.set(k,{line:[a,b],ids:new Set([i])})}
 }
 const edges=isk?(source.edges||[]):[...em.values()].map(e=>e.line);
 const borders=isk?(source.boundaries||[]):[...em.values()].filter(e=>e.ids.size>1).map(e=>e.line);
 if(grid)for(let e of edges)line(ctx,(isk?geo(e[0],e[1]):e).map(proj),'rgba(32,44,52,.64)',Math.max(.58,w/800));
 if(boundary)for(let e of borders){line(ctx,(isk?geo(e[0],e[1]):e).map(proj),'#263746',Math.max(2.4,w/205));line(ctx,(isk?geo(e[0],e[1]):e).map(proj),'white',Math.max(1.35,w/350))}
 ctx.restore();ctx.strokeStyle='#263746';ctx.lineWidth=1;ctx.beginPath();if(isk)ctx.arc(w/2,h/2,scale*r,0,Math.PI*2);else ctx.rect(.5,.5,w-1,h-1);ctx.stroke();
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
 for(const [f,i,z] of faces){let pts=f.map(j=>pp[j].slice(0,2));ctx.globalAlpha=$('opacity').checked?.54:1;if(iso&&ids[i]!==sel)ctx.globalAlpha*=.28;polygon(ctx,pts,fg(ids[i],iso),$('grid').checked?'#31444d':null,.9);ctx.globalAlpha=1}
 if($('boundary').checked){const E=new Map();for(const [f,i] of faces)for(let j=0;j<f.length;j++){let a=f[j],b=f[(j+1)%f.length],k=[a,b].sort((a,b)=>a-b).join(':');let e=E.get(k);if(e){if(e.i!==ids[i])e.border=true}else E.set(k,{a,b,i:ids[i]})}
  // Only front-visible face edges, avoiding hidden-line overdraw on the opaque surface.
  const front=new Set(faces.filter(f=>f[2]>0).flatMap(([f])=>f.map((a,i)=>[a,f[(i+1)%f.length]].sort((a,b)=>a-b).join(':'))));
  for(const [k,e] of E)if(e.border&&front.has(k))line(ctx,[pp[e.a].slice(0,2),pp[e.b].slice(0,2)],'#243744',2.1);
 }
}
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),times=(a,t)=>a.map(x=>x*t),unit=a=>times(a,1/Math.hypot(...a));
function solve4(rows){
 let A=rows.map(r=>[...r,1]);for(let i=0;i<4;i++){let k=i;for(let j=i+1;j<4;j++)if(Math.abs(A[j][i])>Math.abs(A[k][i]))k=j;if(Math.abs(A[k][i])<1e-8)return null;[A[i],A[k]]=[A[k],A[i]];let d=A[i][i];A[i]=A[i].map(x=>x/d);for(let j=0;j<4;j++)if(j!==i){let f=A[j][i];A[j]=A[j].map((x,l)=>x-f*A[i][l])}}return A.map(r=>r[4]);
}
function buildFacets(d){
 if(d._facets)return d._facets;
 const N=d.nodes,adj=N.map(()=>[]),vertices=[],incident=N.map(()=>[]),bySupport=new Set();for(const [a,b] of d.edges){adj[a].push(b);adj[b].push(a)}
 for(let i=0;i<N.length;i++){let a=adj[i];for(let j=0;j<a.length;j++)for(let k=j+1;k<a.length;k++)for(let l=k+1;l<a.length;l++){
  let p=solve4([N[i],N[a[j]],N[a[k]],N[a[l]]]);if(!p)continue;
  const sup=[];let valid=true;
  for(let t=0;t<N.length;t++){let q=dot(p,N[t]);if(q>1+2e-6){valid=false;break}if(Math.abs(q-1)<2e-6)sup.push(t)}
  if(!valid)continue;const key=sup.join(',');if(bySupport.has(key))continue;bySupport.add(key);
  let u=vertices.length;vertices.push(p);for(let t of sup)incident[t].push(u);
 }}
 const faces=N.map(()=>[]);for(let i=0;i<N.length;i++)for(let j of adj[i]){
   let other=new Set(incident[j]),a=incident[i].filter(k=>other.has(k));if(a.length<3)continue;
   let c=times(a.map(k=>vertices[k]).reduce(add),1/a.length),u=unit(sub(vertices[a[0]],c)),q=a.map(j=>sub(vertices[j],c)).map(q=>sub(q,times(u,dot(q,u)))).sort((a,b)=>Math.hypot(...b)-Math.hypot(...a))[0],z=unit(q);
   let ord=a.map(k=>{let v=sub(vertices[k],c);return [k,Math.atan2(dot(v,z),dot(v,u))]}).sort((a,b)=>a[1]-b[1]).map(x=>x[0]);faces[i].push(ord)
 }
 return d._facets={vertices,incident,faces};
}
function graph4(v,iso){
 const {ctx,w,h}=v,model=buildFacets(data),ids=Array(data.N);
 caze.groups.forEach((g,i)=>g.forEach(x=>ids[x]=i));
 if(!model.vertices.length)return;
 let pp=project3(model.vertices,w,h),polys=[];
 for(let i=0;i<data.N;i++){if(iso&&ids[i]!==sel)continue;
   let c=times(model.incident[i].map(j=>pp[j]).reduce(add),1/model.incident[i].length),gap=.92;
   for(let f of model.faces[i]){let pts=f.map(j=>add(c,times(sub(pp[j],c),gap)));polys.push({i,pts,z:pts.reduce((s,p)=>s+p[2],0)/pts.length})}
 }
 polys.sort((a,b)=>a.z-b.z);
 for(let o of polys){ctx.globalAlpha=$('opacity').checked?.40:.76;polygon(ctx,o.pts.map(p=>p.slice(0,2)),color(ids[o.i],n),$('grid').checked?'#233746':null,.65)}
 ctx.globalAlpha=1;
}
const cubeFaces=[[[0,0,-1],[[0,0,0],[1,0,0],[1,1,0],[0,1,0]]],[[0,0,1],[[0,0,1],[0,1,1],[1,1,1],[1,0,1]]],[[0,-1,0],[[0,0,0],[0,0,1],[1,0,1],[1,0,0]]],[[0,1,0],[[0,1,0],[1,1,0],[1,1,1],[0,1,1]]],[[-1,0,0],[[0,0,0],[0,1,0],[0,1,1],[0,0,1]]],[[1,0,0],[[1,0,0],[1,0,1],[1,1,1],[1,1,0]]]];
function voxel(v,iso){
 const {ctx,w,h}=v,cut=+$('zslice').value,all=caze.voxels.filter(x=>x[3]<=cut),cells=all.filter(x=>!iso||x[0]===sel),M=new Set(cells.map(x=>x.slice(1).join(','))),polys=[];
 for(let [i,x,y,z] of cells)for(let [a,vs] of cubeFaces){if(!$('opacity').checked&&M.has([x+a[0],y+a[1],z+a[2]].join(',')))continue;polys.push([i,vs.map(p=>[x+p[0],y+p[1],z+p[2]])])}
 // Fit both views to the full displayed voxel box, not separately deforming them.
 let bounds=[...all.map(x=>x.slice(1)),...all.map(x=>x.slice(1).map(a=>a+1))];if(!bounds.length)return;
 let pp=project3(polys.flatMap(x=>x[1]).concat(bounds),w,h),faces=polys.map(([i,p],j)=>[i,pp.slice(4*j,4*j+4)]);faces.sort((a,b)=>a[1].reduce((s,p)=>s+p[2],0)-b[1].reduce((s,p)=>s+p[2],0));
 for(let [i,pts] of faces){ctx.globalAlpha=$('opacity').checked?.48:1;polygon(ctx,pts.map(p=>p.slice(0,2)),color(i,n),$('grid').checked?'rgba(38,55,70,.65)':null,.65)}ctx.globalAlpha=1;
}
function patchCells(c){
 if(c._patchCells)return c._patchCells;
 const rt=c.patch_runtime,M=rt.reflections,vec=(A,v)=>A.map(r=>dot(r,v));
 return c._patchCells=rt.cells.map(([region,word,d,local])=>{
   const vs=rt.vertices.map(v=>{let q=v;for(let i=word.length-1;i>=0;i--)q=vec(M[+word[i]],q);return q.slice(1).map(x=>x/q[0])});
   return {region,d,local,polys:rt.faces.map(f=>f.map(i=>vs[i]))}
 });
}
function seedCells(v,iso,sourceCells=caze.seed_cells,prototype=false){
 const {ctx,w,h}=v,all=(sourceCells||[]).filter(cell=>!iso||cell.region===(prototype?0:sel)),flat=all.flatMap(cell=>cell.polys.flat()),k=.46*Math.min(w,h);if(!flat.length)return;
 // Recenter isolated region by a genuine hyperbolic boost instead of
 // magnifying a tiny near-ideal boundary spot in Euclidean projection.
 let transform=p=>p;
 if(iso){let centers=all.map(c=>{let v=c.polys.flat();return times(v.reduce(add),1/v.length)}),u=centers.sort((a,b)=>Math.hypot(...a)-Math.hypot(...b))[0],l2=dot(u,u);
  if(l2>1e-10&&l2<1-1e-12){let g=1/Math.sqrt(1-l2);transform=p=>times(add(p,times(u,((g-1)*dot(p,u)/l2)-g)),1/(g*(1-dot(p,u))))}}
 if(Poincare3.isCompact(data.schlafli)){
   ctx.save();ctx.beginPath();ctx.arc(w/2,h/2,k,0,Math.PI*2);ctx.fillStyle='#eef3f5';ctx.fill();ctx.clip();
   const records=all.flatMap(cell=>cell.polys.map(f=>({raw:iso?f.map(transform):f,color:color(prototype?sel:cell.region,n),alpha:$('opacity').checked?.58:1,edge:'#31444d',edgeAlpha:.75})));
   if(!iso&&$('context3').checked)for(const raw of Poincare3.contextFaces(sourceCells))records.push({raw,color:'#b6c4cd',alpha:0,edge:'#778f9c',edgeAlpha:.14});
   Poincare3.draw(ctx,records,rotation,p=>[w/2+k*p[0],h/2-k*p[1]],w,h,true,$('grid').checked);
   ctx.restore();ctx.beginPath();ctx.arc(w/2,h/2,k,0,Math.PI*2);ctx.strokeStyle='#7d8b94';ctx.lineWidth=1;ctx.stroke();return;
 }
 const pp=flat.map(transform).map(rotation).map(p=>[w/2+k*p[0],h/2-k*p[1],p[2]]);let j=0,polys=[];
 ctx.beginPath();ctx.arc(w/2,h/2,k,0,Math.PI*2);ctx.strokeStyle='#7d8b94';ctx.lineWidth=1;ctx.stroke();
 for(let cell of all)for(let f of cell.polys){let p=pp.slice(j,j+f.length);j+=f.length;if(!iso||cell.region===(prototype?0:sel))polys.push({i:prototype?sel:cell.region,p,z:p.reduce((s,v)=>s+v[2],0)/p.length})}
 polys.sort((a,b)=>a.z-b.z);
 for(let o of polys){ctx.globalAlpha=$('opacity').checked?(caze.patch_runtime?.38:.56):.88;polygon(ctx,o.p.map(p=>p.slice(0,2)),color(o.i,n),$('grid').checked?'#31444d':null,.65)}
 ctx.globalAlpha=1;
}
function fermiGuide(v,iso){
 const {ctx,w,h}=v,P=[],L=caze.parameters.translation_length;
 for(let i=0;i<n;i++){let p=[];for(let j=0;j<=240;j++){let t=(j/240*2-1)*n*L,ang=2*Math.PI*t/(n*L)-2*Math.PI*i/n;p.push([Math.cos(ang),Math.sin(ang),t/(n*L)*2.1])}P.push(p)}
 const pp=project3(P.flat(),w,h);for(let i=0;i<n;i++)if(!iso||i===sel)line(ctx,pp.slice(i*241,(i+1)*241).map(p=>p.slice(0,2)),color(i,n),2.6);
 // Axial guide is not a cell or boundary: draw only a light axis and text.
 const axis=project3(P.flat().concat([[0,0,-2.1],[0,0,2.1]]),w,h).slice(-2);line(ctx,axis.map(p=>p.slice(0,2)),'#9babb0',.7);
 ctx.fillStyle='#62717a';ctx.font='12px system-ui';ctx.fillText('Fermi guide: T advances one phase, not a cell model',10,h-10);
}
function paths(v,iso){
 const {ctx,w,h}=v,P=caze.paths.flatMap(x=>x[1]),M=caze.markers||[],pp=project3(P.concat(M.map(x=>x[1])),w,h);let k=0;
 for(const [i,path] of caze.paths){let pts=pp.slice(k,k+path.length);k+=path.length;if(!iso||i===sel)line(ctx,pts.map(p=>p.slice(0,2)),color(i,n),2.3)}
 for(let j=0;j<M.length;j++){let [i]=M[j];if(!iso||i===sel)point(ctx,pp[k+j],color(i,n),3)}
}
function draw(){
 if(!data||!caze)return;
 runtimeStatus=[null,null];
 for(const [id,iso] of [['all',$('isolate').checked],['one',true]]){let v=context($(id));if(data.kind==='plane'||data.kind==='disk')drawPlane(v,iso,id==='one'?1:0);else if(data.kind==='surface')surface(v,iso);else if(data.kind==='graph4')graph4(v,iso);else if(data.kind==='voxels')voxel(v,iso);else if(caze.patch_runtime){let cells=patchCells(caze).filter(x=>x.local<=+$('patchDepth').value),proto=id==='one'&&$('prototype3').checked;
 if(proto){cells=patchCells(caze).filter(x=>x.region===0);seedCells(v,true,cells,true)}else seedCells(v,iso,cells,false)
 }else if(!($('spineCtl').hidden)&&$('spine').checked)fermiGuide(v,iso);else if(caze.seed_cells?.length)seedCells(v,iso);else paths(v,iso)}
 const notice=$('coverageNotice');notice.hidden=data.kind!=='paths';if(!notice.hidden){
   if(caze.patch_runtime)notice.textContent='展示范围 / Extent of rendering：当前图形是经等变图距离规则填充的完整有限邻接球，并非无限双曲空间的全部；不同颜色的局部可见胞数不必相等。 / The displayed finite adjacency ball is fully colored, not the entire infinite partition.';
   else if(caze.parameters?.fermi_radius)notice.textContent='展示限制 / Visualization limitation：图中仅展示各份区域的 Fermi 螺旋种子及其相交的有限个基本胞（丝带状部分），不是完整的全等分割。证明中的等变图距离扩展会把剩余所有胞分配给这些连通种子，从而铺满双曲空间；此扩展尚未在本图中生成；灰色线框为反射生成的未归组背景胞，空白为未绘制区域。 / Only finite samples of the helical seed cells are shown. The equivariant graph-distance extension fills the remaining cells in the proof, but is not rendered here.';
   else notice.textContent='展示限制 / Visualization limitation：仅展示经核验的连通种子胞、邻胞或无限面胞的有限真实面窗口；等变图距离扩展后才得到整个空间的全等分割，剩余胞未在本图中生成。 / This is a finite seed-cell sample, not the entire partition. The remaining cells are assigned by the equivariant graph-distance extension in the proof.';
 }
 updateCompare();$('regionNumber').textContent=(sel+1)+' / '+n;
 let lines=[caze.patch_runtime?caze.sample:item.note];
 if(caze.parameters)lines.push('Construction parameters / 构造参数: '+JSON.stringify(caze.parameters));
 if(caze.window_check)lines.push('Numerical window check / 数值视窗校验: '+caze.window_check.flags+' flag triangles; gap '+(caze.window_check.gap===0?'<1e-7':caze.window_check.gap.toExponential(2))+', overlap '+(caze.window_check.overlap===0?'<1e-7':caze.window_check.overlap.toExponential(2))+'.');
 if(runtimeStatus.some(Boolean))lines.push('Dynamic reflected flag window / 动态反射旗室：'+runtimeStatus.map(x=>x?(x.flags+' flags'+(x.unclassified?' · '+x.unclassified+' unclassified (gray)':'')+(x.limit?' · sampling limit':'') ):'legacy').join(' / '));
 if(caze.maps)lines.push('Actual placement / 对应刚体运动: '+caze.maps[sel]+' (prototype coordinates)');
 if(caze.groups){lines.push('Cells per part / 每份胞数: '+caze.groups[sel].length);const b=caze.prototype,im=caze.correspondence[sel];lines.push('Exact prototype correspondence / 原型胞 → 目标胞: '+b.slice(0,24).map((x,i)=>x+'→'+im[i]).join(', ')+(b.length>24?' …':''));}
 if(data.kind==='graph4')lines.push('Actual 3D cells reconstructed from supporting hyperplanes of the dual 4-polytope; orthographic projection with small gaps for legibility. Projection overlap is not geometric overlap.');
 if(data.kind==='paths'){
 if(caze.patch_runtime){let rt=caze.patch_runtime,local=rt.cells.filter(x=>x[3]<=+$('patchDepth').value),counts=Array(n).fill(0);local.forEach(x=>counts[x[0]]++);
    lines.push('Complete local adjacency ball: depth '+$('patchDepth').value+'; cells '+local.length+'; regional counts '+counts.join(' / ')+'.','Exact quotient BFS visited '+rt.visited_quotient_orbits+' T-orbits; maximum seed distance '+rt.max_seed_distance+'. For all cells, color(T x)=color(x)+1 mod '+n+'.','Right prototype is the same finite color-0 subset recolored for the selected T^i copy (not necessarily the region portion lying inside the left window).');
 }else lines.push(caze.sample+(caze.seed_cells?' Displayed seed cells (complete or face-window): '+caze.seed_cells.length+'. This is not a filled local tessellation. The isolated sample is recentered by a hyperbolic isometry; compact cases are drawn in the Poincaré ball.':''),$('spine').checked?'Fermi guide uses an unwrapped cylindrical diagram; it is not an actual cell projection. Axial translation T sends each colored spine to the next.':'');
}
 if(data.kind==='voxels')lines.push('Periodic voxel seed and equivariant graph-distance fill. Change the slice to expose interior regions.');
 $('meta').textContent=lines.join('\n');
}
$('parts').onchange=change;$('region').onchange=()=>{sel=+$('region').value;legend();draw()};$('filter').onchange=list;for(let id of ['grid','boundary','isolate','w','zslice','opacity','patchDepth','prototype3','spine','context3'])$(id).oninput=draw;$('reset').onclick=()=>{resetView();draw()};$('canonical').onchange=()=>{diskPose[1]={a:[1,0],b:[0,0]};draw()};
let framePending=false;function motionDraw(){if(!framePending){framePending=true;requestAnimationFrame(()=>{framePending=false;draw()})}}
for(const id of ['all','one']){let c=$(id),pos=e=>{let r=c.getBoundingClientRect();return [(e.clientX-r.left-r.width/2)/(.46*r.width),(r.top+r.height/2-e.clientY)/(.46*r.width)]};c.onpointerdown=e=>{if(!data)return;c.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,pos(e)]};c.onpointermove=e=>{if(!drag)return;let r=c.getBoundingClientRect(),dx=e.clientX-drag[0],dy=e.clientY-drag[1],p=pos(e);if(data.kind==='disk')diskMove(drag[2],p,id==='one'?1:0);else if(data.kind==='plane'){let b=Math.max(0,.46*planeZoom-.5);planePan=[Math.max(-b,Math.min(b,planePan[0]+dx/r.width)),Math.max(-b,Math.min(b,planePan[1]+dy/r.height))]}else{ay+=dx*.008;ax+=dy*.008}drag=[e.clientX,e.clientY,p];motionDraw()};c.onpointerup=c.onpointercancel=()=>{drag=null};c.addEventListener('wheel',e=>{if(!data||data.kind!=='plane')return;e.preventDefault();planeZoom=Math.min(5,Math.max(1.09,planeZoom*Math.exp(-e.deltaY*.001)));let b=Math.max(0,.46*planeZoom-.5);planePan=planePan.map(x=>Math.max(-b,Math.min(b,x)));draw()},{passive:false})}
window.addEventListener('resize',draw);list();const first=catalog.find(a=>a.slug===decodeURIComponent(location.hash.slice(1)))||catalog.find(a=>a.schlafli==='{4,5}'&&a.curvature==='hyperbolic')||catalog[0];if(first)load(first);

window.addEventListener('hashchange',()=>{const a=catalog.find(x=>x.slug===decodeURIComponent(location.hash.slice(1)));if(a&&a!==item)load(a)});
