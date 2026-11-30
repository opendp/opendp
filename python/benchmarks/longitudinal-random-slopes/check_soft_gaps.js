// Soft-gap OU identification and interpolation diagnostic. Node.js; no dependencies.
function main() {
  let seed=291141;
  function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
  const a=.6,b=3,L=b-a,h=.15,grid=Array.from({length:17},(_,i)=>a+i*h);
  const w=d=>(b-d)/L;
  const f=(d,l)=>-Math.expm1(-l*d);
  const H=(d,l)=>d/Math.expm1(l*d);
  function evalRatio(ds,weights,l,hard=false){
    let s=0,t=0,sp=0,tp=0,m=0,m1=0,m2=0,wm=0;
    for(let i=0;i<ds.length;i++){
      const d=ds[i],v=weights[i]*f(d,l),u=hard?+(d<1.8):w(d),g=H(d,l);
      s+=v*u;t+=v*(1-u);sp+=v*u*g;tp+=v*(1-u)*g;
      m+=v;m1+=v*d;m2+=v*d*d;wm+=v*u;
    }
    return {log:Math.log(s/t),slope:sp/s-tp/t,variance:m2/m-(m1/m)**2,p:wm/m,s,t};
  }
  function hist(ds,weights){const out=grid.map(()=>0);for(let i=0;i<ds.length;i++){const u=Math.min(15,Math.floor((ds[i]-a)/h)),r=(ds[i]-grid[u])/h;out[u]+=weights[i]*(1-r);out[u+1]+=weights[i]*r;}return out;}
  function solve(ds,wt,target){let lo=.1,hi=2;for(let i=0;i<60;i++){const mid=(lo+hi)/2;if(evalRatio(ds,wt,mid).log<target)lo=mid;else hi=mid;}return (lo+hi)/2;}
  let maxErr=0,maxRateErr=0,minSlope=Infinity,minRatio=Infinity,ratios=[],softNear=[],hardNear=[],minApproxSlope=Infinity;
  for(let rep=0;rep<240;rep++){
    const n=40,ds=Array.from({length:n},(_,i)=>rep%2===0?(i%2===0?.6+.6*rnd():2.4+.6*rnd()):1.8+.02*(2*rnd()-1)),wt=ds.map(()=>1/n),mass=hist(ds,wt),lambda=.1+1.9*rnd();
    const v=evalRatio(ds,wt,lambda),vhat=evalRatio(grid,mass,lambda);
    if(!(v.slope>0&&vhat.slope>0))throw Error("positive slope");
    minSlope=Math.min(minSlope,v.slope);minApproxSlope=Math.min(minApproxSlope,vhat.slope);
    const hard=evalRatio(ds,wt,lambda,true);
    if(Number.isFinite(hard.slope)&&hard.slope>0){ratios.push(v.slope/hard.slope);if(rep%2){softNear.push(v.slope);hardNear.push(hard.slope);}}
    for(const l of [.1,.5,1,2,lambda]){
      const ex=evalRatio(ds,wt,l),ap=evalRatio(grid,mass,l),bound=h*h/8*(l*l+2*l/L);
      const e=Math.max(Math.abs(ex.s-ap.s),Math.abs(ex.t-ap.t));
      if(e>bound+1e-12)throw Error("interpolation");
      maxErr=Math.max(maxErr,e/bound);
      // derivative of H is decreasing in magnitude as d increases for x>0;
      // use a deliberately loose analytic global lower bound from exp(x)-1-x>=x²/2.
      // -H'(d)=[1+exp(x)(x-1)]/(exp(x)-1)^2
      // numerator=int_0^x t exp(t)dt>=x²/2; denominator<=x² exp(2x).
      const k=.5*Math.exp(-2*l*b);
      const lb=k*ex.variance/(L*ex.p*(1-ex.p));
      if(ex.slope+1e-12<lb)throw Error("slope bound");
      minRatio=Math.min(minRatio,ex.slope/lb);
    }
    maxRateErr=Math.max(maxRateErr,Math.abs(solve(grid,mass,v.log)-lambda));
  }
  const med=x=>{x.sort((a,b)=>a-b);return (x[Math.floor((x.length-1)/2)]+x[Math.floor(x.length/2)])/2;};
  const mono=evalRatio([1.73],[1],1),monoHat=evalRatio(grid,hist([1.73],[1]),1);
  if(Math.abs(mono.slope)>1e-12||!(monoHat.slope>0))throw Error("spurious rank diagnostic");
  return {cases:240,maxInterpToBound:maxErr,maxRateErr,minSlope,minApproxSlope,minSlopeToAnalyticLower:minRatio,medianSoftToHardSlope:med(ratios),medianNearSoft:med(softNear),medianNearHard:med(hardNear),singleGapSlope:mono.slope,singleGapHatSlope:monoHat.slope};
}
if(typeof module!=="undefined"&&require.main===module) console.log(JSON.stringify(main(),null,2));