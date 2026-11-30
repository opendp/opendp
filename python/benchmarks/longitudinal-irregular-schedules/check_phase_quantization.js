// Diagnostic only; ordinary floating-point trig, not certified conversion.
function check(){
 let seed=91187;const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296};let maxScore=0,maxMeat=0,checks=0;const scales=[32,256,65536],M=8;
 for(let B of scales)for(let j=0;j<1000;j++){
   let G=1+Math.floor(32*u()),N=0,U=0,Ua=0,V=0,Va=0,theta=(u()-.5)*2,eps=Math.SQRT2/B;
   for(let g=0;g<G;g++){let n=1+Math.floor(M*u()),s=0,sa=0;N+=n;for(let i=0;i<n;i++){let p=(u()-.5)*20,x=Math.sin(p),y=Math.cos(p),a=Math.cos(theta),b=-Math.sin(theta);s+=a*x+b*y;sa+=a*Math.trunc(B*x)/B+b*Math.trunc(B*y)/B}U+=s;Ua+=sa;V+=s*s;Va+=sa*sa}
   let score=Math.abs(U-Ua)/(N*eps),meat=Math.abs(Math.sqrt(V)-Math.sqrt(Va))/(eps*Math.sqrt(M*N));if(score>1+1e-9||meat>1+1e-9)throw Error("bound");maxScore=Math.max(maxScore,score);maxMeat=Math.max(maxMeat,meat);checks++;
 }
 return {checks,maxScore,maxMeat,illustration:[32,256,65536].map(B=>({B,scorePadding:1536*Math.SQRT2/B,meatRootPadding:Math.SQRT2/B*Math.sqrt(8*1536)}))}
}
console.log(JSON.stringify(check(),null,2));
