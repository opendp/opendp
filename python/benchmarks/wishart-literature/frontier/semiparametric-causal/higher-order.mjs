// Split-product higher-order AIPW correction, ideal Gaussian research.
import fs from 'node:fs';
let seed=930721;
function u(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed+.5)/4294967296;}
function norm(){return Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());}
const clip=(x,l,h)=>Math.max(l,Math.min(h,x)), theta=.2, P=12, delta=.2;
const phi=x=>[1,...Array.from({length:P-1},(_,i)=>Math.SQRT2*Math.cos(2*Math.PI*(i+1)*x))];
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
function truth(x,overlap,complex){
 const c=j=>Math.cos(2*Math.PI*j*x);
 const e=.5+(.5-overlap)*(complex?.6*c(1)+.4*c(5):c(1)),h0=.35+.12*c(1)+.08*c(complex?6:2);
 return {e,h0,h1:h0+theta+.08*c(2)};
}
function rows(n,overlap,complex){
 return Array.from({length:n},(_,i)=>{const x=u(),t=truth(x,overlap,complex),d=+(u()<t.e),y=(d?t.h1:t.h0)+.1*(u()<.5?-1:1);if(y<0||y>1)throw Error('domain');return {i,x,t,d,y,v:phi(x)};});
}
function train(data,p,rho,nref,z){
 const a=Array.from({length:2},()=>Array.from({length:2},()=>Array(p).fill(0)));
 for(const r of data)for(let j=0;j<p;j++){a[r.d][0][j]+=r.v[j];a[r.d][1][j]+=(2*r.y-1)*r.v[j];}
 const sd=rho===Infinity?0:Math.sqrt((2*p-1)/rho);
 return a.map((d,i)=>d.map((v,k)=>v.map((x,j)=>(x+sd*z[i][k][j])/nref)));
}
function predict(a,v){
 const x=v.slice(0,a[0][0].length),q0=Math.max(.02,dot(a[0][0],x)),q1=Math.max(.02,dot(a[1][0],x));
 return {e:clip(q1/(q0+q1),delta,1-delta),h0:clip(.5+.5*dot(a[0][1],x)/q0,0,1),h1:clip(.5+.5*dot(a[1][1],x)/q1,0,1)};
}
function residual(p,d,y){
 const a=d-p.e,b=d?(y-p.h1)/(p.e*p.e):(y-p.h0)/((1-p.e)**2);
 const w=p.h1-p.h0+(d?(y-p.h1)/p.e:-(y-p.h0)/(1-p.e));
 return {a,b,w};
}
function evalMoments(data,pilot){
 let W=0;const A=Array(P).fill(0),B=Array(P).fill(0);
 for(const r of data){
  const p=predict(pilot,r.v),{a,b,w}=residual(p,r.d,r.y);
  if(Math.abs(a)>1-delta+1e-10||Math.abs(b)>1/delta**2+1e-10||Math.abs(w)>1/delta+1e-10)throw Error('sensitivity bound');
  W+=w;for(let j=0;j<P;j++){if(r.i%2===0)A[j]+=a*r.v[j];else B[j]+=b*r.v[j];}
 }return {W,A,B};
}
const grid=Array.from({length:256},(_,i)=>{const x=(i+.5)/256;return {x,v:phi(x)};});
function diagnostic(pilot,overlap,complex,k){
 let bias=0,full=0;const A=Array(k).fill(0),B=Array(k).fill(0);
 for(const {x,v} of grid){
  const t=truth(x,overlap,complex),p=predict(pilot,v),a=t.e-p.e;
  const b=t.e*(t.h1-p.h1)/p.e**2+(1-t.e)*(t.h0-p.h0)/(1-p.e)**2;
  bias+=a*((t.h1-p.h1)/p.e+(t.h0-p.h0)/(1-p.e))/grid.length;
  full+=a*b/grid.length;
  for(let j=0;j<k;j++){A[j]+=a*v[j]/grid.length;B[j]+=b*v[j]/grid.length;}
 }return {bias,full,projected:dot(A,B)};
}
function evaluate(m,k,rho,eta,z,nref){
 // Public evaluation reference nref, halves each nref/2. These fixed
 // denominators are valid add/remove postprocessing but the unbiased
 // interpretation is only at the fixed-size sampling design.
 const rs=rho===Infinity?Infinity:rho*(1-eta),rc=rho===Infinity?Infinity:rho*eta;
 const W=(m.W+z[0]/delta/Math.sqrt(2*rs))/nref;
 if(eta===0)return {W,correction:0};
 const A=m.A.slice(0,k).map((x,j)=>(x+z[1][j]*(1-delta)*Math.sqrt((2*k-1)/(2*rc)))/(nref/2));
 const B=m.B.slice(0,k).map((x,j)=>(x+z[2][j]/delta**2*Math.sqrt((2*k-1)/(2*rc)))/(nref/2));
 return {W,correction:dot(A,B)};
}
function run(n,reps=80){
 seed=930721+n;const results=[];
 for(const overlap of [.25,.4])for(const complex of [false,true])for(const rho of [.25,2]){
  const acc=new Map();
  for(let i=0;i<reps;i++){
   const data=rows(n,overlap,complex),training=data.slice(0,n/2),ev=data.slice(n/2),nref=n/2;
   const zn=Array.from({length:2},()=>Array.from({length:2},()=>Array.from({length:P},norm))),z=[norm(),Array.from({length:P},norm),Array.from({length:P},norm)];
   for(const p of [3,8])for(const method of ['private','nonprivate']){
    const rr=method==='private'?rho:Infinity,f=train(training,p,rr,n/2,zn),m=evalMoments(ev,f);
    for(const [k,eta] of [[0,0],[4,.5],[12,.5]]){
     const v=evaluate(m,k,rr,eta,z,nref),d=diagnostic(f,overlap,complex,k),e=v.W-v.correction-theta,key=[p,method,k].join(':'),a=acc.get(key)||Array(8).fill(0);
     a[0]+=e;a[1]+=e*e;a[2]+=Math.abs(d.bias);a[3]+=Math.abs(d.bias-d.projected);a[4]+=Math.abs(d.bias-d.full);a[5]+=v.correction*v.correction;a[6]+=d.projected*d.projected;a[7]+=(v.correction-d.projected)**2;acc.set(key,a);
    }
   }
  }
  for(const [key,a] of acc){const [p,method,k]=key.split(':');const b=a.map(x=>x/reps);results.push({n,overlap,complex,rho,p:+p,method,k:+k,bias:b[0],mse:b[1],absFirstBias:b[2],absRemainingBias:b[3],absFullRemainingBias:b[4],correctionSecondMoment:b[5],projectedSecondMoment:b[6],correctionError:b[7]});}
 }return {seed:930721+n,reps,results};
}
function test(){
 for(const d of [0,1])for(const y of [0,1])for(const e of [delta,.5,1-delta]){
  const a=residual({e,h0:.3,h1:.6},d,y);
  if(Math.abs(a.a)>1-delta+1e-12||Math.abs(a.b)>1/delta**2+1e-12)throw Error('bounds');
 }
 const p={e:.4,h0:.3,h1:.6},t={e:.6,h0:.2,h1:.7},a=t.e-p.e;
 const b=t.e*(t.h1-p.h1)/p.e**2+(1-t.e)*(t.h0-p.h0)/(1-p.e)**2;
 const B=a*((t.h1-p.h1)/p.e+(t.h0-p.h0)/(1-p.e));
 if(Math.abs(B-a*b-a*a*((t.h0-p.h0)/(1-p.e)**2-(t.h1-p.h1)/p.e**2))>1e-12)throw Error('cubic identity');
 const f=rows(100,.25,true),z=Array.from({length:2},()=>Array.from({length:2},()=>Array(P).fill(0))),p0=train(f.slice(0,50),3,Infinity,50,z);
 const ev=f.slice(50),m=evalMoments(ev,p0),m2=evalMoments(ev.slice(1),p0),r=ev[0],v=residual(predict(p0,r.v),r.d,r.y);
 if(Math.abs(m.W-m2.W-v.w)>1e-10||m.A.some((x,j)=>Math.abs(x-m2.A[j]-(r.i%2===0?v.a*r.v[j]:0))>1e-10)||m.B.some((x,j)=>Math.abs(x-m2.B[j]-(r.i%2===1?v.b*r.v[j]:0))>1e-10))throw Error('stable deletion');
 return 'cubic identity, sensitivity and stable deletion checks passed';
}
if(process.argv.includes('--test'))console.log(test());
else {const n=Number(process.argv[2]||1024);if(![1024,8192].includes(n))throw Error('choose 1024 or 8192');fs.writeFileSync('higher-order-'+n+'.json',JSON.stringify(run(n,n===8192?40:80),null,2)+'\n');}
