// Numerical diagnostic only. Run node check_phase_identification.js
function check(){
 let seed=291137;const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296}, dot=(x,y)=>x.reduce((s,v,i)=>s+v*y[i],0),norm=x=>Math.sqrt(dot(x,x)),unit=d=>{let x=Array.from({length:d},()=>2*u()-1),r=norm(x);return x.map(v=>v/Math.max(r,1e-30))},sub=(x,y)=>x.map((v,i)=>v-y[i]);
 function evalR(X,P,s){let a=0,b=0;let ar=Array(s.length).fill(0),ai=ar.slice();for(let k=0;k<X.length;k++){let c=P[k]*Math.cos(dot(s,X[k])),d=P[k]*Math.sin(dot(s,X[k]));a+=c;b+=d;for(let j=0;j<s.length;j++){ar[j]+=X[k][j]*c;ai[j]+=X[k][j]*d}}let den=a*a+b*b;return {a,b,den,r:ar.map((v,j)=>(v*a+ai[j]*b)/den),im:ar.map((v,j)=>(ai[j]*a-v*b)/den)}}
 let discrepancy=0,minimumSlack=Infinity,maxAtom=0,minMonotonicSlack=Infinity;
 for(let k=0;k<1000;k++){
  let d=1+k%6,m=3+d+k%13,X=Array.from({length:m},()=>{let r=u();return unit(d).map(v=>r*v)}),P=X.map(()=>u()),total=P.reduce((a,b)=>a+b,0);P=P.map(v=>v/total);
  let s=unit(d).map(v=>v*.75*u()),h=unit(d),R=evalR(X,P,s),w=X.map((x,i)=>P[i]*(Math.cos(dot(s,x))*R.a+Math.sin(dot(s,x))*R.b)/R.den);
  let proj=X.map(x=>dot(x,h)),mu=proj.reduce((v,x,i)=>v+P[i]*x,0),muw=proj.reduce((v,x,i)=>v+w[i]*x,0),vr=proj.reduce((v,x,i)=>v+P[i]*(x-mu)**2,0),vw=proj.reduce((v,x,i)=>v+w[i]*(x-muw)**2,0);
  let pred=vw+dot(h,R.im)**2,eps=1e-5,plus=evalR(X,P,s.map((v,i)=>v+eps*h[i])),minus=evalR(X,P,s.map((v,i)=>v-eps*h[i])),fd=dot(h,sub(plus.im,minus.im))/(2*eps);
  discrepancy=Math.max(discrepancy,Math.abs(fd-pred));minimumSlack=Math.min(minimumSlack,pred-Math.cos(1.5)*vr);
  let t=unit(d).map(v=>v*.75*u()),T=evalR(X,P,t),delta=sub(s,t),pdelta=X.map(x=>dot(x,delta)),md=pdelta.reduce((v,x,i)=>v+P[i]*x,0),vd=pdelta.reduce((v,x,i)=>v+P[i]*(x-md)**2,0);
  minMonotonicSlack=Math.min(minMonotonicSlack,dot(delta,sub(R.im,T.im))-Math.cos(1.5)*vd);
  let x=X[0],q=norm(x)**2,phase=u()*100,prec=Array.from({length:7},()=>u()),p0=u(),p1=u(),atom=prec.reduce((v,p,j)=>v+p*q**j,0)+(Math.cos(phase)**2+Math.sin(phase)**2)*(p0+p1*q),cap=prec.reduce((v,p)=>v+p,0)+p0+p1;maxAtom=Math.max(maxAtom,atom/cap);
 }
 if(discrepancy>1e-7||minimumSlack< -1e-10||minMonotonicSlack< -1e-10||maxAtom>1+1e-10)throw Error("identity or bound failed");
 return {cases:1000,discrepancy,minimumSlack,minMonotonicSlack,maxAtom}
}
console.log(JSON.stringify(check(),null,2));
