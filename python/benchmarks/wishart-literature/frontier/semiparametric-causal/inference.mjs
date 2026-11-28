// Ideal Gaussian inference research. Run node inference.mjs [--test].
import fs from 'node:fs';
let seed=728105;
function u(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return (seed+.5)/4294967296;}
function normal(){return Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());}
const clip=(x,l,h)=>Math.max(l,Math.min(h,x)), theta=.2, G=4, gamma=.01, alpha=.04, frac=.65, delta=.15;
const bets=[.003,.01,.03,.08,.2,.45,.75];
function truth(j,overlap){const x=2*j/(G-1)-1,h0=.35+.12*x;return {e:.5+(.5-overlap)*x,h0,h1:h0+theta+.08*x};}
function raw(n,overlap){
 const a=Array.from({length:2},()=>Array.from({length:G},()=>Array.from({length:2},()=>[0,0,0])));
 for(let i=0;i<n;i++){const j=Math.floor(u()*G),t=truth(j,overlap),d=+(u()<t.e),y=(d?t.h1:t.h0)+.1*(u()<.5?-1:1),v=2*y-1;
  const b=a[i%2][j][d];b[0]++;b[1]+=v;b[2]+=v*v-1;
 }return a;
}
function noise(a,rho,z){return a.map((f,i)=>f.map((g,j)=>g.map((d,k)=>d.map((x,l)=>x+z[i][j][k][l]/Math.sqrt(rho)))));}
function interval(n,s,t,log){ // centered outcome ratio and Hoeffding, conditional on arm count
 const lo=Math.max(0,n-t),hi=Math.max(0,n+t);
 if(lo<=0)return [0,1];
 const vals=[(s-t)/lo,(s-t)/hi,(s+t)/lo,(s+t)/hi],r=Math.sqrt(log/(2*lo));
 return [clip((1+Math.min(...vals))/2-r,0,1),clip((1+Math.max(...vals))/2+r,0,1)];
}
function propInterval(n0,n1,t,log){
 const l0=Math.max(0,n0-t),l1=Math.max(0,n1-t),h0=Math.max(0,n0+t),h1=Math.max(0,n1+t);
 if(l0+l1<=0)return [0,1];
 const r=Math.sqrt(log/(2*(l0+l1)));
 return [clip(l1/(l1+h0)-r,0,1),clip(h1/(h1+l0)+r,0,1)];
}
function pilot(f,rho){
 // Simultaneous across both folds: 8G Gaussian count/sum coordinates,
 // 6G sampling mean/propensity intervals; half gamma each.
 const t=Math.sqrt(2*Math.log(2*8*G/(gamma/2))/rho),log=Math.log(2*6*G/(gamma/2));
 return f.map(([a,b])=>{const [n0,s0]=a,[n1,s1]=b;
  const e=clip(n1/Math.max(1,n0+n1),delta,1-delta),h0=clip((1+s0/Math.max(1,n0))/2,0,1),h1=clip((1+s1/Math.max(1,n1))/2,0,1);
  return {e,h0,h1,E:propInterval(n0,n1,t,log),H0:interval(n0,s0,t,log),H1:interval(n1,s1,t,log)};
 });
}
function bounds(p,overlap){
 let low=0,high=0,actual=0,ateLo=0,ateHi=0,good=true,lo=Infinity,hi=-Infinity;
 for(let j=0;j<G;j++){const v=p[j],t=truth(j,overlap),{e,h0,h1,E,H0,H1}=v,bs=[];
  for(const x of E)for(const a of H0)for(const b of H1)bs.push((e-x)*((h1-b)/e+(h0-a)/(1-e)));
  low+=Math.min(...bs)/G;high+=Math.max(...bs)/G;actual+=(e-t.e)*((h1-t.h1)/e+(h0-t.h0)/(1-e))/G;
  ateLo+=(H1[0]-H0[1])/G;ateHi+=(H1[1]-H0[0])/G;
  good&&=t.e>=E[0]&&t.e<=E[1]&&t.h0>=H0[0]&&t.h0<=H0[1]&&t.h1>=H1[0]&&t.h1<=H1[1];
  for(const d of [0,1])for(const y of [0,1]){const w=h1-h0+(d?(y-h1)/e:-(y-h0)/(1-e));lo=Math.min(lo,w);hi=Math.max(hi,w);}
 }return {low,high,actual,ateLo,ateHi,good,c:(lo+hi)/2,r:(hi-lo)/2};
}
// Affine normalized pseudo-outcome z=A+B*v, v=2Y-1.
function coeff(p,range,d){const w=d?1/p.e:-1/(1-p.e),h=d?p.h1:p.h0;
 return [(p.h1-p.h0+w*(.5-h)-range.c)/range.r,w/(2*range.r)];
}
// N,S,Q encoded from raw or noisy cell moments; covariance is exact
// under independent cell noise conditional on complement pilot.
function decode(f,p,range,rho){
 const m=[0,0,0],C=Array.from({length:3},()=>[0,0,0]);
 for(let j=0;j<G;j++)for(let d=0;d<2;d++){
  const [A,B]=coeff(p[j],range,d),L=[[1,0,0],[A,B,0],[A*A+B*B-1,2*A*B,B*B]];
  for(let i=0;i<3;i++){for(let k=0;k<3;k++){m[i]+=L[i][k]*f[j][d][k];for(let l=0;l<3;l++)C[i][l]+=L[i][k]*L[l][k]/rho;}}
 }return {m,C};
}
function direct(f,p,range,rho,z){
 const {m}=decode(f,p,range,Infinity),a=.4*rho,b=1.6*rho,sd=[1/Math.sqrt(a),1/Math.sqrt(b),1/Math.sqrt(b)];
 return {m:m.map((v,i)=>v+z[i]*sd[i]),C:sd.map((v,i)=>sd.map((w,j)=>i===j?v*v:0))};
}
function reject(folds,mu,mode,level){
 let sum=0;
 for(const f of folds){const {range,m,C}=f,k=(mu-range.c)/range.r,R=1+Math.abs(k);
  for(const sign of [-1,1])for(const t of bets){
   const lam=t/R,c=(-Math.log1p(-t)-t)/(R*R);
   const bias=mode==='oracle'?sign*range.actual:mode==='naive'?0:sign===1?range.high:-range.low;
   // On a failed certificate event the signed bound may be infeasible.
   // Clamping from below is conservative on the valid event.
   const d=Math.log1p(lam*Math.max(-R,bias/range.r));
   const v=[-sign*lam*k-c*(1+k*k)-d,sign*lam+2*c*k,-c];
   let ex=0;for(let i=0;i<3;i++){ex+=v[i]*m[i];for(let j=0;j<3;j++)ex-=.5*v[i]*C[i][j]*v[j];}
   sum+=Math.exp(Math.min(ex,700));
  }
 }
 return sum>folds.length*2*bets.length/level;
}
function run(){
 const results=[],reps=120,grid=Array.from({length:401},(_,i)=>-1+i/200);
 for(const n of [512,4096,32768])for(const overlap of [.1,.3])for(const rho of [.25,2]){
  const labels=['direct-cert','reuse-cert','direct-oracle','direct-naive','pilot-only'], acc=labels.map(()=>[0,0,0,0]);let cert=0,bb=0,actual=0,bb2=0;
  for(let i=0;i<reps;i++){
   const f=raw(n,overlap),z=f.map(a=>a.map(b=>b.map(c=>c.map(()=>normal())))),zs=f.map(()=>[normal(),normal(),normal()]);
   const nt=noise(f,rho*frac,z),nr=noise(f,rho,z);
   const pd=nt.map((_,j)=>pilot(nt[1-j],rho*frac)),pr=nr.map((_,j)=>pilot(nr[1-j],rho));
   const rd=pd.map(p=>bounds(p,overlap)),rr=pr.map(p=>bounds(p,overlap));
   const directF=f.map((x,j)=>({...direct(x,pd[j],rd[j],rho*(1-frac),zs[j]),range:rd[j]}));
   const reuseF=nr.map((x,j)=>({...decode(x,pr[j],rr[j],rho),range:rr[j]}));
   cert+=+(rd.every(x=>x.good)&&rr.every(x=>x.good));
   bb+=rd.reduce((s,x)=>s+Math.max(Math.abs(x.low),Math.abs(x.high))/2,0);
   bb2+=rr.reduce((s,x)=>s+Math.max(Math.abs(x.low),Math.abs(x.high))/2,0);
   actual+=rd.reduce((s,x)=>s+Math.abs(x.actual)/2,0);
   const methods=[[directF,'cert',alpha],[reuseF,'cert',alpha],[directF,'oracle',.05],[directF,'naive',.05]];
   for(let j=0;j<labels.length;j++){
    const accept=j===4?(mu=>rd.every(x=>mu>=x.ateLo&&mu<=x.ateHi)):(mu=>!reject(methods[j][0],mu,methods[j][1],methods[j][2]));
    const vals=grid.filter(accept),width=vals.length?vals[vals.length-1]-vals[0]:0;
    const a=acc[j];a[0]+=+accept(theta);a[1]+=width;a[2]+=+(vals.length===grid.length);a[3]+=+(vals.length===0);
   }
  }
  labels.forEach((method,j)=>{const a=acc[j];results.push({n,overlap,rho,method,coverage:a[0]/reps,width:a[1]/reps,whole:a[2]/reps,empty:a[3]/reps,certGood:cert/reps,bound:bb/reps,reuseBound:bb2/reps,actualBias:actual/reps});});
 }
 return {seed:728105,reps,results};
}
function test(){
 const f=raw(200,.1),p=pilot(f[0],1),r=bounds(p,.1),{m,C}=decode(f[1],p,r,1);
 let ref=[0,0,0];for(let j=0;j<G;j++)for(let d=0;d<2;d++){const [A,B]=coeff(p[j],r,d),[n,s,q]=f[1][j][d];ref[0]+=n;ref[1]+=A*n+B*s;ref[2]+=(A*A+B*B-1)*n+2*A*B*s+B*B*q;}
 if(m.some((x,i)=>Math.abs(x-ref[i])>1e-10))throw Error('decode');
 if(C.some((x,i)=>x.some((v,j)=>Math.abs(v-C[j][i])>1e-10)))throw Error('covariance');
 for(let i=0;i<1000;i++){const z=2*u()-1;if(z*z+(z*z-1)**2>1+1e-12)throw Error('sensitivity');}
 return 'affine decoder, covariance and augmentation checks passed';
}
export {G, gamma, alpha, theta, raw, noise, pilot, bounds, decode, reject, normal, clip};
import {fileURLToPath} from 'node:url';
if(process.argv[1] && fileURLToPath(import.meta.url)===process.argv[1]){
 if(process.argv.includes('--test'))console.log(test());
 else fs.writeFileSync('inference-results.json',JSON.stringify(run(),null,2)+'\n');
}
