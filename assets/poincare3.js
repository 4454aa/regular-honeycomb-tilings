/* Compact H^3: exact Klein-to-Poincare coordinates, subdivided geodesic faces.
   The input remains the certified Klein geometry; tessellation is display only. */
(function(root){
 'use strict';
 const compact=new Set(['{3,5,3}','{4,3,5}','{5,3,4}','{5,3,5}']);
 const isCompact=s=>compact.has(String(s).replace(/\s/g,''));
 const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,t)=>a.map(x=>x*t),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
 const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 const mix=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t);
 function point(p){const s=1+Math.sqrt(Math.max(0,1-dot(p,p)));return p.map(x=>x/s)}
 function subdivisions(f){let d=0;for(let i=0;i<f.length;i++)for(let j=i+1;j<f.length;j++)d=Math.max(d,Math.hypot(...sub(f[i],f[j])));return Math.max(2,Math.min(9,Math.ceil(9*d)))}
 function boundary(f){const n=Math.max(8,subdivisions(f)*2),out=[];for(let i=0;i<f.length;i++)for(let j=0;j<n;j++)out.push(point(mix(f[i],f[(i+1)%f.length],j/n)));return out}
 const cache=new WeakMap();
 function geometry(f){
   if(cache.has(f))return cache.get(f);
   const c=mul(f.reduce(add),1/f.length),n=subdivisions(f),tris=[];
   for(let i=0;i<f.length;i++){
     const a=f[i],b=f[(i+1)%f.length],u=sub(a,c),v=sub(b,c),at=(j,k)=>point(add(c,add(mul(u,j/n),mul(v,k/n))));
     for(let j=0;j<n;j++)for(let k=0;k<n-j;k++){
       const A=at(j,k),B=at(j+1,k),C=at(j,k+1);tris.push([A,B,C]);
       if(j+k<n-1)tris.push([B,at(j+1,k+1),C]);
     }
   }
   const result={tris,edge:boundary(f)};cache.set(f,result);return result
 }
 const rgba=(s,a=1)=>[1,3,5].map(i=>parseInt(s.slice(i,i+2),16)/255).concat(a);
 function light(t){const n=cross(sub(t[1],t[0]),sub(t[2],t[0]));return .68+.32*Math.abs(dot(n,[-.34,.46,.82])/(Math.hypot(...n)||1))}
 let off,gl,program,buffer;
 function init(){
   if(gl!==undefined)return gl;
   try{
     off=document.createElement('canvas');gl=off.getContext('webgl',{alpha:true,antialias:true,preserveDrawingBuffer:true,premultipliedAlpha:true});
     if(!gl)return null;
     const compile=(kind,src)=>{const s=gl.createShader(kind);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s};
     program=gl.createProgram();gl.attachShader(program,compile(gl.VERTEX_SHADER,'attribute vec3 aPos;attribute vec4 aColor;varying vec4 c;void main(){gl_Position=vec4(aPos,1.);c=aColor;}'));
     gl.attachShader(program,compile(gl.FRAGMENT_SHADER,'precision mediump float;varying vec4 c;void main(){gl_FragColor=c;}'));gl.linkProgram(program);
     if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(program));
     buffer=gl.createBuffer();
   }catch(e){console.warn('Poincare3 software fallback',e);gl=null}
   return gl
 }
 function fallback(ctx,records,rot,xy,fill,edges){
   const sorted=records.map(r=>{const p=boundary(r.raw).map(rot);return {...r,p,z:p.reduce((s,v)=>s+v[2],0)/p.length}}).sort((a,b)=>a.z-b.z);
   for(const r of sorted){ctx.beginPath();r.p.forEach((p,i)=>{const q=xy(p);i?ctx.lineTo(...q):ctx.moveTo(...q)});ctx.closePath();if(fill&&(r.alpha??1)>0){ctx.globalAlpha=r.alpha;ctx.fillStyle=r.color;ctx.fill()}if(edges){ctx.globalAlpha=r.edgeAlpha??.8;ctx.strokeStyle=r.edge||'#405763';ctx.lineWidth=.85;ctx.stroke()}}ctx.globalAlpha=1
 }
 function draw(ctx,records,rot,xy,w,h,fill=true,edges=true){
   if(!init()){fallback(ctx,records,rot,xy,fill,edges);return}
   const W=ctx.canvas.width,H=ctx.canvas.height;
   if(off.width!==W||off.height!==H){off.width=W;off.height=H}
   gl.viewport(0,0,W,H);gl.clearColor(0,0,0,0);gl.clearDepth(1);gl.depthMask(true);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
   gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
   gl.useProgram(program);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
   const p=gl.getAttribLocation(program,'aPos'),c=gl.getAttribLocation(program,'aColor');gl.enableVertexAttribArray(p);gl.enableVertexAttribArray(c);gl.vertexAttribPointer(p,3,gl.FLOAT,false,28,0);gl.vertexAttribPointer(c,4,gl.FLOAT,false,28,12);
   const opaque=[],trans=[],lines=[];
   const append=(arr,v,clr)=>{const q=xy(v);arr.push(2*q[0]/w-1,1-2*q[1]/h,-v[2]*.98,...clr)};
   for(const r of records){
     const g=geometry(r.raw);
     if(fill&&(r.alpha??1)>0){const base=rgba(r.color,r.alpha??1);for(const tri of g.tris){const t=tri.map(rot),l=light(t),clr=base.map((v,i)=>i===3?v:v*l);if(clr[3]>.995){for(const v of t)append(opaque,v,clr)}else trans.push({t,clr,z:(t[0][2]+t[1][2]+t[2][2])/3})}}
     if(edges){const es=g.edge.map(rot),clr=rgba(r.edge||'#405763',r.edgeAlpha??.8);for(let i=0;i<es.length;i++){append(lines,es[i],clr);append(lines,es[(i+1)%es.length],clr)}}
   }
   const submit=(a,mode)=>{if(!a.length)return;gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(a),gl.STREAM_DRAW);gl.drawArrays(mode,0,a.length/7)};
   gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1,1);submit(opaque,gl.TRIANGLES);
   gl.depthMask(false);const ta=[];trans.sort((a,b)=>a.z-b.z);for(const o of trans)for(const v of o.t)append(ta,v,o.clr);submit(ta,gl.TRIANGLES);
   gl.disable(gl.POLYGON_OFFSET_FILL);submit(lines,gl.LINES);gl.depthMask(true);
   ctx.drawImage(off,0,0,w,h)
 }
 // A finite, unclassified context around the origin; only genuine reflected cells.
 const key=p=>point(p).map(x=>Math.round(x*1e6)).join(',');
 function center(polys){
   const V=new Map();for(const f of polys)for(const p of f)V.set(p.map(x=>x.toFixed(9)).join(','),p);
   let v=[0,0,0],t=0;for(const p of V.values()){const a=1/Math.sqrt(Math.max(1e-12,1-dot(p,p)));t+=a;v=add(v,mul(p,a))}
   return mul(v,1/t)
 }
 function neighbors(o){
   const out=[];for(const f of o.polys){
     const a=f[0],n=cross(sub(f[1],a),sub(f[2],a)),d=dot(n,a),s=dot(n,n)-d*d;
     if(s<1e-22)continue;
     const reflect=p=>{const l=2*(dot(n,p)-d)/s,den=1-l*d;return mul(sub(p,mul(n,l)),1/den)};
     const c=reflect(o.c);if(dot(c,c)>=1-1e-9||!Number.isFinite(dot(c,c)))continue;
     out.push({c,polys:o.polys.map(f=>f.map(reflect))})
   }return out
 }
 const contextCache=new WeakMap();
 function context(cells,limit=190){
   if(contextCache.has(cells))return contextCache.get(cells);
   const original=cells.filter(x=>x.polys?.length).map(x=>({c:center(x.polys),polys:x.polys}));
   if(!original.length)return [];
   const occupied=new Set(original.map(o=>key(o.c))),norm=o=>dot(o.c,o.c);
   let seed=original.slice().sort((a,b)=>norm(a)-norm(b))[0];
   for(let i=0;i<64;i++){let n=neighbors(seed).sort((a,b)=>norm(a)-norm(b))[0];if(!n||norm(n)>=norm(seed)-1e-10)break;seed=n}
   const seen=new Set([key(seed.c)]),queue=[seed],out=[];
   for(let i=0;i<limit&&queue.length;i++){
     queue.sort((a,b)=>norm(a)-norm(b));const o=queue.shift();
     if(!occupied.has(key(o.c)))out.push(o);
     for(const v of neighbors(o)){let k=key(v.c);if(!seen.has(k)&&norm(v)<.9994){seen.add(k);queue.push(v)}}
   }
   contextCache.set(cells,out);return out
 }
 function contextFaces(cells){
   const seen=new Set(),out=[];
   for(const cell of context(cells))for(const raw of cell.polys){
     const k=raw.map(v=>v.map(x=>Math.round(x*1e6)).join(',')).sort().join(';');
     if(seen.has(k))continue;seen.add(k);out.push(raw)
   }return out
 }
 root.Poincare3={isCompact,point,boundary,draw,geometry,center,context,contextFaces};
})(typeof window!=='undefined'?window:globalThis);
