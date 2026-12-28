/* Compact hyperbolic partition runtime. No libraries or precomputed flag polygons.
   Reflections generate exact combinatorial flags from a single Poincare triangle.
   The view isometries are applied to the seed, then inverse applied only for coloring. */
(() => {
 'use strict';
 const add=(a,b)=>[a[0]+b[0],a[1]+b[1]],sub=(a,b)=>[a[0]-b[0],a[1]-b[1]],mul=(a,b)=>[a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]],conj=a=>[a[0],-a[1]],scale=(a,k)=>[a[0]*k,a[1]*k],dot=(a,b)=>a[0]*b[0]+a[1]*b[1],norm2=a=>dot(a,a),cross=(a,b)=>a[0]*b[1]-a[1]*b[0];
 function div(a,b){return scale(mul(a,conj(b)),1/norm2(b))}
 const p2k=p=>scale(p,2/(1+norm2(p)));
 function move(p,a,b){return div(add(mul(a,p),b),add(mul(conj(b),p),conj(a)))}
 function inverse(p,a,b){return div(sub(mul(conj(a),p),b),sub(a,mul(conj(b),p)))}
 function clamp(p){let r=norm2(p);return r>1?scale(p,1/Math.sqrt(r)):p}
 function reflect(z,a,b){
   let det=cross(a,b),w;
   if(Math.abs(det)<1e-11){w=norm2(a)>norm2(b)?a:b;let r=norm2(w);if(r<1e-25)return z;return clamp(mul(scale(mul(w,w),1/r),conj(z)))}
   let A=1+norm2(a),B=1+norm2(b),c=[(A*b[1]-B*a[1])/(2*det),(a[0]*B-b[0]*A)/(2*det)],d=sub(z,c);
   if(norm2(d)<1e-25)return z;
   return clamp(add(c,scale(d,(norm2(c)-1)/norm2(d))));
 }
 const key=p=>p.map(x=>Math.round(x*1e8)).join(',');
 const triKey=t=>t.map(key).sort().join(';');
 function segmentDistance2(a,b){let v=sub(b,a),d=norm2(v);if(d<1e-26)return norm2(a);let t=Math.max(0,Math.min(1,-dot(a,v)/d));return norm2(add(a,scale(v,t)))}
 function hit(t,r2){let p=t.map(p2k);if(p.some(x=>norm2(x)<=r2+1e-11))return true;
  let c=p.map((v,i)=>cross(v,p[(i+1)%3]));if(c.every(x=>x>=-1e-13)||c.every(x=>x<=1e-13))return true;
  return p.some((v,i)=>segmentDistance2(v,p[(i+1)%3])<=r2+1e-11);
 }
 const cache=new WeakMap(),normalCache=new WeakMap();
 const isPoint=v=>Array.isArray(v)&&v.length>=2&&typeof v[0]==='number'&&typeof v[1]==='number';
 const isRing=v=>Array.isArray(v)&&v.length>=3&&isPoint(v[0]);
 function unpack(region){
   if(isRing(region))return [{outer:region,holes:[]}];
   if(region&&typeof region==='object'&&!Array.isArray(region)){
     if(isRing(region.outer))return [{outer:region.outer,holes:region.holes||[]}];
     if(region.polygons)return unpack(region.polygons);
   }
   if(Array.isArray(region))return region.flatMap(unpack);
   return [];
 }
 function ringInfo(r){let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;for(let p of r){x0=Math.min(x0,p[0]);x1=Math.max(x1,p[0]);y0=Math.min(y0,p[1]);y1=Math.max(y1,p[1])}return {r,x0,x1,y0,y1}}
 function contains(q,b){let [x,y]=q;if(x<b.x0||x>b.x1||y<b.y0||y>b.y1)return false;let yes=false,r=b.r;for(let i=0,j=r.length-1;i<r.length;j=i++){let a=r[i],z=r[j];if((a[1]>y)!==(z[1]>y)&&x<(z[0]-a[0])*(y-a[1])/(z[1]-a[1])+a[0])yes=!yes}return yes}
 function regionsFor(rt){
   if(!normalCache.has(rt))normalCache.set(rt,rt.regions.map(r=>unpack(r).map(p=>({outer:ringInfo(p.outer),holes:p.holes.filter(isRing).map(ringInfo)}))));
   return normalCache.get(rt)
 }
 function colorAt(q,regions){let selected=-1;for(let i=0;i<regions.length;i++)if(regions[i].some(p=>contains(q,p.outer)&&!p.holes.some(h=>contains(q,h)))){if(selected!==-1)return -1;selected=i}return selected}
 // Poincare transform of a Klein triangle maps its geodesic convex hull
 // projectively; original Euclidean Klein barycentric samples lie inside it.
 function classify(t,regions,a,b){
   let k=t.map(v=>p2k(inverse(v,a,b))),m=scale(k.reduce(add),1/3),i=colorAt(m,regions);if(i<0)return -1;
   // Reject unstable or straddling colors at additional interior test points.
   for(let p of k){let q=add(scale(m,.42),scale(p,.58));if(colorAt(q,regions)!==i)return -1}return i;
 }
 function generate(rt,pose,radius=.94){
   const a=pose.a,b=pose.b,R=Math.min(.99,Math.max(.7,rt.radius||radius)),rk=2*R/(1+R*R),r2=rk*rk,keyPose=[...a,...b,R].map(v=>v.toFixed(7)).join(',');
   let old=cache.get(rt);if(old&&old.key===keyPose)return old.data;
   let initial=rt.initial.map(p=>clamp(move(p,a,b))),regions=regionsFor(rt),Q=[initial],seen=new Set([triKey(initial)]),cells=[],edges=new Map(),unclassified=0,limit=false;
   for(let h=0;h<Q.length;h++){
     if(h>=26000){limit=true;break}
     let v=Q[h];if(!hit(v,r2))continue;let i=classify(v,regions,a,b);
     if(i<0)unclassified++;
     cells.push([i,v]);
     // Edge from original flag vertex to edge midpoint is a true cell edge.
     let k=[key(v[0]),key(v[1])].sort().join(';'),e=edges.get(k);
     if(!e){e={points:[v[0],v[1]],colors:new Set()};edges.set(k,e)}if(i>=0)e.colors.add(i);
     for(let j=0;j<3;j++){
       let w=v.slice(),u=v[(j+1)%3],z=v[(j+2)%3];w[j]=reflect(v[j],u,z);
       let k=triKey(w);if(!seen.has(k)&&hit(w,r2)){seen.add(k);Q.push(w)}
     }
   }
   let ev=[...edges.values()],data={cells,edges:ev.map(e=>e.points),boundaries:ev.filter(e=>e.colors.size>1).map(e=>e.points),radius:R,region:rt.region??0,unclassified,limit,window:[-1,1,-1,1],viewCoordinates:true};
   cache.set(rt,{key:keyPose,data});return data
 }
 window.HoneycombHyperbolic={generate};
})();
