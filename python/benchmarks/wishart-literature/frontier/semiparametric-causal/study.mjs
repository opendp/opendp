// Ideal Gaussian benchmark; synthetic fixed-size evaluation, not production DP.
import fs from 'node:fs';
let state=182736;
function unif(){state=(Math.imul(1664525,state)+1013904223)>>>0;return (state+.5)/4294967296;}
function normal(){return Math.sqrt(-2*Math.log(unif()))*Math.cos(2*Math.PI*unif());}
const clip=(x,l,h)=>Math.max(l,Math.min(h,x));
const theta=.5;
function dataset(n,k,overlap){
 return Array.from({length:n},(_,i)=>{
  const x=Math.floor(unif()*k), z=2*x/(k-1)-1;
  const m=.5+(.5-overlap)*z, d=+(unif()<m);
  const y=theta*d+.45*z+.2*(2*+(unif()<.5)-1);
  return {x,d,y,m,l:theta*m+.45*z,fold:i%2};
 });
}
function fit(rows,k,rho){
 // Normalized vector (1,D,Y/1.2), per-user norm <= sqrt(3).
 const a=Array.from({length:k},()=>[0,0,0]);
 for(const r of rows){a[r.x][0]++;a[r.x][1]+=r.d;a[r.x][2]+=r.y/1.2;}
 const sd=rho===Infinity?0:Math.sqrt(3/(2*rho));
 return a.map(v=>{
  const [c,d,y]=v.map(t=>t+sd*normal());
  return [clip(d/Math.max(1,c),0,1),clip(1.2*y/Math.max(1,c),-1.2,1.2)];
 });
}
function target(rows,predict,rho,orthogonal){
 let A=0,B=0;
 for(const r of rows){
  const [m,l]=predict(r),u=r.d-m,v=(r.y-l)/2.4;
  A+=orthogonal?u*u:u*r.d; B+=u*v;
 }
 // |u|<=1, |v|<=1, |u*d|<=1; addition norm <=sqrt(2).
 const sd=rho===Infinity?0:1/Math.sqrt(rho);
 A+=sd*normal();B+=sd*normal();
 return {estimate:clip(2.4*B/Math.max(.02*rows.length,A),-2,2),guard:A<.02*rows.length};
}
function trial(rows,k,rho,frac,method){
 const folds=[rows.filter(r=>r.fold===0),rows.filter(r=>r.fold===1)];
 if(method==='oracle'||method==='private-oracle')return target(rows,r=>[r.m,r.l],method==='oracle'?Infinity:rho,true);
 if(method==='holdout'){
  const f=fit(folds[0],k,rho);return target(folds[1],r=>f[r.x],rho,true);
 }
 const rn=method==='nonprivate'?Infinity:rho*frac,rs=method==='nonprivate'?Infinity:rho*(1-frac);
 const f=folds.map(a=>fit(a,k,rn));
 return target(rows,r=>f[1-r.fold][r.x],rs,true);
}
// Separate nonorthogonal regression adjustment: within public treatment
// strata estimate outcome conditional on X, then evaluate h1-h0.
// Sensitivity of (count,Y/1.2) <=sqrt(2); one-way split, full rho each.
function adjustment(rows,k,rho){
 const a=Array.from({length:2*k},()=>[0,0]);
 for(const r of rows.filter(r=>r.fold===0)){const v=a[2*r.x+r.d];v[0]++;v[1]+=r.y/1.2;}
 const sd=1/Math.sqrt(rho);
 const h=a.map(([c,y])=>clip(1.2*(y+sd*normal())/Math.max(1,c+sd*normal()),-1.2,1.2));
 const evals=rows.filter(r=>r.fold===1);
 let sum=0;for(const r of evals)sum+=h[2*r.x+1]-h[2*r.x];
 // Public simulation size used only for normalization, not a private count claim.
 return {estimate:clip((sum+2.4/Math.sqrt(2*rho)*normal())/evals.length,-2,2),guard:false};
}
const specs=[['oracle',0],['private-oracle',0],['nonprivate',0],['holdout',0],['adjustment',0],... [.05,.15,.35,.65,.85].map(f=>['crossfit',f])];
const results=[];
for(const n of [256,1024,4096])for(const k of [4,16,64])for(const overlap of [.05,.25])for(const rho of [.1,1]){
 const accum=specs.map(()=>[0,0,0]);const reps=120;
 for(let j=0;j<reps;j++){
  const rows=dataset(n,k,overlap);
  specs.forEach(([method,frac],i)=>{
   const {estimate,guard}=method==='adjustment'?adjustment(rows,k,rho):trial(rows,k,rho,frac,method);
   const err=estimate-theta;accum[i][0]+=err;accum[i][1]+=err*err;accum[i][2]+=+guard;
  });
 }
 specs.forEach(([method,frac],i)=>results.push({n,k,overlap,rho,method,frac,bias:accum[i][0]/reps,mse:accum[i][1]/reps,guard:accum[i][2]/reps}));
}
fs.writeFileSync('results.json',JSON.stringify({seed:182736,reps:120,results},null,2)+'\n');
