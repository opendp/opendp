// Ideal Gaussian research benchmark. Run: node reuse.mjs
import fs from 'node:fs';
let state=839172;
function uniform(){state=(Math.imul(state,1664525)+1013904223)>>>0;return (state+.5)/4294967296;}
function normal(){return Math.sqrt(-2*Math.log(uniform()))*Math.cos(2*Math.PI*uniform());}
const clamp=(x,l,h)=>Math.max(l,Math.min(h,x));
const R=1.25, L=2*R, theta=.5, delta=.05;
const specs=[['reuse',1],['direct',.15],['direct',.35],['direct',.65],['direct',.85],['oracle',0],['nonprivate',0]];
function empty(K,g){return Array.from({length:K},()=>Array.from({length:g},()=>[0,0,0,0]));}
function dataset(n,K,g,overlap,hetero){
 const raw=empty(K,g),rows=[];
 for(let id=0;id<n;id++){
  const x=Math.floor(uniform()*g),z=2*x/(g-1)-1;
  const e=.5+(.5-overlap)*z;
  const h0=.35*z, tau=theta+(hetero?.2*z:0), h1=h0+tau;
  const d=+(uniform()<e),y=(d?h1:h0)+.2*(uniform()<.5?-1:1);
  if(Math.abs(y)>R)throw Error('outcome outside domain');
  const f=id%K; // public stable ID, never recomputed after deletion
  const r=raw[f][x];r[2*d]++;r[2*d+1]+=y/R;
  rows.push({f,x,d,y,e,h0,h1,l:h0+e*tau});
 }
 return {raw,rows};
}
// Disjoint folds and treatment cells: one row contributes (1,Y/R).
// Exact squared add/remove sensitivity 2. Same standard normals across allocations.
function perturb(raw,z,rho){const sd=1/Math.sqrt(rho);return raw.map((f,i)=>f.map((r,j)=>r.map((v,h)=>v+sd*z[i][j][h])));}
function fit(blocks,K,g){
 const total=Array.from({length:g},()=>[0,0,0,0]);
 for(const f of blocks)for(let x=0;x<g;x++)for(let j=0;j<4;j++)total[x][j]+=f[x][j];
 return blocks.map(f=>f.map((r,x)=>{
  const [n0,y0,n1,y1]=total[x].map((v,j)=>v-r[j]);
  const m=clamp(n1/Math.max(1,n0+n1),0,1);
  const l=clamp(R*(y0+y1)/Math.max(1,n0+n1),-R,R);
  const e=clamp(m,delta,1-delta);
  const h0=clamp(R*y0/Math.max(1,n0),-R,R);
  const h1=clamp(R*y1/Math.max(1,n1),-R,R);
  return {m,l,e,h0,h1};
 }));
}
function linear(p,d){
 const u=d-p.m;
 const c=p.h1-p.h0, w=d?1/p.e:-1/(1-p.e), h=d?p.h1:p.h0;
 // A, B, W, N = sums of affine functions of y/R.
 return [[u*u,0],[-u*p.l/L,u*R/L],[c-w*h,w*R],[1,0]];
}
function getMoments(blocks,pilots){
 let ans=[0,0,0,0];
 for(let f=0;f<blocks.length;f++)for(let x=0;x<blocks[f].length;x++)for(let d=0;d<2;d++){
  const [n,y]=blocks[f][x].slice(2*d,2*d+2);
  linear(pilots[f][x],d).forEach(([a,b],j)=>ans[j]+=a*n+b*y);
 }
 return ans;
}
function bounds(pilots){
 let plr=0,ate=0;
 for(const f of pilots)for(const p of f)for(let d=0;d<2;d++)for(const y of [-1,1]){
  const [a,b,w]=linear(p,d).map(([c,s])=>c+s*y);
  plr=Math.max(plr,a*a+b*b);ate=Math.max(ate,Math.abs(w));
 }
 return {plr,ate};
}
function direct(raw,privateBlocks,pilots,rho,z){
 const v=getMoments(raw,pilots),s=bounds(pilots);
 const sd=Math.sqrt(s.plr/(2*rho));
 v[0]+=sd*z[0];v[1]+=sd*z[1];
 v[2]+=s.ate/Math.sqrt(2*rho)*z[2];
 // Count is already private in the training transcript. PLR and AIPW
 // are separate mechanisms, NOT a joint release of these three coordinates.
 v[3]=privateBlocks.flat().reduce((n,r)=>n+r[0]+r[2],0);
 return v;
}
function evaluate(v,nref){
 // Public design reference nref fixed across all adjacent datasets,
 // NOT the actual dataset size in the privacy statement.
 return [clamp(L*v[1]/Math.max(.02*nref,v[0]),-2,2),
         clamp(v[2]/Math.max(.1*nref,v[3]),-2,2),
         +(v[0]<.02*nref),+(v[3]<.1*nref)];
}
function oracle(rows,nref,rho,z){
 let a=0,b=0,w=0;
 for(const r of rows){
  const u=r.d-r.e;a+=u*u;b+=u*(r.y-r.l)/L;
  w+=r.h1-r.h0+(r.d?(r.y-r.h1)/r.e:-(r.y-r.h0)/(1-r.e));
 }
 // Not a private count oracle: public fixed nref for ATE normalization;
 // ATE score and PLR moment releases are separate comparisons.
 const sd=1/Math.sqrt(rho);
 return evaluate([a+sd*z[0],b+sd*z[1],w+2*R/delta/Math.sqrt(2*rho)*z[2],nref],nref);
}
function run(){
 const results=[], reps=100;
 for(const n of [256,1024,4096])for(const K of [2,4])for(const g of [4,16,64])for(const overlap of [.05,.25])for(const rho of [.1,1]){
  // Heterogeneous ATE uses a separate DGP. PLR evaluated only in constant-effect DGP.
  const sums=specs.map(()=>Array.from({length:2},()=>[0,0,0,0,0]));
  for(let j=0;j<reps;j++)for(const model of [0,1]){
   const {raw,rows}=dataset(n,K,g,overlap,model===1);
   const z=raw.map(f=>f.map(r=>r.map(()=>normal()))),zs=[normal(),normal(),normal()];
   let baseline=0;
   specs.forEach(([method,frac],i)=>{
    let out;
    if(method==='oracle')out=oracle(rows,n,rho,zs);
    else if(method==='nonprivate')out=evaluate(getMoments(raw,fit(raw,K,g)),n);
    else{
     const p=perturb(raw,z,rho*frac),f=fit(p,K,g);
     out=evaluate(method==='reuse'?getMoments(p,f):direct(raw,p,f,rho*(1-frac),zs),n);
    }
    const err=out[model]-theta, sq=err*err;
    if(i===0)baseline=sq;
    const a=sums[i][model];a[0]+=err;a[1]+=sq;a[2]+=out[2+model];a[3]+=sq-baseline;a[4]+=(sq-baseline)**2;
   });
  }
  specs.forEach(([method,frac],i)=>sums[i].forEach((a,model)=>{
   const diff=a[3]/reps;
   results.push({n,K,g,overlap,rho,model:model?'ate':'plr',method,frac,bias:a[0]/reps,mse:a[1]/reps,guard:a[2]/reps,pairedDifference:diff,pairedSE:Math.sqrt(Math.max(0,a[4]/reps-diff*diff)/(reps-1))});
  }));
 }
 return {seed:839172,reps,results};
}
function test(){
 for(const K of [2,4])for(const g of [4,16]){
  const {raw,rows}=dataset(257,K,g,.05,true);
  const z=raw.map(f=>f.map(r=>r.map(()=>normal())));
  const noisy=perturb(raw,z,.3),f=fit(noisy,K,g),v=getMoments(raw,f);
  let reference=[0,0,0,0];const b=bounds(f);
  for(const row of rows){
   const p=f[row.f][row.x],u=row.d-p.m;
   const a=u*u,s=u*(row.y-p.l)/L,w=p.h1-p.h0+(row.d?(row.y-p.h1)/p.e:-(row.y-p.h0)/(1-p.e));
   reference[0]+=a;reference[1]+=s;reference[2]+=w;reference[3]++;
   if(a*a+s*s>b.plr+1e-12||Math.abs(w)>b.ate+1e-12)throw Error("sensitivity");
  }
  if(v.some((x,i)=>Math.abs(x-reference[i])>1e-9))throw Error("decode");
  const row=rows[0],q=raw[row.f][row.x];q[2*row.d]--;q[2*row.d+1]-=row.y/R;
  const diff=getMoments(raw,f).map((x,i)=>v[i]-x);
  const p=f[row.f][row.x],u=row.d-p.m;
  const expected=[u*u,u*(row.y-p.l)/L,p.h1-p.h0+(row.d?(row.y-p.h1)/p.e:-(row.y-p.h0)/(1-p.e)),1];
  if(diff.some((x,i)=>Math.abs(x-expected[i])>1e-9))throw Error("deletion");
 }
 return "4 decoder/deletion/bound checks passed";
}
if(process.argv.includes('--test')) console.log(test());
else fs.writeFileSync('reuse-results.json',JSON.stringify(run(),null,2)+'\n');
