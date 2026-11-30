// Run: node joint_moments.js [replicates]. Synthetic ideal-Gaussian benchmark.
function run(reps=80){
  // Seeded Mulberry32 with Box-Muller, no private data.
  function rng(seed){let x=seed>>>0;return ()=>{x=(x+0x6D2B79F5)>>>0;let t=x;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296;};}
  function normal(u){return Math.sqrt(-2*Math.log(Math.max(u(),1e-16)))*Math.cos(2*Math.PI*u());}
  const u=rng(921517),v=rng(921518),N=32,R=5, tmax=8/(R*R),aN=(3*N-4)/N;
  const names=["cross","marginal","joint_iso","joint_weighted","joint_sampling_proxy","joint_no_noise","cross_no_noise","marginal_no_noise"];
  const clamp=(a,l,h)=>Math.max(l,Math.min(h,a));
  function reconstruct(m,kind,vars,N){
    let [p,h,h2,g,j,A,C]=m;p=Math.max(1,p);h=clamp(h,0,p);h2=clamp(h2,0,p);
    const a=h/p,D=Math.max(0,h2-h*h/p),M=j-a*g,Cp=Math.max(0,C);
    const tc=clamp(A/Math.max(1,Cp),0,tmax),tm=clamp(M/Math.max(1,D),0,tmax);
    let t;
    if(kind==="cross")t=tc;
    else if(kind==="marginal")t=tm;
    else{
      // Noise-only pilot; no second release. Denominator regularization is public.
      const tc0=clamp((D*M+Cp*A)/Math.max(1,D*D+Cp*Cp),0,tmax);
      const s0=Math.max(1e-6,g/p-a*tc0);
      let vm=vars[4]+a*a*vars[3]+(s0-a*tc0)**2*vars[1]+(a*s0)**2*vars[0]+tc0*tc0*vars[2];
      let vc=vars[5]+tc0*tc0*vars[6];
      if(kind==="proxy"){
        // Conservative public conditional covariance envelopes; plug-in only,
        // not inference or certified observed variance.
        const scale=2*(s0+N*tc0)**2;
        vm+=scale*D;vc+=scale*Cp/2;
      }
      vm=Math.max(vm,1e-12);vc=Math.max(vc,1e-12);
      t=clamp((D*M/vm+Cp*A/vc)/Math.max(1e-12,D*D/vm+Cp*Cp/vc),0,tmax);
      if(D*D+Cp*Cp<1)t=tc0;
    }
    return [R*R*Math.max(1e-6,g/p-a*t),R*R*t];
  }
  const out=[];
  for(const groups of [32,256])for(const rho of [.5,4])for(const tau of [.25,1,4])for(const design of ["dense","sparse","constant"]){
    let risk=names.map(()=>[0,0]);let clip=0;let diag=[0,0];let wins=[0,0];
    const radCross=4+aN*aN,radMarg=5,radJoint=6+aN*aN,radWeight=6+aN; // A precision 1/aN
    for(let rep=0;rep<reps;rep++){
      let m=Array(7).fill(0),clips=0;
      for(let g=0;g<groups;g++){
        const n=[4,8,16,32][Math.floor(u()*4)], b=Math.sqrt(tau)*normal(u);
        let H=0,H2=0,S=0,S2=0;
        for(let i=0;i<n;i++){
          let x=design==="dense"?.4+.6*u():design==="constant"?.7:(()=>{let a=u();return a<.5?0:a<.9?.1:1;})();
          x*=u()<.5?-1:1;const h=x*x,y=x*b+normal(u),z=clamp(y/R,-1,1),a=x*z;
          clips+=Math.abs(y)>R?1:0;m[0]++;m[1]+=h;m[2]+=h*h;m[3]+=z*z;m[4]+=h*z*z;H+=h;H2+=h*h;S+=a;S2+=a*a;
        }
        m[5]+=(S*S-S2)/n;m[6]+=(H*H-H2)/n;
      }
      clip+=clips/m[0];diag[0]+=m[2]-m[1]*m[1]/m[0];diag[1]+=m[6];
      const z=m.map(()=>normal(v));
      const rel=(radius,weights)=>{let vari=weights.map(w=>radius/(2*rho*w));return [m.map((x,i)=>x+Math.sqrt(vari[i])*z[i]),vari];};
      const [cr,cv]=rel(radCross,[1,1,1,1,1,1,1]); // only [P,H,G,A,C] used
      const [ma,mv]=rel(radMarg,[1,1,1,1,1,1,1]); // only [P,H,H2,G,J] used
      const [ji,jv]=rel(radJoint,[1,1,1,1,1,1,1]);
      const [jw,wv]=rel(radWeight,[1,1,1,1,1,1/aN,1]);
      const estimates=[reconstruct(cr,"cross",cv,N),reconstruct(ma,"marginal",mv,N),reconstruct(ji,"joint",jv,N),reconstruct(jw,"joint",wv,N),reconstruct(jw,"proxy",wv,N),reconstruct(m,"joint",wv,N),reconstruct(m,"cross",cv,N),reconstruct(m,"marginal",mv,N)];
      for(let k=0;k<names.length;k++){risk[k][0]+=(estimates[k][0]-1)**2/reps;risk[k][1]+=(estimates[k][1]-tau)**2/reps;}
    }
    out.push({groups,rho,tau,design,risk,clip:clip/reps,identification:diag.map(x=>x/reps)});
  }
  return {names,out,reps,seed:[921517,921518]};
}
console.log(JSON.stringify(run(Number(process.argv[2] || 80)), null, 2));
