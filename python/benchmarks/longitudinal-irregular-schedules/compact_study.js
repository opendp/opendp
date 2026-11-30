// Research-only ideal Gaussian simulation; seeded RNG is not suitable for DP deployment.
function study() {
 const U=48,L=12,beta=.7,grid=Array.from({length:25},(_,j)=>.25*16**(j/24));
 let state=862201; function rand(){state=(state+0x6D2B79F5)|0;let t=state;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296}
 function norm(){return Math.sqrt(-2*Math.log(1-rand()))*Math.cos(2*Math.PI*rand())}
 const zero=()=>[0,0,0], outer=(x,y)=>[x*x,x*y,y*y], trace=a=>a[0]+a[2];
 function add(a,b,w=1){for(let j=0;j<3;j++)a[j]+=w*b[j];return a}
 function noise(a,s){return [a[0]+s*norm(),a[1]+s*norm()/Math.sqrt(2),a[2]+s*norm()]}
 function floor(a,f=1){let [x,y,z]=a,m=(x+z)/2,r=Math.hypot((x-z)/2,y),u=Math.max(f,m+r),v=Math.max(f,m-r);if(!r)return [u,0,u];return [(u+v)/2+(u-v)*(x-z)/(4*r),(u-v)*y/(2*r),(u+v)/2-(u-v)*(x-z)/(4*r)]}
 function slope(a){return Math.max(-3,Math.min(3,a[1]/a[0]))}
 function rss(a,b){return a[2]-2*b*a[1]+b*b*a[0]}
 function clip(x,lo,hi){return Math.min(hi,Math.max(lo,x))}
 const a=(l,g)=>Math.tanh(l*g/2), d=(l,g)=>Math.log(-Math.expm1(-2*l*g));
 function trial(N,lo,truth,rho){
  const K=Math.ceil(Math.log(5/lo)/.33)+1,h=Math.log(5/lo)/(K-1),knots=Array.from({length:K},(_,j)=>lo*Math.exp(j*h));
  let G=zero(),D=zero(),E=zero(),P=Array.from({length:K},zero),M=Array.from({length:K},zero),H=Array(K).fill(0),nobs=0,people=[],clipped=0;
  for(let i=0;i<N;i++){
   let n=3+Math.floor(rand()*10),x=norm(),e=norm(),y=beta*x+e,first=outer(x,y),raw=[...first],edges=[],ref=[0,0,0];
   for(let j=1;j<n;j++){
    let g=lo*Math.exp(rand()*Math.log(5/lo)),r=Math.exp(-.7*g),s=Math.exp(-truth*g),xx=r*x+Math.sqrt(1-r*r)*norm(),ee=s*e+Math.sqrt(1-s*s)*norm(),yy=beta*xx+ee;
    let p=outer((x+xx)/2,(y+yy)/2),m=outer((x-xx)/2,(y-yy)/2),aa=a(1,g);
    edges.push({g,p,m,aa});add(ref,p,aa);add(ref,m,1/aa);add(raw,outer(xx,yy));x=xx;y=yy;e=ee;
   }
   let end=add(first,outer(x,y));end=end.map(x=>x/2);add(ref,end);
   let scale=Math.min(1,U/Math.max(trace(raw),trace(ref)));if(scale<1)clipped++;
   add(G,raw,scale);add(E,end,scale);nobs+=n;
   for(const o of edges){let {g,p,m,aa}=o;add(D,m,scale/aa);let pos=clip(Math.log(g/lo)/h,0,K-1),k=Math.min(K-2,Math.floor(pos)),w=pos-k;for(const [j,t] of [[k,1-w],[k+1,w]]){add(P[j],p,scale*aa*t);add(M[j],m,scale*t/aa);H[j]+=t}}
   people.push({end,edges,scale})
  }
  function exact(l){let Q=zero();for(const {end,edges,scale} of people){add(Q,end,scale);for(const {g,p,m} of edges){let aa=a(l,g);add(Q,p,scale*aa);add(Q,m,scale/aa)}}return Q}
  function counts(budget){let s=1/Math.sqrt(.2*budget),hn=H.map(x=>x+(L-1)*s*norm()),nn=N+s*norm();return {hn,n:Math.max(1,nn+hn.reduce((a,b)=>a+b,0))}}
  function compact(g,m,hn,n,noisy){let q=noisy?floor(g):g,b=slope(q),v=clip(rss(q,b)/n,.25,4),target=rss(m,b),best=Infinity,lbest=grid[0];
   for(const l of grid){let expected=0;for(let j=0;j<K;j++)expected+=hn[j]*(-Math.expm1(-l*knots[j]))/(2*a(1,knots[j]));let loss=(target-v*expected)**2;if(loss<best){best=loss;lbest=l}}
   return [b,lbest,v]}
  function comp(budget){let {hn,n}=counts(budget),s=U/Math.sqrt(.8*budget);return compact(noise(G,s),noise(D,s),hn,n,true)}
  function full(budget){let {hn,n}=counts(budget),s=U/Math.sqrt(2*.8*budget),en=noise(E,s),pn=P.map(x=>noise(x,s)),mn=M.map(x=>noise(x,s));let best=Infinity,out;
   for(const l of grid){let q=[...en],ld=0;for(let j=0;j<K;j++){let c=a(l,knots[j])/a(1,knots[j]);add(q,pn[j],c);add(q,mn[j],1/c);ld+=hn[j]*d(l,knots[j])}q=floor(q);let b=slope(q),r=rss(q,b),v=clip(r/n,.25,4),loss=n*Math.log(v)+ld+r/v;if(loss<best){best=loss;out=[b,l,v]}}
   return out}
  function gls(l,budget){let c=Math.min(Math.max(l,1/l),1/a(l,lo));return slope(floor(noise(exact(l),U*c/Math.sqrt(2*budget))))}
  let cp=comp(rho), pilot=comp(rho/2), f=full(rho), oracle=gls(truth,rho), adaptive=gls(pilot[1],rho/2),pool=slope(floor(noise(G,U/Math.sqrt(2*rho))));
  return {methods:{compact:cp,pilot_gls:[adaptive,pilot[1],pilot[2]],full:f,pooled:[pool],oracle:[oracle],nonprivate:compact(G,D,H,nobs,false)},clip:clipped/N}
 }
 const rows=[];
 for(const lo of [.05,.5])for(const truth of [.5,2])for(const N of [128,512,2048])for(const rho of [.25,2]){
  let acc={},cl=0;for(let j=0;j<16;j++){let r=trial(N,lo,truth,rho);cl+=r.clip;for(const [key,x] of Object.entries(r.methods)){let z=acc[key]??(acc[key]={b:0,l:0,v:0,bound:0});z.b+=(x[0]-beta)**2;if(x.length>1){z.l+=Math.log(x[1]/truth)**2;z.v+=(x[2]-1)**2;z.bound+=+(x[1]===grid[0]||x[1]===grid.at(-1))}}}
  const methods={};for(const [key,z] of Object.entries(acc))methods[key]={beta:Math.sqrt(z.b/16),...(!['pooled','oracle'].includes(key)?{log_lambda:Math.sqrt(z.l/16),sigma2:Math.sqrt(z.v/16),boundary:z.bound/16}:{})};rows.push({lo,truth,N,rho,clip:cl/16,methods})
 }
 return rows;
}
console.log(JSON.stringify(study(),null,2));
