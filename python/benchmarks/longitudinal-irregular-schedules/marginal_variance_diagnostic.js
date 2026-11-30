// Deterministic numerical illustration only, approximate normal tails.
function diagnostic(){
 const phi=x=>Math.exp(-x*x/2)/Math.sqrt(2*Math.PI);
 // Numerical approximation for illustration, no certified tails
 const sf=x=>{let t=1/(1+.2316419*x);return phi(x)*t*(.319381530+t*(-.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))))};
 function h(v,C){if(v===0)return 0;let a=Math.sqrt(C/v);return Math.max(0,v-2*v*(a*phi(a)+(1-a*a)*sf(a)))}
 function inv(q,C,V){let lo=0,hi=V;for(let j=0;j<60;j++){let m=(lo+hi)/2;if(h(m,C)<q)lo=m;else hi=m}return (lo+hi)/2}
 let v=[2.05,1.96,2,2.45],V=16,N=1536,rho=.5,truth=v.reduce((a,b)=>a+b,0)/v.length;
 return {truth,rows:[4,8,16,32,64,128].map(C=>{let q=v.reduce((s,x)=>s+h(x,C),0)/v.length;return {C,mean:q,bias:truth-q,lower:inv(q,C,V),upper:V*q/h(V,C),noiseSD:C/(N*Math.sqrt(rho)),worstBias:V-h(V,C)}})}
}
console.log(JSON.stringify(diagnostic(),null,2));
