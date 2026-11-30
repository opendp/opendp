// Research-only, ideal Gaussian diagnostics. Run: node check_walsh.js
function benchmark(){
 let state=291134; function u(){state=(Math.imul(state,1664525)+1013904223)>>>0;return (state+0.5)/4294967296} function normal(){return Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u())}
 const p=6,d=p+1, pairs=[];for(let i=0;i<d;i++)for(let j=i+1;j<d;j++)pairs.push([i,j]);
 const selected=[[],...pairs], full=[[],...Array.from({length:d},(_,i)=>[i]),...pairs];
 const riskW=selected.map(s=>s.length===0?p*.01:s[1]===p?1:.02);
 const marginalW=full.map(s=>s.length===0?pairs.length/4:s.length===1?(d-1)/4:1/4);
 const vars=(w,rho)=>{let a=w.reduce((s,x)=>s+Math.sqrt(x),0);return w.map(x=>a/(2*rho*Math.sqrt(x)))};
 function solve(G,h,floor){ // symmetric Jacobi diagonalization and spectral floor
  let A=G.map(x=>x.slice()),V=Array.from({length:p},(_,i)=>Array.from({length:p},(_,j)=>+(i===j)));
  for(let it=0;it<200;it++){let i=0,j=1;for(let a=0;a<p;a++)for(let b=a+1;b<p;b++)if(Math.abs(A[a][b])>Math.abs(A[i][j])){i=a;j=b} if(Math.abs(A[i][j])<1e-9)break;
   let t=.5*Math.atan2(2*A[i][j],A[j][j]-A[i][i]),c=Math.cos(t),s=Math.sin(t),aa=A[i][i],bb=A[j][j],ab=A[i][j];
   for(let k=0;k<p;k++)if(k!==i&&k!==j){let x=A[k][i],y=A[k][j];A[k][i]=A[i][k]=c*x-s*y;A[k][j]=A[j][k]=s*x+c*y}
   A[i][i]=c*c*aa-2*c*s*ab+s*s*bb;A[j][j]=s*s*aa+2*c*s*ab+c*c*bb;A[i][j]=A[j][i]=0;
   for(let k=0;k<p;k++){let x=V[k][i],y=V[k][j];V[k][i]=c*x-s*y;V[k][j]=s*x+c*y}
  }
  let b=Array(p).fill(0);for(let k=0;k<p;k++){let z=V.reduce((sum,row,i)=>sum+row[k]*h[i],0)/Math.max(A[k][k],floor);for(let i=0;i<p;i++)b[i]+=z*V[i][k]}return b
 }
 function fit(q){let G=Array.from({length:p},(_,i)=>Array.from({length:p},(_,j)=>i===j?q[0]:0)),h=Array(p).fill(0);pairs.forEach(([i,j],k)=>{if(j===p)h[i]=q[k+1];else G[i][j]=G[j][i]=q[k+1]});return solve(G,h,.2*Math.max(q[0],1))}
 const names=["clean","walsh","marginal","gram","target"];
 const results=[];
 for(let n of [100,500,2000])for(let rho of [.1,1,10]){
  let vv=[null,Array(selected.length).fill(selected.length/(2*rho)),vars(marginalW,rho).filter((_,i)=>i===0||i>d),selected.map((_,i)=>i===0?d/(2*rho):d*d/(4*rho)),vars(riskW,rho)];
  for(let i of [1,2,4]){let v=i===2?vars(marginalW,rho):vv[i];if(Math.abs(v.reduce((s,x)=>s+1/x,0)-2*rho)>1e-10)throw Error("privacy constraint")}
  let all=names.map(()=>[]);for(let rep=0;rep<240;rep++){let beta=Array.from({length:p},()=>u()<.5?-.1:.1),q=[n,...pairs.map(()=>0)];for(let k=0;k<n;k++){let z=Array.from({length:p},()=>u()<.5?-1:1),mu=z.reduce((s,x,i)=>s+x*beta[i],0);z.push(u()<(1+mu)/2?1:-1);pairs.forEach(([i,j],k)=>q[k+1]+=z[i]*z[j])}
   let g=q.map(()=>normal());for(let a=0;a<names.length;a++){let noisy=a===0?q:q.map((x,i)=>x+Math.sqrt(vv[a][i])*g[i]);let b=fit(noisy);all[a].push(b.reduce((s,x,i)=>s+(x-beta[i])**2,0))}
  }
  let mean=x=>x.reduce((s,t)=>s+t,0)/x.length, diff=all[4].map((x,i)=>x-all[1][i]),md=mean(diff),se=Math.sqrt(mean(diff.map(x=>(x-md)**2))/(diff.length-1)); results.push({n,rho,mse:all.map(mean),targetMinusWalsh:md,pairedSE:se,localNoiseRisk:vv.slice(1).map(v=>v.reduce((s,x,i)=>s+x*riskW[i],0)/n**2)});
 }
 // exact pointwise identities for Walsh and monomial/Chebyshev.
 for(let a of [-1,1])for(let b of [-1,1])if(Math.abs(1+a+b-a*b)!==2)throw Error("obstruction");
 for(let k=0;k<100;k++){let x=2*u()-1;if(Math.abs(x*x-(1+(2*x*x-1))/2)>1e-15)throw Error("Chebyshev")}
 return {names,results};
}
console.log(JSON.stringify(benchmark(), null, 2));
