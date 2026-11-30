// Finite-support deterministic moment-error experiment; ordinary floating vertex enumeration.
function diagnostic(){
 const V=[.25,.75,1.5,3],K=V.length,features=V.map(v=>[(1-Math.exp(-v))/2,(1-Math.exp(-2*v))/2]);
 function solve(A,b){let n=b.length;A=A.map((a,i)=>[...a,b[i]]);for(let j=0;j<n;j++){let p=j;for(let k=j+1;k<n;k++)if(Math.abs(A[k][j])>Math.abs(A[p][j]))p=k;if(Math.abs(A[p][j])<1e-10)return null;[A[p],A[j]]=[A[j],A[p]];let d=A[j][j];for(let k=j;k<=n;k++)A[j][k]/=d;for(let i=0;i<n;i++)if(i!==j){let a=A[i][j];for(let k=j;k<=n;k++)A[i][k]-=a*A[j][k]}}return A.map(a=>a[n])}
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
 function vertices(eq,ineq,n,objective,maximize){let best=null;function rec(start,sel){if(sel.length===n-eq.length){let rows=[...eq,...sel.map(i=>ineq[i])],x=solve(rows.map(r=>r.a),rows.map(r=>r.b));if(!x||ineq.some(r=>dot(r.a,x)>r.b+1e-8))return;let value=dot(objective,x);if(!best||(maximize?value>best.value:value<best.value))best={x,value};return}for(let i=start;i<=ineq.length-(n-eq.length-sel.length);i++)rec(i+1,[...sel,i])}rec(0,[]);return best}
 const rows=[];for(let d of [1,2])for(let delta of [0,.001,.01,.05,.2]){
   let n=2*K,eq=[{a:Array.from({length:n},(_,i)=>+(i<K)),b:1},{a:Array.from({length:n},(_,i)=>+(i>=K)),b:1}],ineq=Array.from({length:n},(_,i)=>({a:Array.from({length:n},(_,j)=>-+(i===j)),b:0}));
   for(let j=0;j<d;j++)for(let sign of [-1,1])ineq.push({a:Array.from({length:n},(_,i)=>sign*(i<K?1:-1)*features[i%K][j]),b:2*delta});
   let p=vertices(eq,ineq,n,[...V,...V.map(x=>-x)],true),best=null;
   // For each sign orthant solve affine uniform error LP: a0, slopes, e.
   for(let bits=0;bits<2**d;bits++){let sign=Array.from({length:d},(_,j)=>(bits>>j)&1?1:-1),r=[];for(let i=0;i<K;i++)for(let s of [-1,1])r.push({a:[s,...features[i].slice(0,d).map(x=>s*x),-1],b:s*V[i]});for(let j=0;j<d;j++)r.push({a:Array.from({length:d+2},(_,i)=>i===j+1?-sign[j]:0),b:0});r.push({a:[...Array(d+1).fill(0),-1],b:0});let x=vertices([],r,d+2,[0,...sign.map(s=>delta*s),1],false);if(x&&(!best||x.value<best.value))best=x}
   if(Math.abs(p.value/2-best.value)>1e-7)throw Error("duality mismatch");
   rows.push({d,delta,ambiguity:p.value,minimax:p.value/2,affine:best.x,pi:p.x.slice(0,K),piPrime:p.x.slice(K),momentDifference:Array.from({length:d},(_,j)=>dot(p.x.slice(0,K).map((x,i)=>x-p.x[K+i]),features.map(f=>f[j])))})
 }return {V,features,rows,maxDualityGap:Math.max(...rows.map(r=>Math.abs(r.minimax-(r.affine.at(-1)+r.delta*r.affine.slice(1,-1).reduce((s,x)=>s+Math.abs(x),0)))))}
}
console.log(JSON.stringify(diagnostic(),null,2));
