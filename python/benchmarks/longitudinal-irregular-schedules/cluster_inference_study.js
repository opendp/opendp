// Research only, ideal Gaussian arithmetic; simulation RNG not appropriate for deployment.
function study(){
 const M=8,T=4,B=.4,k=2*Math.log(50),z99=2.3263478740408408,z95=1.959963984540054;
 function rng(seed){let t=seed|0;function u(){t=(t+0x6D2B79F5)|0;let a=t;a=Math.imul(a^a>>>15,a|1);a^=a+Math.imul(a^a>>>7,a|61);return ((a^a>>>14)>>>0)/4294967296}return {u,n:()=>Math.sqrt(-2*Math.log(1-u()))*Math.cos(2*Math.PI*u()),sym:a=>a*(2*u()-1)}}
 function set(q0,q1,q2){
   let cuts=[-B,B],disc=q1*q1-4*q2*q0;
   if(Math.abs(q2)<1e-12){if(q1!==0){let x=-q0/q1;if(x>-B&&x<B)cuts.push(x)}}else if(disc>=0){for(let x of [(-q1-Math.sqrt(disc))/(2*q2),(-q1+Math.sqrt(disc))/(2*q2)])if(x>-B&&x<B)cuts.push(x)}
   cuts.sort((a,b)=>a-b);let kept=[];for(let j=0;j<cuts.length-1;j++){let x=(cuts[j]+cuts[j+1])/2;if(q0+q1*x+q2*x*x<=0)kept.push([cuts[j],cuts[j+1]])}
   return kept.length?{width:kept.at(-1)[1]-kept[0][0],empty:0,disconnected:+(kept.length>1&&kept.some((v,i)=>i>0&&v[0]>kept[i-1][1]))}:{width:0,empty:1,disconnected:0}
 }
 function data(G,kind,r){
   let N=0,S=0,A=0,C=0,D=0,Q=0,variance=0,personVariance=0;
   for(let g=0;g<G;g++){
    let n=4+Math.floor(5*r.u()),xg=r.u()<.5?-1:1,a=r.sym(.35),s=0;
    for(let i=0;i<n;i++){let b=r.sym(.15),e=0;
      for(let t=0;t<T;t++){let x=kind==="between"?xg:(t%2===0?1:-1);e+=x*(a+b+r.sym(.1))/T}
      s+=e;Q+=e*e;
    }
    N+=n;S+=s;A+=s*s;D+=n*s;C+=n*n;
    let indiv=.1**2/(3*T)+(kind==="between"?.15**2/3:0),shared=kind==="between"?.35**2/3:0;
    variance+=n*indiv+n*n*shared;personVariance+=n*(indiv+shared);
   }return {N,S,A,D,C,Q,variance,personVariance}
 }
 function trial(d,rho,truth,e){
   let sd=Math.sqrt(5/(2*rho)),m=2*M-1;
   let N=d.N+sd*e[0],U=d.S+truth*d.N+sd*e[1],A=d.A+2*truth*d.D+truth*truth*d.C+m*sd*e[2],D=d.D+truth*d.C+m*sd*e[3],C=d.C+m*sd*e[4];
   let vbar=m*sd*Math.sqrt(1+4*B*B+B**4),q0=U*U-k*(A+z99*vbar+sd*sd),q1=-2*U*N+2*k*D,q2=N*N-k*(C+sd*sd);
   let accept=b=>q0+q1*b+q2*b*b<=0;
   let h=set(q0,q1,q2);
   let out={honest:{cover:+accept(truth),reject0:+!accept(0),width:h.width,empty:h.empty,disconnected:h.disconnected}};
   function wald(name,est,se){let l=Math.max(-B,est-z95*se),u=Math.min(B,est+z95*se);out[name]={cover:+(l<=truth&&truth<=u),reject0:+!(l<=0&&0<=u),width:Math.max(0,u-l),empty:+(u<l),disconnected:0}}
   if(N<=0){for(let key of ["private_wald","oracle_wald","wrong_person_wald"])out[key]={cover:1,reject0:0,width:2*B,empty:0,disconnected:0}}
   else{
    let b=U/N,noise=sd*sd*(1+b*b),v=A-2*b*D+b*b*C,vp=d.Q-2*(b-truth)*d.S+(b-truth)**2*d.N;
    wald("private_wald",b,Math.sqrt(Math.max(0,v)+noise)/N);
    wald("oracle_wald",b,Math.sqrt(d.variance+noise)/N);
    wald("wrong_person_wald",b,Math.sqrt(Math.max(0,vp)+noise)/N);
   }
   wald("nonprivate_cluster",truth+d.S/d.N,Math.sqrt(Math.max(0,d.A-2*(d.S/d.N)*d.D+(d.S/d.N)**2*d.C))/d.N);
   let uw=U-truth*N,wrongBound=Math.sqrt(k*(d.Q+sd*sd*(1+truth*truth)));
   out.wrong_person_fixed_test={cover:+(Math.abs(uw)<=wrongBound),reject0:0,width:0,empty:0,disconnected:0};
   return out;
 }
 const rows=[];for(let kind of ["between","within"])for(let G of [32,256])for(let rho of [.1,1,10]){
   let r=rng(91712+G+(kind==="within"?444:0)),acc={},ratio=0;
   for(let rep=0;rep<2000;rep++){let d=data(G,kind,r),e=Array.from({length:5},()=>r.n());ratio+=d.variance/d.personVariance;
    for(let truth of [0,.12]){let o=trial(d,rho,truth,e);for(let [method,v] of Object.entries(o)){let a=acc[method]??(acc[method]={nullCoverage:0,altCoverage:0,power:0,width:0,empty:0,disconnected:0});if(truth===0)a.nullCoverage+=v.cover;else{a.altCoverage+=v.cover;a.power+=v.reject0;a.width+=v.width;a.empty+=v.empty;a.disconnected+=v.disconnected}}}
   }rows.push({kind,G,rho,design_effect:ratio/2000,methods:Object.fromEntries(Object.entries(acc).map(([k,v])=>[k,Object.fromEntries(Object.entries(v).map(([a,b])=>[a,b/2000]))]))})
 }return rows
}
console.log(JSON.stringify(study(),null,2));
