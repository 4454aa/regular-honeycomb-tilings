'use strict';
const colors=['#BFE1DB','#ABD1BB','#B4C0E0','#A4C9D0','#E5D6B9','#D6BFD9','#C4D5E8','#D0DDB9','#E6B8AC','#E4C0A2','#B8C5D8','#D9C6E5','#B3D9D3','#B6C8A2','#D9D2AA','#D7AFC3'];
const colors3=['#64b3b0','#e8a65d','#7a9cd6','#cc7fa8','#a2c672','#b79ad8','#df906e','#8fc4de','#b6c798','#ecb88b','#80b8cf','#c58bd0','#79ba94','#c8ae77','#9bbce7','#de9baf'];
const $=id=>document.getElementById(id), cnv=[$('whole'),$('single')];
let runtimeView=null,runtimeKey='',selectedRuntime=null;
let current=0,tile=0,angX=.44,angY=.64,zoom=[1,1],pan=[[0,0],[0,0]],hits=[],mobius=[1,0,0,0],request=0,scheduled=false,loaded=-1;
const abs=z=>Math.hypot(...z),cm=(a,b)=>[a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]],conj=a=>[a[0],-a[1]],add=(a,b)=>[a[0]+b[0],a[1]+b[1]],neg=a=>[-a[0],-a[1]];
function div(a,b){let q=cm(a,conj(b)),r=b[0]*b[0]+b[1]*b[1];return q.map(x=>x/r)}
function cap(a,r=.999999999){let s=abs(a);return s>r?a.map(x=>x*r/s):a}
function compose(A,B){const u=A.slice(0,2),v=A.slice(2),s=B.slice(0,2),t=B.slice(2);let a=add(cm(u,s),cm(v,conj(t))),b=add(cm(u,t),cm(v,conj(s)));let scale=Math.max(abs(a),1e-20);return [...a,...b].map(x=>x/scale)}
function shift(a){return [1,0,...cap(a,.98)]}
function mob(z){let u=mobius.slice(0,2),v=mobius.slice(2);return cap(div(add(cm(u,z),v),add(cm(conj(v),z),conj(u))))}
function disk(p){let k=1+Math.sqrt(Math.max(0,1-p[0]*p[0]-p[1]*p[1]));return [p[0]/k,p[1]/k]}
function klein(z){let s=2/(1+z[0]*z[0]+z[1]*z[1]);return z.map(x=>x*s)}
function movedKlein(p){return klein(mob(disk(p)))}
function rot(p){let c=Math.cos(angY),s=Math.sin(angY),x=c*p[0]+s*p[2],z=-s*p[0]+c*p[2],a=Math.cos(angX),b=Math.sin(angX);return [x,a*p[1]-b*z,b*p[1]+a*z]}
function curve(poly,m){if(m.dimension===3)return (m.hyperbolic&&Poincare3.isCompact(m.name)?Poincare3.boundary(poly):poly).map(rot);if(!m.hyperbolic)return poly.map(v=>[...v,0]);let pts=[];for(let i=0;i<poly.length;i++){let a=poly[i],b=poly[(i+1)%poly.length];for(let j=0;j<20;j++){let q=disk([a[0]+(b[0]-a[0])*j/20,a[1]+(b[1]-a[1])*j/20]);pts.push([...q,0])}}return pts}
function geoEdge(a,b){let nx=b[1]-a[1],ny=a[0]-b[0],c=nx*a[0]+ny*a[1],d=nx*nx+ny*ny-c*c;if(d<1e-14)return null;return p=>{let l=2*(nx*p[0]+ny*p[1]-c)/d,z=1-l*c;return cap([(p[0]-l*nx)/z,(p[1]-l*ny)/z],1)}}
function key(c){let d=disk(c);return d.map(x=>Math.round(x*1e6)).join(',')}
function mean(P){return P.reduce((s,p)=>add(s,p),[0,0]).map(x=>x/P.length)}
function hyperContext(m){ // genuine uncolored tessellation outside the certified finite patch
  let seed=null,best=Infinity;
  for(let cell of m.cells){let P=cell.polys[0].map(movedKlein),c=cell.center&&!m.partial?movedKlein(cell.center):mean(P),r=abs(c);if(r<best){best=r;seed={P,c}}}
  if(!seed)return [];
  function neighbors(o){let out=[];for(let i=0;i<o.P.length;i++){let f=geoEdge(o.P[i],o.P[(i+1)%o.P.length]);if(!f)continue;let c=f(o.c);if(!Number.isFinite(c[0]+c[1]))continue;out.push({c,P:o.P.map(f)})}return out}
  // If the original finite patch is dragged far from the origin, follow a descending chain.
  for(let i=0;i<100;i++){let n=neighbors(seed).sort((a,b)=>abs(a.c)-abs(b.c))[0];if(!n||abs(n.c)>=abs(seed.c)-1e-9)break;seed=n}
  let queue=[seed],seen=new Set([key(seed.c)]),out=[];
  for(let i=0;i<queue.length&&i<4200;i++){let o=queue[i];out.push(o.P);if(abs(disk(o.c))>.977)continue;for(let n of neighbors(o)){let k=key(n.c);if(!seen.has(k)&&abs(n.c)<=1){seen.add(k);queue.push(n)}}}
  return out;
}
const modulo=(a,n)=>((a%n)+n)%n;
function eucType(m){return m.name==='{4,4}'?'square':m.name==='{6,3}'?'hex':'tri'}
function eucCells(m,i0,j){let n=m.n,tileID=(i0>=-2&&i0<=2&&j>=-3&&j<=3)?(j+3)*5+i0+2:'e:'+i0+','+j,clr=modulo(i0,2)+2*modulo(j,2)+4*modulo(i0+j,2),cells=[];
 for(let t=0;t<n;t++){let i=i0*n+t,P,k=eucType(m);if(k==='square')P=[[i,j],[i+1,j],[i+1,j+1],[i,j+1]];else if(k==='hex'){let c=[1.5*i,Math.sqrt(3)*(j+i/2)];P=Array.from({length:6},(_,q)=>[c[0]+Math.cos(q*Math.PI/3),c[1]+Math.sin(q*Math.PI/3)])}else{let x=Math.floor(i/2)+j/2,y=j*Math.sqrt(3)/2;P=modulo(i,2)===0?[[x,y],[x+1,y],[x+.5,y+Math.sqrt(3)/2]]:[[x+1,y],[x+1.5,y+Math.sqrt(3)/2],[x+.5,y+Math.sqrt(3)/2]]}cells.push({tile:tileID,cell:t,color:clr,polys:[P]})}
 return cells
}
function eucVisible(m,scale,ox,oy,w,h){let n=m.n,k=eucType(m),minX=-ox/scale,maxX=(w-ox)/scale,minY=(oy-h)/scale,maxY=oy/scale,out=[];
 if(k==='square'){for(let j=Math.floor(minY)-1;j<=Math.ceil(maxY)+1;j++)for(let i=Math.floor(minX/n)-1;i<=Math.ceil(maxX/n)+1;i++)out.push(...eucCells(m,i,j))}
 else if(k==='tri'){for(let j=Math.floor(2*minY/Math.sqrt(3))-2;j<=Math.ceil(2*maxY/Math.sqrt(3))+2;j++)for(let i=Math.floor(2*(minX-j/2-2)/n)-1;i<=Math.ceil(2*(maxX-j/2+2)/n)+1;i++)out.push(...eucCells(m,i,j))}
 else{for(let i0=Math.floor((minX-2)/(1.5*n))-1;i0<=Math.ceil((maxX+2)/(1.5*n))+1;i0++){let ilo=i0*n,ihi=ilo+n-1;for(let j=Math.floor((minY-2)/Math.sqrt(3)-ihi/2);j<=Math.ceil((maxY+2)/Math.sqrt(3)-ilo/2);j++)out.push(...eucCells(m,i0,j))}}
 return out
}
function selectedEuc(m){if(typeof tile==='string'&&tile.startsWith('e:'))return eucCells(m,...tile.slice(2).split(',').map(Number));return eucCells(m,tile%5-2,Math.floor(tile/5)-3)}
function shade(hex,k){return '#'+[1,3,5].map(i=>Math.max(0,Math.min(255,Math.round(parseInt(hex.slice(i,i+2),16)*k))).toString(16).padStart(2,'0')).join('')}
function normalLight(p){let a=p[0],n=[0,0,0];for(let i=1;i<p.length-1;i++){let u=p[i].map((x,j)=>x-a[j]),v=p[i+1].map((x,j)=>x-a[j]);n[0]+=u[1]*v[2]-u[2]*v[1];n[1]+=u[2]*v[0]-u[0]*v[2];n[2]+=u[0]*v[1]-u[1]*v[0]}let l=Math.hypot(...n)||1;return .78+.22*Math.abs((n[0]*-.36+n[1]*.55+n[2]*.75)/l)}
function bounds(list){let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;for(let o of list)for(let v of o.p){x0=Math.min(x0,v[0]);x1=Math.max(x1,v[0]);y0=Math.min(y0,v[1]);y1=Math.max(y1,v[1])}return [x0,x1,y0,y1]}
function pathFrom(p,xy,closed=true){let path=new Path2D();p.forEach((v,i)=>{let a=xy(v);i?path.lineTo(...a):path.moveTo(...a)});if(closed)path.closePath();return path}
function segPoints(a,b,hyper){if(!hyper)return [a,b];return Array.from({length:21},(_,j)=>disk([a[0]+(b[0]-a[0])*j/20,a[1]+(b[1]-a[1])*j/20]))}
function recenter3(p,c){let r=c.reduce((a,x)=>a+x*x,0);if(r<1e-12||r>=.9999)return p;let g=1/Math.sqrt(1-r),dot=p.reduce((a,x,j)=>a+x*c[j],0),den=g*(1-dot);return p.map((x,j)=>(x+(g-1)*dot*c[j]/r-g*c[j])/den)}
function drawCellGrid(ctx,cells,m,w,h){let count=cells.length,cols=count<=2?count:Math.ceil(Math.sqrt(count)),rows=Math.ceil(count/cols),cw=w/cols,ch=h/rows;for(let i=0;i<count;i++){let c=cells[i],source=c.canonical_polys||c.polys,ctr=c.canonical_center||c.center||[0,0,0],faces=source.map(f=>{let raw=f.map(v=>m.hyperbolic?recenter3(v,ctr):v),p=(m.hyperbolic&&Poincare3.isCompact(m.name)?Poincare3.boundary(raw):raw).map(rot);return {raw,p,z:p.reduce((a,v)=>a+v[2],0)/p.length}}).sort((a,b)=>a.z-b.z),[x0,x1,y0,y1]=bounds(faces),scale=.78*Math.min(cw/Math.max(.0001,x1-x0),(ch-22)/Math.max(.0001,y1-y0)),ox=(i%cols+.5)*cw,oy=(Math.floor(i/cols)+.5)*ch-6,xy=v=>[ox+(v[0]-(x0+x1)/2)*scale,oy-(v[1]-(y0+y1)/2)*scale];if(m.hyperbolic&&Poincare3.isCompact(m.name)){Poincare3.draw(ctx,faces.map(f=>({raw:f.raw,color:colors3[(i*3)%colors3.length],alpha:$('opacity').checked?.64:1,edge:'#405760',edgeAlpha:.88})),rot,xy,w,h,$('faces').checked,true)}else for(let f of faces){let path=pathFrom(f.p,xy);ctx.globalAlpha=$('opacity').checked?.64:1;ctx.fillStyle=shade(colors3[(i*3)%colors3.length],normalLight(f.p));if($('faces').checked)ctx.fill(path);ctx.globalAlpha=1;ctx.strokeStyle='#405760';ctx.lineWidth=.85;ctx.stroke(path)}ctx.fillStyle='#496372';ctx.font='13px system-ui';ctx.textAlign='center';ctx.fillText('胞 '+(i+1),ox,(Math.floor(i/cols)+1)*ch-7)}ctx.textAlign='start'}
function refreshRuntime(m){
 if(!m.runtime||!window.HyperbolicRuntime)return null;
 let key=current+':'+mobius.map(x=>x.toFixed(7)).join(',');
 if(key!==runtimeKey){runtimeKey=key;try{runtimeView=window.HyperbolicRuntime.visible(m,movedKlein)}catch(e){console.warn('Runtime fallback',e);runtimeView=null}}
 if(runtimeView&&runtimeView.groups?.size){
  if(typeof tile!=='string'||!tile.startsWith('h:'))tile=runtimeView.groups.keys().next().value;
  if(runtimeView.groups.has(tile))selectedRuntime=runtimeView.groups.get(tile);
  let sel=$('tile'),keys=[...runtimeView.groups.keys()];if(!keys.includes(tile))keys.unshift(tile);
  let signature=keys.join('|');if(sel.dataset.runtimeKey!==signature){sel.replaceChildren(...keys.map((k,i)=>{let o=document.createElement('option');o.value=k;o.textContent='#'+(i+1);return o}));sel.dataset.runtimeKey=signature}
  sel.value=tile;
 }
 return runtimeView
}
function render(which){
 let item=CASES[current],m=item.geometry;if(!m)return;let canvas=cnv[which],ratio=devicePixelRatio||1,w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
 canvas.width=w*ratio;canvas.height=h*ratio;let ctx=canvas.getContext('2d');ctx.setTransform(ratio,0,0,ratio,0,0);ctx.clearRect(0,0,w,h);
 let euc=m.dimension===2&&!m.hyperbolic,wholeDisk=which===0&&m.hyperbolic&&m.dimension===2,ball=which===0&&m.hyperbolic&&m.dimension===3&&$('focus').value==='all';
 let rx=wholeDisk?refreshRuntime(m):null;let ox=w/2+pan[which][0],oy=h/2+pan[which][1],scale=1,midX=0,midY=0,cells=rx?.cells||m.cells;
 if(euc&&which===0){scale=Math.max(9,Math.min(w,h)/13)*zoom[0];cells=eucVisible(m,scale,ox,oy,w,h)}
 else if(which===1)cells=typeof tile==='string'&&tile.startsWith('h:')?(runtimeView?.groups?.get(tile)||selectedRuntime||[]):$('basic').checked&&m.reference_cell?[{tile,cell:0,polys:m.reference_cell}]:euc?selectedEuc(m):m.cells.filter(c=>c.tile===tile);
 else if(m.dimension===3&&$('focus').value!=='all'){let selected=m.cells.filter(c=>c.tile===tile);if($('focus').value==='selected')cells=selected;else{let keyFace=f=>f.map(p=>p.map(x=>Math.round(x*1e5)).join(',')).sort().join(';'),boundary=new Set(selected.flatMap(c=>c.polys.map(keyFace))),neighbors=m.cells.filter(c=>c.tile===tile||c.polys.some(f=>boundary.has(keyFace(f))));cells=neighbors.length>selected.length?neighbors:m.cells}}
 if(which===1&&m.dimension===3&&$('explode').checked&&!$('basic').checked){$('singleTitle').textContent='单砖逐胞 / cell gallery';drawCellGrid(ctx,cells,m,w,h);return}
 let list=[];
 let explode=which===1&&m.dimension===3&&$('explode').checked&&!$('basic').checked;let centers=new Map(),center=[0,0,0];if(explode){for(let c of cells){let pts=(c.canonical_polys||c.polys).flat(),ctr=[0,1,2].map(j=>pts.reduce((a,p)=>a+p[j],0)/pts.length);centers.set(c.cell,ctr);center=center.map((a,j)=>a+ctr[j]/cells.length)}}
 for(let cell of cells)for(let original of (which===1?(cell.canonical_polys||cell.polys):cell.polys)){let raw=wholeDisk?original.map(movedKlein):original;if(explode){let c=centers.get(cell.cell);raw=raw.map(p=>p.map((x,j)=>x+(c[j]-center[j])*.72))}let p=curve(raw,m);list.push({p,raw,tile:cell.tile,cell:cell.cell,color:cell.color,z:p.reduce((s,v)=>s+v[2],0)/p.length})}
 if(!list.length)return;
 if(which===1)$('singleTitle').textContent=$('basic').checked&&m.reference_cell?'基本胞 / reference cell':explode?'单砖分解 / exploded brick':'单砖 / isolated brick';
 if(wholeDisk){scale=.475*Math.min(w,h);ox=w/2;oy=h/2}
 else if(!(euc&&which===0)){let [x0,x1,y0,y1]=bounds(list);if(ball){x0=y0=-1;x1=y1=1;if(Poincare3.isCompact(m.name)){ox=w/2;oy=h/2}}midX=(x0+x1)/2;midY=(y0+y1)/2;scale=.88*Math.min(w/Math.max(.0001,x1-x0),h/Math.max(.0001,y1-y0))*(ball&&Poincare3.isCompact(m.name)?1:zoom[which])}
 let xy=p=>[ox+(p[0]-midX)*scale,oy-(p[1]-midY)*scale];
 if(wholeDisk||ball){ctx.save();ctx.beginPath();ctx.arc(ox,oy,scale,0,2*Math.PI);ctx.fillStyle='#F0F4F6';ctx.fill();ctx.clip()}
 if(wholeDisk&&(!rx||!rx.complete)){for(let poly of hyperContext(m)){let path=pathFrom(curve(poly,m),xy);ctx.fillStyle=m.partial?'#edf0f2':'#f1f3f5';ctx.fill(path);ctx.lineWidth=.55;ctx.strokeStyle='#c2ccd1';ctx.stroke(path)}}
 if(which===0)hits=[];
 if(m.dimension===3)list.sort((a,b)=>a.z-b.z);
 if(m.hyperbolic&&m.dimension===3&&Poincare3.isCompact(m.name)){
    const records=list.map(o=>{let ci=which===0?(o.color??m.colors[o.tile]??0):0;return {raw:o.raw,color:colors3[(which===1?o.cell*3:ci)%colors3.length],alpha:$('opacity').checked?(which===0&&o.tile!==tile?.48:which===1?.65:.90):1,edge:o.tile===tile||which===1?'#314650':'#647985',edgeAlpha:$('opacity').checked&&which===0&&o.tile!==tile?.40:.86}});
    if(ball&&$('context3').checked){
       for(const raw of Poincare3.contextFaces(m.cells))records.push({raw,color:'#b6c4cd',alpha:0,edge:'#778f9c',edgeAlpha:.14});
    }
    Poincare3.draw(ctx,records,rot,xy,w,h,$('faces').checked,true);
    if(which===0)for(let o of list)hits.push({path:pathFrom(o.p,xy),tile:o.tile});
    if(ball){ctx.restore();ctx.beginPath();ctx.arc(ox,oy,scale,0,2*Math.PI);ctx.strokeStyle='#435d6b';ctx.lineWidth=1.5;ctx.stroke()}return;
 }
 for(let o of list){let path=pathFrom(o.p,xy),ci=which===0?(o.color??m.colors[o.tile]??0):0,col=(m.dimension===3?colors3:colors)[(which===1&&m.dimension===3?o.cell*3:ci)%colors.length];if(m.dimension===3){let base=normalLight(o.p);col=shade(col,base*(1-.055*(o.cell%4)));ctx.globalAlpha=$('opacity').checked?(which===0&&o.tile!==tile?.30:which===1?.60:.72):.97}else ctx.globalAlpha=$('opacity').checked?.56:.95;
 ctx.fillStyle=col;if($('faces').checked)ctx.fill(path);ctx.globalAlpha=1;
 if(m.dimension===3){ctx.strokeStyle=o.tile===tile||which===1?'#465963':'#677c88';ctx.lineWidth=which===1?.92:o.tile===tile?1.2:.55;ctx.globalAlpha=$('opacity').checked&&which===0&&o.tile!==tile?.43:.86;ctx.stroke(path);ctx.globalAlpha=1}
 if(which===0)hits.push({path,tile:o.tile})}
 if(m.dimension===2){let edges=new Map();for(let o of list){let a=o.raw;for(let k=0;k<a.length;k++){let u=a[k],v=a[(k+1)%a.length],key=[u.map(x=>x.toFixed(7)).join(','),v.map(x=>x.toFixed(7)).join(',')].sort().join(';');if(!edges.has(key))edges.set(key,{u,v,tiles:[]});edges.get(key).tiles.push(o.tile)}}for(let e of edges.values()){let inner=e.tiles.length===2&&e.tiles[0]===e.tiles[1];let path=pathFrom(segPoints(e.u,e.v,m.hyperbolic),xy,false);ctx.strokeStyle=inner?'#70858b':'#354956';ctx.lineWidth=inner?.65:((which===0&&e.tiles.includes(tile))?1.8:1.05);ctx.globalAlpha=inner?.75:.95;ctx.stroke(path);ctx.globalAlpha=1}}
 if(wholeDisk||ball){ctx.restore();ctx.beginPath();ctx.arc(ox,oy,scale,0,2*Math.PI);ctx.strokeStyle='#435d6b';ctx.lineWidth=1.5;ctx.stroke()}
}
function redraw(){if(scheduled)return;scheduled=true;requestAnimationFrame(()=>{scheduled=false;render(0);render(1)})}
function decodeGeometry(m){if(m.geometry_format==='indexed-faces-v1'&&!m.cells[0].polys){let V=m.vertex_pool,faces=a=>a.map(f=>f.map(i=>V[i]));for(let c of m.cells){c.polys=faces(c.f);if(c.cf)c.canonical_polys=faces(c.cf)}if(m.rf)m.reference_cell=faces(m.rf)}return m}
function loadCase(i){let c=CASES[i];if(c.geometry)return Promise.resolve(c.geometry);return new Promise((ok,fail)=>{let script=document.createElement('script');script.src=c.slug+'/geometry.js';script.onload=()=>{c.geometry=decodeGeometry(window.__GEOMETRY__);script.remove();ok(c.geometry)};script.onerror=fail;document.head.append(script)})}
function reset(){runtimeKey='';angX=.44;angY=.64;zoom=[1,1];pan=[[0,0],[0,0]];mobius=[1,0,0,0]}
function setTile(v){tile=typeof v==='string'&&/^[eh]:/.test(v)?v:Number(v);if(typeof tile==='string'&&tile.startsWith('h:')&&runtimeView?.groups?.has(tile))selectedRuntime=runtimeView.groups.get(tile);if(![...$('tile').options].some(o=>o.value===String(tile))){let o=document.createElement('option');o.value=tile;o.textContent='局部砖 '+tile.slice(2);$('tile').append(o)}$('tile').value=String(tile);redraw()}
async function selectCase(i){let token=++request;current=i;tile=0;runtimeView=null;runtimeKey='';selectedRuntime=null;reset();let c=CASES[i];$('case').value=i;location.hash=c.slug;$('scope').textContent='载入图形…';let m;try{m=await loadCase(i)}catch(e){$('scope').textContent='图形载入失败';return}if(token!==request)return;loaded=i;delete $('tile').dataset.runtimeKey;$('tile').innerHTML=Array.from({length:m.tiles},(_,j)=>'<option value="'+j+'">#'+(j+1)+'</option>').join('');$('svg').href=c.slug+'/preview.svg';$('json').href=c.slug+'/geometry.json';$('focusctl').hidden=m.dimension!==3;$('context3ctl').hidden=!(m.dimension===3&&m.hyperbolic&&Poincare3.isCompact(m.name));$('basicctl').hidden=!m.reference_cell;$('basic').checked=false;$('explodectl').hidden=m.dimension!==3;$('explode').checked=m.dimension===3;$('focus').value='all';$('opacity').checked=m.dimension===3;$('badges').textContent='';for(let t of [m.dimension+'D',m.hyperbolic?'Hyperbolic / 双曲':'Euclidean / 欧氏','n = '+m.n,m.cell_type||'',m.partial?'无限胞 · 有限真实面窗口':m.core+' 核心胞',c.method].filter(Boolean)){let b=document.createElement('span');b.className='badge';b.textContent=t;$('badges').append(b)}$('scope').textContent=m.dimension===3&&m.hyperbolic&&Poincare3.isCompact(m.name)?'庞加莱球：真实完整胞，测地面为与单位球正交的球面（或平面）；彩色为证书中的有限胞簇；灰色线框为反射生成的未归组背景胞。':m.name==='{3,4,4}'?'理想八面体蜂窝：每个完整胞有 8 个三角面、6 个理想顶点，每棱共 4 胞。Klein 球中展示真实有限胞簇。':m.display_note||(m.partial?'着色为有限砖样本；双曲背景的灰色旗室不代表砖的分组。':m.dimension===2&&m.hyperbolic?(m.runtime?'根据当前视域动态生成实际砖组；精度不足的远端仅示灰色边界。':'着色为已分组的砖；灰色为真实堆砌的延续，未赋予分组。'):m.dimension===2?'平移周期全图，按视口动态生成，可自由移动。':'各砖由 '+m.n+' 个完整胞组成；覆盖所选有限核心。');$('legend').textContent='基本胞数：'+m.n+(m.cell_type?' · '+m.cell_type:'')+(m.dimension===3?'；各胞独立上色；取消分解可观察原拼接关系。':'');$('gesture').textContent=m.dimension===3&&m.hyperbolic&&Poincare3.isCompact(m.name)?'拖拽旋转；完整球视图固定边界。选中砖或邻域后可平移、缩放。':m.dimension===3?'拖拽旋转；Shift 拖拽平移；滚轮缩放。':m.hyperbolic?'拖拽在固定圆盘内作双曲平移；滚轮沿指针方向移动。灰色为未分类背景。':'拖拽平移；滚轮缩放；可点击选择任意砖。';document.querySelectorAll('#index button').forEach(b=>b.classList.toggle('active',Number(b.dataset.i)===i));redraw()}
function group(c){return c.slug.split('/').slice(0,2).join('/')}
function label(c){return (c.slug.includes('/h-')?'H':'E')+c.dimension+' '+c.name}
function populateGroups(){let f=$('filter').value,opts=CASES.filter(c=>f==='all'||c.dimension===Number(f));let gs=[...new Map(opts.map(c=>[group(c),label(c)])).entries()];$('group').innerHTML=gs.map(([id,n])=>'<option value="'+id+'">'+n+'</option>').join('');let prefer=group(CASES[current]);if(gs.some(x=>x[0]===prefer))$('group').value=prefer;else if(gs.some(x=>x[0]==='2d/h-4-5'))$('group').value='2d/h-4-5';populate()}
function populate(){let g=$('group').value,opts=CASES.map((c,i)=>({c,i})).filter(({c})=>group(c)===g);$('case').innerHTML=opts.map(({c,i})=>'<option value="'+i+'">n='+c.n+' · '+c.method+(c.partial?' *':'')+'</option>').join('');$('index').innerHTML='';for(let {c,i} of opts){let b=document.createElement('button');b.dataset.i=i;b.textContent='n='+c.n+' · '+c.method;b.onclick=()=>selectCase(i);$('index').append(b)}$('cataloglink').innerHTML=g==='2d/h-4-5'?'<a href="2d/h-4-5/README-zh.md">完整认证砖形图录（110种）</a> · '+[2,3,4,5,6,7].map(n=>'<a href="2d/h-4-5/shapes-n0'+n+'.svg">n='+n+'</a>').join(' / '):'';selectCase(opts.some(x=>x.i===current)?current:opts[0].i)}
$('case').onchange=e=>selectCase(Number(e.target.value));$('filter').onchange=populateGroups;$('group').onchange=populate;$('tile').onchange=e=>setTile(e.target.value);$('faces').onchange=$('opacity').onchange=$('context3').onchange=$('focus').onchange=$('basic').onchange=$('explode').onchange=redraw;$('reset').onclick=()=>{reset();redraw()};
function pointerDisk(canvas,x,y){let r=canvas.getBoundingClientRect(),s=.475*Math.min(canvas.clientWidth,canvas.clientHeight);return cap([(x-r.left-r.width/2)/s,-(y-r.top-r.height/2)/s],.93)}
cnv.forEach((canvas,which)=>{let drag=null,start=null,moved=false;canvas.addEventListener('pointerdown',e=>{drag=start=[e.clientX,e.clientY];moved=false;canvas.setPointerCapture(e.pointerId)});canvas.addEventListener('pointermove',e=>{if(!drag||loaded!==current)return;let next=[e.clientX,e.clientY],dx=next[0]-drag[0],dy=next[1]-drag[1],m=CASES[current].geometry;moved ||= Math.hypot(next[0]-start[0],next[1]-start[1])>3;if(!which&&m.hyperbolic&&m.dimension===2){let a=pointerDisk(canvas,...drag),b=pointerDisk(canvas,...next);mobius=compose(shift(b),compose(shift(neg(a)),mobius))}else if(m.dimension===3&&!e.shiftKey){angY+=dx*.009;angX+=dy*.009}else{pan[which][0]+=dx;pan[which][1]+=dy}drag=next;redraw()});canvas.addEventListener('pointercancel',()=>drag=null);canvas.addEventListener('pointerup',e=>{if(!moved&&which===0){let r=canvas.getBoundingClientRect(),ctx=canvas.getContext('2d'),x=(e.clientX-r.left)*(devicePixelRatio||1),y=(e.clientY-r.top)*(devicePixelRatio||1);for(let i=hits.length-1;i>=0;i--)if(ctx.isPointInPath(hits[i].path,x,y)){setTile(hits[i].tile);break}}drag=null});canvas.addEventListener('wheel',e=>{e.preventDefault();let m=CASES[current].geometry;if(!m)return;if(!which&&m.hyperbolic&&m.dimension===2){let p=pointerDisk(canvas,e.clientX,e.clientY),a=p.map(x=>x*.003*Math.max(-100,Math.min(100,e.deltaY)));mobius=compose(shift(a),mobius)}else zoom[which]=Math.min(16,Math.max(!which&&m.dimension===2?.55:.35,zoom[which]*Math.exp(-e.deltaY*.001)));redraw()},{passive:false})});window.addEventListener('resize',redraw);
window.addEventListener('hashchange',()=>{let i=CASES.findIndex(c=>c.slug===decodeURIComponent(location.hash.slice(1)));if(i>=0&&i!==current){current=i;$('filter').value='all';populateGroups()}});let initial=CASES.findIndex(c=>c.slug===decodeURIComponent(location.hash.slice(1)));current=initial>=0?initial:CASES.findIndex(c=>c.slug==='2d/h-4-5/n05');populateGroups();
