// Ideal Gaussian research only. node ate.mjs [--test]
import fs from 'node:fs';
let state=917236;
function u(){state=(Math.imul(1664525,state)+1013904223)>>>0;return (state+.5)/4294967296;}
function norm(){return Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());}
const clip=(x,l,h)=>Math.max(l,Math.min(h,x));
const G=64, J=8, theta=.2, frac=.65;
function truth(x,overlap){
 const z=2*Math.floor(x/8)/7-1;
 const e=.5+(.5-overlap)*z;
 const h0=.35+.16*z+.05*z*z, h1=h0+theta+.08*z;
 return {e,h0,h1};
}
function data(n,overlap){
 return Array.from({length:n},(_,id)=>{
  const x=Math.floor(u()*G),t=truth(x,overlap);
  const d=+(u()<t.e),y=(d?t.h1:t.h0)+.1*(u()<.5?-1:1);
  if(y<0||y>1)throw Error("domain");
  return {x,d,y,f:id%2};
 });
}
function pilot(rows,g,rho,z){
 const h=Array.from({length:2},()=>Array.from({length:g},()=>[0,0,0,0]));
 for(const r of rows){const a=h[r.f][Math.floor(r.x*g/G)];a[2*r.d]++;a[2*r.d+1]+=2*r.y-1;}
 // (1, 2y-1), exact add/remove norm sqrt(2); all disjoint cells/folds.
 const sd=1/Math.sqrt(rho);
 const q=h.map((f,i)=>f.map((v,j)=>v.map((a,k)=>a+sd*z[i][j][k])));
 const N=q.flat().reduce((s,v)=>s+v[0]+v[2],0);
 const fits=q.map(f=>f.map(([n0,y0,n1,y1])=>({
  e:clip(n1/Math.max(1,n0+n1),0,1),
  h0:clip(.5+.5*y0/Math.max(1,n0),0,1),
  h1:clip(.5+.5*y1/Math.max(1,n1),0,1)
 })));
 return {fits,N};
}
function prediction(p,r,delta,mode,overlap){
 const g=p.fits[0].length,v=p.fits[1-r.f][Math.floor(r.x*g/G)],t=truth(r.x,overlap);
 return {e:clip(mode==='bad-e'||mode==='both-bad'?.5:mode==='oracle-e'?t.e:v.e,delta,1-delta),
 h0:mode==='bad-h'||mode==='both-bad'?.4:mode==='oracle-h'?t.h0:v.h0,
 h1:mode==='bad-h'||mode==='both-bad'?.4:mode==='oracle-h'?t.h1:v.h1};
}
function score(p,d,y,method){
 const {e,h0,h1}=p;
 if(method==='OR')return h1-h0;
 if(method==='IPW')return d?y/e:-y/(1-e);
 return h1-h0+(d?(y-h1)/e:-(y-h0)/(1-e));
}
function endpoints(p,delta,mode,overlap,method){
 let lo=Infinity,hi=-Infinity;
 for(let f=0;f<2;f++)for(let x=0;x<G;x++){
  const v=prediction(p,{f,x},delta,mode,overlap);
  for(let d=0;d<2;d++)for(let y=0;y<=1;y++){const w=score(v,d,y,method);lo=Math.min(lo,w);hi=Math.max(hi,w);}
 }
 return [lo,hi];
}
function calc(rows,p,delta,mode,overlap,method,rho,z,nref){
 const [lo,hi]=endpoints(p,delta,mode,overlap,method);
 const c=(lo+hi)/2, r=(hi-lo)/2;
 let S=0,T=0,W=0,bias=0;
 for(const row of rows){
  const w=score(prediction(p,row,delta,mode,overlap),row.d,row.y,method);
  W+=w;const t=r===0?0:(w-c)/r;S+=t;T+=t*t;
 }
 // Conditional population bias, diagnostic only (public simulation truth).
 for(let f=0;f<2;f++)for(let x=0;x<G;x++){
  const t=truth(x,overlap),v=prediction(p,{f,x},delta,mode,overlap);
  bias+=(t.e*score(v,1,t.h1,method)+(1-t.e)*score(v,0,t.h0,method)-(t.h1-t.h0))/(2*G);
 }
 // Joint count, centered normalized sum, free square-minus-count.
 // Independent Gaussian noises with a+b=2rho, a=.2*2rho.
 const a=.4*rho,b=1.6*rho, N=rows.length+z[0]/Math.sqrt(a);
 const St=S+z[1]/Math.sqrt(b),Qt=T-rows.length+z[2]/Math.sqrt(b);
 const joint=clip(c+r*St/Math.max(.1*nref,N),-1,1);
 // Prior alternative: uncentered scalar score with private training count.
 const old=clip((W+Math.max(Math.abs(lo),Math.abs(hi))*z[1]/Math.sqrt(2*rho))/Math.max(.1*nref,p.N),-1,1);
 return {joint,old,bias,r,guard:N<.1*nref,N,St,Qt};
}
function run(){
 const results=[],reps=100;
 for(const n of [256,1024,4096])for(const overlap of [.03,.25])for(const rho of [.1,1]){
  const acc=new Map();
  for(let j=0;j<reps;j++){
   const rows=data(n,overlap),zz=Array.from({length:2},()=>Array.from({length:G},()=>Array.from({length:4},norm))),z=[norm(),norm(),norm()];
   for(const g of [J,G]){
    const p=pilot(rows,g,rho*frac,zz);
    for(const delta of [.05,.15,.25])for(const mode of ['fit','bad-e','bad-h','both-bad','oracle-e','oracle-h'])for(const method of ['AIPW','IPW','OR']){
     const v=calc(rows,p,delta,mode,overlap,method,rho*(1-frac),z,n);
     const key=[g,delta,mode,method].join(':');const a=acc.get(key)||[0,0,0,0,0,0,0];
     const e=v.joint-theta,o=v.old-theta;
     a[0]+=e;a[1]+=e*e;a[2]+=o*o;a[3]+=v.bias;a[4]+=v.bias*v.bias;a[5]+=v.r;a[6]+=+v.guard;acc.set(key,a);
    }
   }
  }
  for(const [key,a] of acc){const [g,delta,mode,method]=key.split(':');results.push({n,overlap,rho,g:+g,delta:+delta,mode,method,bias:a[0]/reps,mse:a[1]/reps,oldMse:a[2]/reps,popBias:a[3]/reps,popBiasSquared:a[4]/reps,radius:a[5]/reps,guard:a[6]/reps});}
 }
 return {seed:917236,reps,results};
}
function test(){
 const rows=data(127,.03),z=Array.from({length:2},()=>Array.from({length:G},()=>Array.from({length:4},norm))),p=pilot(rows,J,.6,z);
 for(const method of ['AIPW','IPW','OR'])for(const mode of ['fit','bad-e','bad-h','both-bad','oracle-e','oracle-h']){
  const [lo,hi]=endpoints(p,.05,mode,.03,method);
  for(const row of rows){
   const w=score(prediction(p,row,.05,mode,.03),row.d,row.y,method);
   if(w<lo-1e-12||w>hi+1e-12)throw Error("range");
   const t=hi===lo?0:(2*w-hi-lo)/(hi-lo);
   if(.4+1.6*(t*t+(t*t-1)**2)>2+1e-12)throw Error("sensitivity");
  }
 }
 for(const mode of ['oracle-e','oracle-h']){
  const v=calc(rows,p,.01,mode,.03,'AIPW',.4,[0,0,0],127);
  if(Math.abs(v.bias)>1e-12)throw Error("double robustness");
 }
 const bad=calc(rows,p,.05,'oracle-e',.03,'AIPW',.4,[0,0,0],127);
 if(!Number.isFinite(bad.joint))throw Error("ratio");
 return "endpoint, augmentation and double robustness checks passed";
}
if(process.argv.includes('--test'))console.log(test());
else fs.writeFileSync('ate-results.json',JSON.stringify(run(),null,2)+'\n');
