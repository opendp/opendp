// Research only. Ideal Gaussian arithmetic; simulation RNG not suitable for DP deployment.
function study(){
 const M=8,B=.4,w=1.5,alpha=.35,z=2.5758293035489004, k=2*Math.log(100),kOracle=2*Math.log(50),zOracle=2.3263478740408408;
 function rng(seed){let a=seed|0;function u(){a=(a+0x6D2B79F5)|0;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296}return{u,n:()=>Math.sqrt(-2*Math.log(1-u()))*Math.cos(2*Math.PI*u())}}
 function acc(groups,mu){let a=[0,0,0,0,0];for(let g of groups){let s=0,c=0;for(let e of g){s+=Math.sin(w*(e+mu));c+=Math.cos(w*(e+mu))}a[0]+=s;a[1]+=c;a[2]+=s*s;a[3]+=Math.SQRT2*s*c;a[4]+=c*c}return a}
 function release(a,rho,r){let sd=1/Math.sqrt(rho);return a.map((x,i)=>x+sd*(i<2?1:2*M-1)*r.n())}
 function hull(a,rho,b,kk,zz){
  let [s,c,ss,sc,cc]=a;sc/=Math.SQRT2;let d=1/rho, pad=zz*(2*M-1)/Math.sqrt(rho)+d;
  let p=s*s-kk*ss,q=c*c-kk*cc,h=-s*c+kk*sc;
  let C=(p+q)/2-kk*pad,A=(p-q)/2,D=h,amp=Math.hypot(A,D),phase=Math.atan2(D,A);
  let f=t=>C+A*Math.cos(2*w*t)+D*Math.sin(2*w*t),cuts=[-b,b];
  if(amp>0&&Math.abs(C/amp)<=1){let a0=Math.acos(-C/amp);for(let sign of [-1,1]){let base=phase+sign*a0;let lo=Math.ceil((-2*w*b-base)/(2*Math.PI)),hi=Math.floor((2*w*b-base)/(2*Math.PI));for(let j=lo;j<=hi;j++){let t=(base+j*2*Math.PI)/(2*w);if(t>-b&&t<b)cuts.push(t)}}}
  cuts.sort((a,b)=>a-b);let kept=cuts.filter(t=>f(t)<=1e-9);for(let i=1;i<cuts.length;i++)if(f((cuts[i-1]+cuts[i])/2)<=0)kept.push(cuts[i-1],cuts[i]);return kept.length?[Math.min(...kept),Math.max(...kept)]:null
 }
 function rotate(a,t){let c=Math.cos(w*t),s=Math.sin(w*t),[x,y,xx,xy,yy]=a;xy/=Math.SQRT2;return [c*x+s*y,-s*x+c*y,c*c*xx+2*c*s*xy+s*s*yy,Math.SQRT2*(-c*s*xx+(c*c-s*s)*xy+s*c*yy),s*s*xx-2*s*c*xy+c*c*yy]}
 function add(a,b){return a.map((x,i)=>x+b[i])}
 const rows=[];
 for(let G of [32,256])for(let rho of [.1,1,10]){
  let r=rng(71191+G),sums={},maxRot=0;
  for(let rep=0;rep<2000;rep++){
   let groups=[[],[]],N=[0,0],S=[0,0],V=[0,0],P=[0,0];
   for(let g=0;g<G;g++){let j=+(g%2===0),n=4+Math.floor(5*r.u()),a=.35*r.n(),es=[];for(let i=0;i<n;i++){let e=a+.15*r.n()+.1/2*r.n();es.push(e);S[j]+=e;N[j]++;P[j]+=e*e}groups[j].push(es);V[j]+=n*n*.35**2+n*(.15**2+.1**2/4)}
   for(let beta of [0,.12]){
    let mu=[beta-alpha,beta+alpha],a=groups.map((g,j)=>acc(g,mu[j])),rel=a.map(x=>release(x,rho,r)),hs=rel.map(x=>hull(x,rho,2*B,k,z)),joint=hs.every(Boolean)?[Math.max(-B,(hs[0][0]+hs[1][0])/2),Math.min(B,(hs[0][1]+hs[1][1])/2)]:null;if(joint&&joint[0]>joint[1])joint=null;
    let o=release(acc([...groups[0],...groups[1]],beta),rho,r),oracle=hull(o,rho,B,kOracle,zOracle);
    let naive=hull(add(rel[0],rel[1]),rho/2,B,kOracle,zOracle); // same covariance, ignores nuisance (balanced design often cancels mean, not exact conditional symmetry)
    let b=beta+(S[0]/N[0]+S[1]/N[1])/2, se=Math.sqrt(V[0]/N[0]**2+V[1]/N[1]**2)/2, wrong=Math.sqrt(P[0]/N[0]**2+P[1]/N[1]**2)/2;
    let mk=(s)=>[Math.max(-B,b-1.95996398454*s),Math.min(B,b+1.95996398454*s)];
    let m={projected:joint,oracle_intercept:oracle,ignore_intercept:naive,raw_oracle:mk(se),wrong_person:mk(wrong)};
    // exact score and meat rotational identities, separate from privacy noise
    if(rep<10){let rotated=rotate(acc(groups[0],0),mu[0]);maxRot=Math.max(maxRot,...a[0].map((x,i)=>Math.abs(x-rotated[i])))}
    for(let [name,h] of Object.entries(m)){let v=sums[name]??(sums[name]={cover0:0,coverAlt:0,power:0,width:0,empty:0});let valid=h&&h[0]<=h[1],cover=valid&&h[0]<=beta&&beta<=h[1];if(beta===0)v.cover0+=+cover;else{v.coverAlt+=+cover;v.power+=+( !valid||h[0]>0||h[1]<0);v.width+=valid?h[1]-h[0]:0;v.empty+=+!valid}}
   }
  }rows.push({G,rho,maxRot,methods:Object.fromEntries(Object.entries(sums).map(([k,v])=>[k,Object.fromEntries(Object.entries(v).map(([a,b])=>[a,b/2000]))]))})
 }return rows
}
console.log(JSON.stringify(study(),null,2));
