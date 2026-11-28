// Continuous-covariate private DML research. node series.mjs [--test]
import fs from 'node:fs';
let seed=591702;
function u(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed+.5)/4294967296;}
function normal(){return Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());}
const clip=(v,l,h)=>Math.max(l,Math.min(h,v)), theta=.2, frac=.65, P=20;
function truth(x,overlap,complex){
 const c=j=>Math.cos(2*Math.PI*j*x);
 const e=.5+(.5-overlap)*(complex?.65*c(1)+.35*c(6):c(1));
 const h0=.35+.10*c(1)+.06*c(complex?7:2),h1=h0+theta+.08*c(2);
 return {e,h0,h1};
}
function feature(x){return [1,...Array.from({length:P-1},(_,i)=>Math.SQRT2*Math.cos(2*Math.PI*(i+1)*x))];}
function sampleX(){while(true){const x=u();if(1.3*u()<=1+.3*Math.cos(2*Math.PI*x))return x;}}
function dataset(n,overlap,complex){
 return Array.from({length:n},(_,id)=>{
  const x=sampleX(),t=truth(x,overlap,complex),d=+(u()<t.e),y=(d?t.h1:t.h0)+.1*(u()<.5?-1:1);
  if(y<0||y>1)throw Error('outcome domain');
  return {f:id%2,d,y,t,phi:feature(x)};
 });
}
function sums(rows){
 const a=Array.from({length:2},()=>Array.from({length:2},()=>Array.from({length:2},()=>Array(P).fill(0))));
 for(const r of rows)for(let j=0;j<P;j++){a[r.f][r.d][0][j]+=r.phi[j];a[r.f][r.d][1][j]+=(2*r.y-1)*r.phi[j];}
 return a;
}
function fit(a,z,p,rho,nref){
 // One row affects one fold and arm. (phi,(2Y-1)phi)
 // squared norm <= 2*(2p-1), attained at x=0, Y endpoint.
 const sd=rho===Infinity?0:Math.sqrt((2*p-1)/rho);
 return a.map((f,i)=>{
  const q=f.map((d,k)=>d.map((v,l)=>v.slice(0,p).map((x,j)=>x+sd*z[i][k][l][j])));
  const n=Math.max(.05*nref,q[0][0][0]+q[1][0][0]);
  return q.map(d=>d.map(v=>v.map(x=>x/n)));
 });
}
function dot(x,y){let a=0;for(let j=0;j<x.length;j++)a+=x[j]*y[j];return a;}
function predict(f,phi,delta){
 // Public denominator floor is below the true arm-density bound
 // .7*.03 in every simulation. Unknown density is fitted, not given.
 const q0=Math.max(.01,dot(f[0][0],phi)),q1=Math.max(.01,dot(f[1][0],phi));
 return {e:clip(q1/(q0+q1),delta,1-delta),h0:clip(.5+.5*dot(f[0][1],phi)/q0,0,1),h1:clip(.5+.5*dot(f[1][1],phi)/q1,0,1)};
}
function score(p,d,y){return p.h1-p.h0+(d?(y-p.h1)/p.e:-(y-p.h0)/(1-p.e));}
function moments(rows,f,delta,oracle=false){
 const R=1/delta;let S=0,Q=0;
 for(const r of rows){const p=oracle?{...r.t,e:clip(r.t.e,delta,1-delta)}:predict(f[1-r.f],r.phi,delta);
  const z=score(p,r.d,r.y)/R;if(Math.abs(z)>1+1e-12)throw Error('score bound');
  S+=z;Q+=z*z-1;
 }return [rows.length,S,Q];
}
const grid=Array.from({length:256},(_,i)=>{const x=(i+.5)/256;return {x,phi:feature(x),weight:(1+.3*Math.cos(2*Math.PI*x))/256};});
function biasDiag(f,delta,overlap,complex){
 let a=0,b=0,c=0,B=0;
 for(let j=0;j<2;j++)for(const {x,phi,weight} of grid){const t=truth(x,overlap,complex),p=predict(f[j],phi,delta),w=weight/2;
  a+=w*(p.e-t.e)**2;b+=w*(p.h0-t.h0)**2;c+=w*(p.h1-t.h1)**2;
  B+=w*(p.e-t.e)*((p.h1-t.h1)/p.e+(p.h0-t.h0)/(1-p.e));
 }return [Math.sqrt(a),Math.sqrt(b)+Math.sqrt(c),B];
}
function interval(m,delta,rho,z,nref){
 const R=1/delta,a=.4*rho,b=1.6*rho;
 const N=m[0]+z[0]/Math.sqrt(a),S=m[1]+z[1]/Math.sqrt(b),Q=m[2]+z[2]/Math.sqrt(b);
 const den=Math.max(.1*nref,N),est=R*S/den;
 const V=R*R*Math.max(0,(Q+N)/den-(S/den)**2);
 const naive=V/den,priv=(R*R/b+est*est/a)/(den*den);
 return {est,half:1.95996398454*Math.sqrt(naive+priv),naive:1.95996398454*Math.sqrt(naive),guard:N<.1*nref};
}
function run(n, reps=n===8192?20:40){
 const results=[];
 seed=591702+n;
 for(const overlap of [.03,.25])for(const complex of [false,true])for(const regime of ['fixed','root-n']){
  const rho=regime==='fixed'?.25:20/n,acc=new Map();
  for(let i=0;i<reps;i++){
   const rows=dataset(n,overlap,complex),a=sums(rows),z=a.map(f=>f.map(d=>d.map(v=>v.map(()=>normal())))),zs=[normal(),normal(),normal()];
   for(const p of [3,8,20])for(const method of ['private','nonprivate']){
    const f=fit(a,z,p,method==='private'?rho*frac:Infinity,n);
    for(const delta of [.05,.2]){
     const v=interval(moments(rows,f,delta),delta,method==='private'?rho*(1-frac):Infinity,zs,n);
     const diag=biasDiag(f,delta,overlap,complex);
     const key=[p,method,delta].join(':'),s=acc.get(key)||Array(9).fill(0),err=v.est-theta;
     s[0]+=err;s[1]+=err*err;s[2]+=+(Math.abs(err)<=v.half);s[3]+=+(Math.abs(err)<=v.naive);s[4]+=2*v.half;s[5]+=+v.guard;s[6]+=diag[0];s[7]+=diag[1];s[8]+=Math.abs(diag[2]);acc.set(key,s);
    }
   }
   for(const delta of [.05,.2]){
    const v=interval(moments(rows,null,delta,true),delta,rho,zs,n),key=[0,'oracle',delta].join(':'),s=acc.get(key)||Array(9).fill(0),err=v.est-theta;
    s[0]+=err;s[1]+=err*err;s[2]+=+(Math.abs(err)<=v.half);s[3]+=+(Math.abs(err)<=v.naive);s[4]+=2*v.half;s[5]+=+v.guard;acc.set(key,s);
   }
  }
  for(const [key,s] of acc){const [p,method,delta]=key.split(':');const a=s.map(x=>x/reps);results.push({n,overlap,complex,regime,rho,p:+p,method,delta:+delta,bias:a[0],mse:a[1],coverage:a[2],naiveCoverage:a[3],width:a[4],guard:a[5],propL2:a[6],outcomeL2sum:a[7],absPopulationBias:a[8]});}
 }
 return {seed:591702+n,reps,results};
}
function test(){
 for(const p of [3,8,20])for(let i=0;i<100;i++){
  const phi=feature(u()).slice(0,p),y=u(),sq=phi.reduce((s,x)=>s+x*x,0)*(1+(2*y-1)**2);
  if(sq>2*(2*p-1)+1e-10)throw Error('basis bound');
 }
 const rows=dataset(200,.03,true),a=sums(rows),z=a.map(f=>f.map(d=>d.map(v=>v.map(()=>0)))),f=fit(a,z,8,1,200);
 for(const d of [.05,.2]){const m=moments(rows,f,d);if(m[0]!==200||m[2]>1e-10||m[2]<-200-1e-10)throw Error('score moments');}
 // Stable deletion: one row's exact change occupies only its own fold and arm.
 const r=rows[0],b=sums(rows.slice(1));
 for(let i=0;i<2;i++)for(let k=0;k<2;k++)for(let l=0;l<2;l++)for(let j=0;j<P;j++){
  const expected=i===r.f&&k===r.d?r.phi[j]*(l===0?1:2*r.y-1):0;
  if(Math.abs(a[i][k][l][j]-b[i][k][l][j]-expected)>1e-9)throw Error('stable deletion');
 }
 return 'basis sensitivity, score moment and stable deletion checks passed';
}
if(process.argv.includes('--test'))console.log(test());
else {
 const n=Number(process.argv[2]||512);
 if(![512,2048,8192].includes(n))throw Error('choose n=512,2048,8192');
 fs.writeFileSync('series-results-'+n+'.json',JSON.stringify(run(n),null,2)+'\n');
}

