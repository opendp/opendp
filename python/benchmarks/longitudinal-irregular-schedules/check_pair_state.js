// Ideal integer pair accumulator diagnostic, not a DP implementation.
function check(){
 let seed=421,u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},B=1024n,scale=Number(B),dot=(a,b)=>a[0]*b[0]+a[1]*b[1],maxErr=0,maxRatio=0,tests=0;
 function acc(xs){let S=[0n,0n],P=0n;for(let x of xs){P+=2n*dot(S,x);S=[S[0]+x[0],S[1]+x[1]]}let D=0n;for(let i=0;i<xs.length;i++)for(let j=0;j<xs.length;j++)if(i!==j)D+=dot(xs[i],xs[j]);if(P!==D)throw Error("pair mismatch");return P}
 for(let j=0;j<2000;j++){let n=1+Math.floor(7*u()),angles=Array.from({length:n+1},()=>u()*2*Math.PI),xs=angles.map(t=>[BigInt(Math.trunc(scale*Math.cos(t))),BigInt(Math.trunc(scale*Math.sin(t)))]);if(xs.some(x=>dot(x,x)>B*B))throw Error("domain");let old=acc(xs.slice(0,n)),next=acc(xs),a=Number(old)/n/scale**2,b=Number(next)/(n+1)/scale**2,bound=(3*n-1)/(n+1);if(Math.abs(b-a)>bound+1e-12)throw Error("change");maxRatio=Math.max(maxRatio,Math.abs(b-a)/bound);let exact=0;for(let i=0;i<=n;i++)for(let k=0;k<=n;k++)if(i!==k)exact+=Math.cos(angles[i]-angles[k]);maxErr=Math.max(maxErr,Math.abs(b-exact/(n+1)));tests++}
 for(let n=1;n<8;n++){let xs=Array.from({length:n},()=>[B,0n]),old=acc(xs),next=acc([...xs,[-B,0n]]);let diff=Number(next)/(n+1)/scale**2-Number(old)/n/scale**2;if(Math.abs(diff+(3*n-1)/(n+1))>1e-12)throw Error("witness")}
 return {tests,maxErr,maxRatio,contacts:7}
}
console.log(JSON.stringify(check(),null,2));
