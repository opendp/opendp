// Deterministic finite-support mixture diagnostic, floating quadrature and convolution.
function study(){
 const V=[.25,.75,1.5,3],phi=x=>Math.exp(-x*x/2)/Math.sqrt(2*Math.PI);
 function cdfAbs(a){let n=2048,h=a/n,s=phi(0)+phi(a);for(let i=1;i<n;i++)s+=(i%2?4:2)*phi(i*h);return 2*h*s/3}
 const P=V.map(v=>{let a=cdfAbs(Math.sqrt(.5/v)),b=cdfAbs(Math.sqrt(2/v));return [a,b-a,1-b]});
 function solve(A,b){let n=b.length;A=A.map((r,i)=>[...r,b[i]]);for(let j=0;j<n;j++){let p=j;for(let i=j+1;i<n;i++)if(Math.abs(A[i][j])>Math.abs(A[p][j]))p=i;if(Math.abs(A[p][j])<1e-12)return null;[A[p],A[j]]=[A[j],A[p]];let z=A[j][j];for(let k=j;k<=n;k++)A[j][k]/=z;for(let i=0;i<n;i++)if(i!==j){let v=A[i][j];for(let k=j;k<=n;k++)A[i][k]-=v*A[j][k]}}return A.map(r=>r[n])}
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),target=[...V,...V.map(v=>-v)];
 function witness(F){let n=8,eq=[{a:Array.from({length:n},(_,i)=>+(i<4)),b:1},{a:Array.from({length:n},(_,i)=>+(i>=4)),b:1},...F.map(f=>({a:[...f,...f.map(x=>-x)],b:0}))],best=null;
 function rec(start,sel){if(sel.length===n-eq.length){let A=[...eq.map(r=>r.a),...sel.map(i=>Array.from({length:n},(_,j)=>+(i===j)))],x=solve(A,[...eq.map(r=>r.b),...sel.map(()=>0)]);if(!x||x.some(x=>x< -1e-9))return;let gap=dot(target,x);if(!best||gap>best.gap)best={gap,p:x.slice(0,4),q:x.slice(4)};return}for(let i=start;i<=n-(n-eq.length-sel.length);i++)rec(i+1,[...sel,i])}rec(0,[]);
 let law=p=>[0,1,2].map(j=>dot(p,P.map(x=>x[j])));let a=law(best.p),b=law(best.q),mean=x=>x[1]+2*x[2],variance=x=>x[1]+4*x[2]-mean(x)**2;
 return {...best,lawP:a,lawQ:b,lawTV:a.reduce((s,x,i)=>s+Math.abs(x-b[i]),0)/2,means:[mean(a),mean(b)],variances:[variance(a),variance(b)],target:[dot(best.p,V),dot(best.q,V)]}
 }
 let mean=P.map(p=>p[1]+2*p[2]),w1=witness([mean]),w2=witness([P.map(p=>p[0]),P.map(p=>p[1])]);
 if(w2.lawTV>1e-10||Math.abs(w1.means[0]-w1.means[1])>1e-10)throw Error("witness failure");
 // Convolution of finite categorical sums, no DP noise (identical laws remain equal after any common kernel).
 function conv(p,n){let x=[1];for(let k=0;k<n;k++){let y=Array(x.length+2).fill(0);for(let i=0;i<x.length;i++)for(let j=0;j<3;j++)y[i+j]+=x[i]*p[j];x=y}return x}
 const tv=(x,y)=>x.reduce((s,v,i)=>s+Math.abs(v-y[i]),0)/2;
 const sample=[1,8,32,128,512].map(n=>({n,meanMatchedSumTV:tv(conv(w1.lawP,n),conv(w1.lawQ,n)),lawMatchedSumTV:tv(conv(w2.lawP,n),conv(w2.lawQ,n))}));
 return {V,P,meanMatched:w1,lawMatched:w2,sample};
}
console.log(JSON.stringify(study(),null,2));
