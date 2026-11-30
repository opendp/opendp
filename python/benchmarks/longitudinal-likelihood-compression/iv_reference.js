// node iv_reference.js [reps]; ideal Gaussian IV diagnostics
function run(reps=100){
const ar=(n,f)=>Array.from({length:n},(_,i)=>f(i)),mat=(n,m,f)=>ar(n,i=>ar(m,j=>f(i,j))),dot=(x,y)=>x.reduce((s,a,i)=>s+a*y[i],0),mv=(A,x)=>A.map(r=>dot(r,x)),tr=A=>A[0].map((_,j)=>A.map(r=>r[j])),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),I=n=>mat(n,n,(i,j)=>+(i===j)),clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),add=(a,b)=>a.map((x,i)=>x+b[i]),mul=(a,k)=>a.map(x=>x*k),rt=Math.sqrt(3);
function eig(A){let n=A.length,B=A.map(r=>r.slice()),V=I(n);for(let t=0;t<80;t++){let p=0,q=1;for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)if(Math.abs(B[i][j])>Math.abs(B[p][q])){p=i;q=j;}if(Math.abs(B[p][q])<1e-12)break;let phi=.5*Math.atan2(2*B[p][q],B[q][q]-B[p][p]),c=Math.cos(phi),s=Math.sin(phi),R=I(n);R[p][p]=R[q][q]=c;R[p][q]=s;R[q][p]=-s;B=mm(mm(tr(R),B),R);V=mm(V,R);}return [ar(n,i=>B[i][i]),V];}
function rng(seed){let x=seed>>>0;return()=>{x=(x+0x6D2B79F5)>>>0;let t=x;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};}
let u=rng(88114),v=rng(88115);const sign=()=>u()<.5?-1:1,gauss=()=>Math.sqrt(-2*Math.log(Math.max(1e-15,v())))*Math.cos(2*Math.PI*v());
const Y=1.5, q1=[1,0,0],q2=[0,.4/Math.hypot(.4,.15),.15/Math.hypot(.4,.15)],q3=[0,-q2[2],q2[1]],Q=[q1,q2],cap=2;
function person(k,T,angle,beta){const slope=add(mul(q1,.3*k*Math.cos(angle)),mul(q3,.3*k*Math.sin(angle)));let intercept=T>1?.15*sign():0;let rows=ar(T,()=>{let z=ar(3,sign),e=sign(),w=.4*z[1]+.15*z[2],x=dot(slope,z)+.3*w+.18*e;return [...mul(z,1/rt),x,w,(beta*x-.6*w+.25*e+intercept)/Y];});if(T>1){let mu=ar(6,j=>rows.reduce((s,r)=>s+r[j],0)/T);rows=rows.map(r=>r.map((x,j)=>x-mu[j]));}return rows;}
function solve(A,b,f){let [d,V]=eig(mm(tr(A),A)),rhs=mv(tr(V),mv(tr(A),b));return mul(mv(V,rhs.map((x,i)=>{let s=Math.sqrt(Math.max(0,d[i]));return s>1e-12?x/(s*Math.max(s,f)):0;})),Y).map(x=>clamp(x,-cap,cap));}
function source(G,A,b,sd){let [d,V]=eig(G),floor=Math.max(1e-12,sd*Math.min(Math.sqrt(6)+Math.sqrt(-2*Math.log(.05)),Math.sqrt(4*Math.log(3/.05)))),W=tr(V).map((r,i)=>r.map(x=>x/Math.sqrt(Math.max(d[i],floor))));return solve(mm(W,A),mv(W,b),Math.max(1e-12,sd/Math.sqrt(floor)));}
const names=["source","full_cross_harmonized","projected_harmonized","full_cross_project_decode","source_noiseless","full_cross_noiseless","projected_noiseless","scalar_ref"];
let results=[],checks={equiv:0,cap:0},timing={accum_ms:0,source_ms:0,full_ms:0,project_ms:0};const now=()=>Date.now();
for(let T of [1,4])for(let k of [.8,.08])for(let deg of [0,60,90])for(let n of [128,1024])for(let rho of [.5,4]){
 let loss=ar(names.length,()=>0),pred=ar(names.length,()=>0),d1=0,d2=0,df=0,df2=0;
 for(let rep=0;rep<reps;rep++){let beta=rep%2?.7:-.7,G=mat(3,3,()=>0),A=mat(3,2,()=>0),b=ar(3,()=>0),angle=deg*Math.PI/180,t=now();
 for(let i=0;i<n;i++)for(let row of person(k,T,angle,beta)){let z=row.slice(0,3),x=row.slice(3,5),y=row[5];for(let j=0;j<3;j++){b[j]+=z[j]*y/T;for(let l=0;l<3;l++)G[j][l]+=z[j]*z[l]/T;for(let l=0;l<2;l++)A[j][l]+=z[j]*x[l]/T;}}
 timing.accum_ms+=now()-t;
 let sd=Math.sqrt(3/(2*rho)),td=Math.sqrt(2/(2*rho)),f=2*sd,Gn=G.map(r=>r.slice()),An=A.map(r=>r.slice()),bn=b.slice(),Ac=A.map(r=>r.slice()),bc=b.slice();for(let i=0;i<3;i++){for(let j=i;j<3;j++){let g=sd*gauss()/(i===j?1:Math.sqrt(2));Gn[i][j]+=g;if(i!==j)Gn[j][i]+=g;}for(let j=0;j<2;j++){let g=gauss();An[i][j]+=sd*g;Ac[i][j]+=td*g;}let g=gauss();bn[i]+=sd*g;bc[i]+=td*g;}
 let Ap=mm(Q,Ac),bp=mv(Q,bc);t=now();let e0=source(Gn,An,bn,sd);timing.source_ms+=now()-t;t=now();let e1=solve(Ac,bc,f);timing.full_ms+=now()-t;t=now();let e2=solve(Ap,bp,f);timing.project_ms+=now()-t;let e3=solve(mm(Q,Ac),mv(Q,bc),f);checks.equiv=Math.max(checks.equiv,Math.abs(e2[0]-e3[0]));
 let est=[e0,e1,e2,e3,source(G,A,b,0),solve(A,b,1e-10),solve(mm(Q,A),mv(Q,b),1e-10),[clamp(Y*bp[0]/Math.max(f,Ap[0][0]),-cap,cap),0]];
 // Structural prediction error for a fresh visit, excludes outcome noise. Within target has same slope estimand.
 let slope=add(mul(q1,.3*k*Math.cos(angle)),mul(q3,.3*k*Math.sin(angle))),wx=[0,.4,.15],ax=add(slope,mul(wx,.3));
 let ls=est.map(x=>(x[0]-beta)**2);for(let j=0;j<est.length;j++){loss[j]+=ls[j]/reps;let a=est[j][0]-beta,b=est[j][1]+.6;pred[j]+=(dot(add(mul(ax,a),mul(wx,b)),add(mul(ax,a),mul(wx,b)))+(.18*a)**2)/reps;}
 let d=ls[2]-ls[1],df0=ls[1]-ls[0];d1+=d;d2+=d*d;df+=df0;df2+=df0*df0;
 }
 results.push({T,k,deg,n,rho,loss,pred,projectMinusFull:d1/reps,projectSE:Math.sqrt(Math.max(0,(d2-d1*d1/reps)/(reps*(reps-1)))),fullMinusSource:df/reps,fullSE:Math.sqrt(Math.max(0,(df2-df*df/reps)/(reps*(reps-1))))});
}
return {reps,names,checks,timing,results};
}
console.log(JSON.stringify(run(Number(process.argv[2]||60)),null,2));
