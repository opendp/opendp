// Deterministic public bound proxy and randomized algebra checks. Not a fitted DP benchmark.
function study(){
 const phi=x=>Math.exp(-x*x/2)/Math.sqrt(2*Math.PI);
 const choose=(m,j)=>{let v=1;for(let k=1;k<=j;k++)v*= (m-k+1)/k;return v};
 const biasClip=c=>{let a=Math.sqrt(c),b=a+12,n=512,h=(b-a)/n,s=0;for(let i=0;i<=n;i++){let z=a+h*i;s+=(i===0||i===n?1:i%2?4:2)*(z-a)*(z+a)*phi(z)}return 2*s*h/3};
 const biasPhase=(a,m)=>{let p=-Math.expm1(-a),s=0;for(let j=1;j<=m;j++)s+=p**j/j;return Math.max(0,1-s/a)};
 let dict=[{name:"clipped_square",points:Array.from({length:1001},(_,i)=>{let x=.02*2500**(i/1000);return {scale:x,bias:biasClip(x),radius:x/2}})}];
 for(let m=1;m<=4;m++){let L=Array.from({length:m},(_,i)=>choose(m,i+1)/(i+1)).reduce((a,b)=>a+b,0);dict.push({name:"phase_"+m,points:Array.from({length:1001},(_,i)=>{let a=.0001*100000**(i/1000);return {scale:a,bias:biasPhase(a,m),radius:L/a}})})}
 const rows=[];for(let N of [128,1536,1000000])for(let rho of [.1,1]){let out={};for(let d of dict){let best=null;for(let p of d.points){let sd=p.radius/(N*Math.sqrt(rho)),proxy=Math.hypot(p.bias,sd);if(!best||proxy<best.proxy)best={...p,sd,proxy}}out[d.name]=best}rows.push({N,rho,out})}
 let seed=8901,u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296},maxRange=0,maxBiasRatio=0;
 for(let j=0;j<4000;j++){let m=1+Math.floor(4*u()),a=.01*300**u(),v=u(),x=(u()-.5)*100,bs=Array.from({length:m},(_,i)=>(i%2?-1:1)*choose(m,i+1)/(i+1)),L=bs.reduce((s,b)=>s+Math.abs(b),0),center=bs.reduce((s,b)=>s+b,0)/a,f=bs.reduce((s,b,i)=>s+b*(1-Math.cos(Math.sqrt(2*a*(i+1))*x)),0)/a;let q=bs.reduce((s,b,i)=>s+b*(-Math.expm1(-a*(i+1)*v)),0)/a,bias=v-q,bd=a**m*v**(m+1)/(m+1);if(Math.abs(f-center)>L/a+1e-10||bias< -1e-10||bias>bd+1e-10)throw Error("bound violation");maxRange=Math.max(maxRange,Math.abs(f-center)/(L/a));if(bd>1e-10)maxBiasRatio=Math.max(maxBiasRatio,bias/bd)}
 return {rows,maxRange,maxBiasRatio,checks:4000}
}
console.log(JSON.stringify(study(),null,2));
