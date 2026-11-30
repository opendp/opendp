// Integer carrier and discrete-Gaussian variance diagnostic. No native sampler.
function main(){
  function isqrt(n){if(n<2n)return n;let x=1n<<BigInt(Math.ceil(n.toString(2).length/2));for(;;){let y=(x+n/x)/2n;if(y>=x)return x;x=y;}}
  const ceilSqrt=n=>{let x=isqrt(n);return x*x===n?x:x+1n;};
  const Q=1n<<20n,m=42n,D=ceilSqrt(8n*Q*Q)+ceilSqrt(m);
  const rail=(1n<<63n)-1n;
  // Per-coordinate |encoded query| <= P*sqrt(8); conservative integer bound.
  const cap=(rail-1n)/ceilSqrt(8n*Q*Q);
  const rows=[];let maxerr=0;
  for(const s of [.2,.25,.35,.5,.7,1,1.2,1.5,2,4]){
    const q=Math.exp(-2*Math.PI*Math.PI*s*s);
    let Z=1,M=0;for(let k=1;k<=Math.ceil(16*s+4);k++){let p=Math.exp(-k*k/(2*s*s));Z+=2*p;M+=2*k*k*p;}
    const variance=M/Z;
    let th=1,ts=0;for(let k=1;k<=Math.ceil(16/(2*Math.PI*s)+4);k++){const p=Math.exp(-2*Math.PI*Math.PI*s*s*k*k);th+=2*p;ts+=k*k*p;}
    const deficit=8*Math.PI*Math.PI*s*s*s*s*ts/th;
    const upper=8*Math.PI*Math.PI*s*s*s*s*q*(1+q)/(1-q)**3;
    const err=Math.abs((s*s-deficit)-variance);if(err>1e-12*Math.max(1,s*s))throw Error('variance identity');
    if(deficit>upper+1e-14)throw Error('deficit bound');
    maxerr=Math.max(maxerr,err);rows.push({s,ratio:variance/(s*s),relativeDeficit:deficit/(s*s),relativeUpper:upper/(s*s)});
  }
  // Exact checks for one final rounding, using arbitrary large offset and rational changes.
  const round=(num,den)=>num>=0n?(2n*num+den)/(2n*den):-((2n*(-num)+den)/(2n*den));
  let checked=0;const den=840n*(1n<<58n);
  for(let j=0;j<200;j++){
    // Synthetic encoded change along a fixed direction of norm <=sqrt(8).
    // Each raw numerator change <= floor(den/3) for 42 coordinates: norm² <=42/9<8.
    const a=[],b=[];
    for(let k=0;k<42;k++){const x=(1n<<90n)*BigInt(k-21)+BigInt(j*1234567+k*71113);const d=(den/3n)*BigInt(((j+k)%3)-1);a.push(round(Q*x,den));b.push(round(Q*(x+d),den));}
    const norm=a.reduce((s,x,i)=>s+(x-b[i])**2n,0n);if(norm>D*D)throw Error('integer radius');checked++;
  }
  return {Q:String(Q),D:String(D),squaredRatio:Number(D*D)/Number(8n*Q*Q),conservativePersonCap:String(cap),rows,maxerr,checked};
}
if(typeof module!=='undefined'&&require.main===module)console.log(JSON.stringify(main(),null,2));