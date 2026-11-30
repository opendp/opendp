// node iv_target.js [reps]
function run(reps=120){
const ar=(n,f)=>Array.from({length:n},(_,i)=>f(i)),mat=(n,m,f)=>ar(n,i=>ar(m,j=>f(i,j))),dot=(x,y)=>x.reduce((s,a,i)=>s+a*y[i],0),mv=(A,x)=>A.map(r=>dot(r,x)),tr=A=>A[0].map((_,j)=>A.map(r=>r[j])),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),I=n=>mat(n,n,(i,j)=>+(i===j)),clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function eig(A){let n=A.length,B=A.map(r=>r.slice()),V=I(n);for(let t=0;t<80;t++){let p=0,q=1;for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)if(Math.abs(B[i][j])>Math.abs(B[p][q])){p=i;q=j;}if(Math.abs(B[p][q])<1e-12)break;let phi=.5*Math.atan2(2*B[p][q],B[q][q]-B[p][p]),c=Math.cos(phi),s=Math.sin(phi),R=I(n);R[p][p]=R[q][q]=c;R[p][q]=s;R[q][p]=-s;B=mm(mm(tr(R),B),R);V=mm(V,R);}return [ar(n,i=>B[i][i]),V];}
function rng(seed){let x=seed>>>0;return()=>{x=(x+0x6D2B79F5)>>>0;let t=x;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};}
let u=rng(70311),v=rng(70312);const sign=()=>u()<.5?-1:1,gauss=()=>Math.sqrt(-2*Math.log(Math.max(1e-15,v())))*Math.cos(2*Math.PI*v());
function draw(k,T){let rows=ar(T,()=>{let a=sign(),b=sign(),c=sign(),e=sign(),x=.3*(k*a+.5*b+.6*e),w=.4*b+.15*c;return [a/Math.sqrt(3),b/Math.sqrt(3),c/Math.sqrt(3),x,w,(.7*x-.6*w+.25*e)/1.25];});if(T>1){let mu=ar(6,j=>rows.reduce((s,r)=>s+r[j],0)/T);rows=rows.map(r=>r.map((x,j)=>x-mu[j]));}return rows;}
const beta=.7,cap=2;function target(a,b,sd){return clamp(1.25*b/Math.max(sd,a),-cap,cap);}
function full(G,A,b,sd){let [d,V]=eig(G),floor=sd*Math.min(Math.sqrt(6)+Math.sqrt(-2*Math.log(.05)),Math.sqrt(4*Math.log(3/.05))),W=tr(V).map((r,i)=>r.map(x=>x/Math.sqrt(Math.max(d[i],floor)))),X=mm(W,A),y=mv(W,b);let [s,Q]=eig(mm(tr(X),X));let rhs=mv(tr(Q),mv(tr(X),y));let f=sd/Math.sqrt(floor);return clamp(1.25*mv(Q,rhs.map((x,i)=>x/(Math.sqrt(Math.max(1e-20,s[i]))*Math.max(Math.sqrt(Math.max(1e-20,s[i])),f))))[0],-cap,cap);}
let results=[];for(let T of [1,4])for(let k of [.8,.08])for(let n of [128,1024])for(let rho of [.5,4]){let loss=ar(4,()=>0),ds=0,ds2=0,weak=0,counts=0;for(let rep=0;rep<reps;rep++){let G=mat(3,3,()=>0),A=mat(3,2,()=>0),b=ar(3,()=>0);for(let i=0;i<n;i++){for(let row of draw(k,T)){let z=row.slice(0,3),x=row.slice(3,5),y=row[5];for(let j=0;j<3;j++){b[j]+=z[j]*y/T;for(let l=0;l<3;l++)G[j][l]+=z[j]*z[l]/T;for(let l=0;l<2;l++)A[j][l]+=z[j]*x[l]/T;}}}
let sd=Math.sqrt(3/(2*rho)),td=Math.sqrt(2/(2*rho)),Gn=G.map(r=>r.slice()),An=A.map(r=>r.slice()),bn=b.slice();for(let i=0;i<3;i++){for(let j=i;j<3;j++){let g=sd*gauss()/(i===j?1:Math.sqrt(2));Gn[i][j]+=g;if(i!==j)Gn[j][i]+=g;}for(let j=0;j<2;j++)An[i][j]+=sd*gauss();bn[i]+=sd*gauss();}
let directA=A[0][0]+td*(An[0][0]-A[0][0])/sd,directB=b[0]+td*(bn[0]-b[0])/sd;
let est=[full(Gn,An,bn,sd),target(An[0][0],bn[0],sd),target(directA,directB,td),target(A[0][0],b[0],1e-12)];let ls=est.map(x=>(x-beta)**2);for(let j=0;j<4;j++)loss[j]+=ls[j]/reps;let d=ls[2]-ls[0];ds+=d;ds2+=d*d;weak+=directA<=td;counts++;}
results.push({T,k,n,rho,loss,paired:ds/reps,se:Math.sqrt(Math.max(0,(ds2-ds*ds/reps)/(reps*(reps-1)))),floor:weak/counts});}
return {reps,results};}
console.log(JSON.stringify(run(Number(process.argv[2]||80)),null,2));
