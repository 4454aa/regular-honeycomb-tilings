/* Exact recurrence from Coxeter reflections / finite quotient transitions.
   Coordinates are Klein world coordinates; viewport mapping is supplied by caller.
   No geometry is colored unless its whole n-cell component is recovered and overlap checked. */
(function(root){
'use strict';
const I=[[1,0,0],[0,1,0],[0,0,1]], mm=(A,B)=>A.map(a=>[0,1,2].map(j=>a[0]*B[0][j]+a[1]*B[1][j]+a[2]*B[2][j])),
 mv=(A,v)=>A.map(a=>a[0]*v[0]+a[1]*v[1]+a[2]*v[2]),
 norm=p=>Math.hypot(...p), proj=v=>[v[1]/v[0],v[2]/v[0]],
 disk=p=>p.map(x=>x/(1+Math.sqrt(Math.max(0,1-p[0]**2-p[1]**2)))),
 mod=(a,n)=>((a%n)+n)%n, cache=new WeakMap();
function center(s,R){return proj(mv(s.T,R.center))}
function key(s,R){return disk(center(s,R)).map(x=>Math.round(x*1e8)).join(',')}
function good(p){return Number.isFinite(p[0]+p[1])&&norm(p)<=1.00000001}
function shift(s,i,R){let T=mm(s.T,R.steps[i]);if(R.kind==='radial')return {T,via:i};
 let [f,e,sg]=R.table[s.f][i];return {T,f,s:mod(s.s+sg*R.vol[e],R.prime),via:i}
}
function neighbors(s,R){return R.steps.map((_,i)=>shift(s,i,R))}
function distance(s,R){let c=mv(s.T,R.center),v=R.ref;return v[0]*c[0]-v[1]*c[1]-v[2]*c[2]}
function next(s,R){let ns=neighbors(s,R),best=ns[0],v=distance(best,R);for(let n of ns.slice(1)){let a=distance(n,R);if(a>v){v=a;best=n}}return best}
function prev(s,R){let k=key(s,R),d=distance(s,R), candidates=neighbors(s,R).filter(u=>distance(u,R)<d-1e-9&&key(next(u,R),R)===k);return candidates.length===1?candidates[0]:candidates.length?false:null}
function radialGroup(s,m){
 let R=m.runtime,u=s,back=0,seen=new Set();
 while(true){let k=key(u,R);if(seen.has(k)||back>180)return null;seen.add(k);let p=prev(u,R);if(p===false)return null;if(!p)break;u=p;back++}
 for(let i=0;i<Math.floor(back/m.n)*m.n;i++)u=next(u,R)
 let out=[],relative=I;for(let i=0;i<m.n;i++){out.push({...u,relative});u=next(u,R);relative=mm(relative,R.steps[u.via])}
 let keys=new Set(out.map(s=>key(s,R)));return keys.size===m.n&&keys.has(key(s,R))?out:null
}
function periodicGroup(s,m,active){let R=m.runtime,out=[{...s,relative:I}],seen=new Set([key(s,R)]);
 for(let j=0;j<out.length;j++){let v=out[j];for(let i=0;i<R.steps.length;i++){let [f,e,sg]=R.table[v.f][i],sheet=mod(sg===1?v.s:v.s-R.vol[e],R.prime);
   if(!active.has(e+','+sheet))continue;
   let u=shift(v,i,R), k=key(u,R);if(!seen.has(k)){seen.add(k);out.push({...u,relative:mm(v.relative,R.steps[i])});if(out.length>m.n)return null}
 }}return out.length===m.n?out:null
}
function canonicalMatrix(states,R){let sum=[0,0,0];for(let s of states){let v=mv(s.T,R.center);sum=sum.map((x,j)=>x+v[j])}
 let len=Math.sqrt(sum[0]**2-sum[1]**2-sum[2]**2);if(!(len>0))return I;
 let [t,x,y]=sum.map(a=>a/len);return [[t,-x,-y],[-x,1+x*x/(1+t),x*y/(1+t)],[-y,x*y/(1+t),1+y*y/(1+t)]]
}
function hash(k){let h=2166136261;for(let i=0;i<k.length;i++){h^=k.charCodeAt(i);h=Math.imul(h,16777619)}return (h>>>0)%16}
function groupCells(states,m,core){
 let R=m.runtime,B=canonicalMatrix(states.map(s=>({T:s.relative||s.T})),R),ids=states.map(s=>key(s,R)),tile='h:'+ids.slice().sort()[0],color=hash(tile);
 // Rotate normalized coordinates with the same Lorentz transform for the whole brick.
 let cells=states.map((s,i)=>{let bc=mm(B,s.relative||s.T),center_=center(s,R);return {tile,cell:i,color,core:core.has(ids[i]),center:center_,polys:[R.vertices.map(v=>proj(mv(s.T,v)))],canonical_polys:[R.vertices.map(v=>proj(mv(bc,v)))]}})
 if(cells.some(c=>!good(c.center)||c.polys[0].some(p=>!good(p))||c.canonical_polys[0].some(p=>!good(p))))return null;
 return {tile,cells,ids}
}
function visible(m,map,options={}){
 let R=m.runtime;if(!R||!['radial','periodic'].includes(R.kind))return null;
 let C=cache.get(m)||{seed:{T:I,f:0,s:0},active:new Set((R.edge_keys||[]).map(x=>x.join(',')))};cache.set(m,C)
 let seed=C.seed,dist=s=>norm(disk(map(center(s,R))));
 // Move to the nearest visible cell without walking from the fixed origin every frame.
 for(let i=0;i<180;i++){let ns=neighbors(seed,R).filter(s=>good(center(s,R))).map(s=>[s,dist(s)]).sort((a,b)=>a[1]-b[1]);if(!ns.length||!(ns[0][1]<dist(seed)-1e-8))break;seed=ns[0][0]}
 if(!good(center(seed,R))||!Number.isFinite(dist(seed)))return null;C.seed=seed;
 let max=options.maxCore||650,radius=options.radius||.955,queue=[seed],seen=new Set([key(seed,R)]),core=new Set();
 for(let i=0;i<queue.length&&i<max;i++){
   let s=queue[i];core.add(key(s,R));if(dist(s)>radius)continue;
   for(let u of neighbors(s,R)){let c=center(u,R);if(!good(c))continue;let k=key(u,R);if(!seen.has(k)){seen.add(k);queue.push(u)}}
 }
 let assigned=new Map(),physical=new Set(),groups=new Map(),cells=[],failures=0;
 for(let s of queue.slice(0,max)){let k=key(s,R);if(assigned.has(k))continue;
   let us=R.kind==='periodic'?periodicGroup(s,m,C.active):radialGroup(s,m);if(!us){failures++;continue}
   let g=groupCells(us,m,core);if(!g||!g.ids.includes(k)||g.ids.some(id=>assigned.has(id))){failures++;continue}
   let coords=g.cells.map(c=>c.center.map(v=>Math.round(v*1e8)).join(','));if(new Set(coords).size!==coords.length||coords.some(k=>physical.has(k))){failures++;continue}for(let k of coords)physical.add(k);
   groups.set(g.tile,g.cells);for(let id of g.ids)assigned.set(id,g.tile);cells.push(...g.cells)
 }
 return {cells,groups,tiles:groups.size,core:core.size,complete:failures===0&&queue.length<=max,failures};
}
root.HyperbolicRuntime={visible};
})(typeof globalThis==='undefined'?window:globalThis);
