// Research-only synthetic study; RNG unsuitable for DP deployment.
function study(){
 let seed=7325;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296},norm=()=>Math.sqrt(-2*Math.log(rand()))*Math.cos(2*Math.PI*rand());
 const grid=Array.from({length:41},(_,j)=>.2*25**(j/40)),U=48,L=12, beta=.7,clip=(x,l,h)=>Math.max(l,Math.min(h,x)),a=g=>Math.tanh(g/2),f=(l,g)=>-Math.expm1(-l*g)/(2*a(g)),zero=()=>[0,0,0],outer=(x,y)=>[x*x,x*y,y*y],tr=x=>x[0]+x[2],add=(x,y,w=1)=>{for(let j=0;j<3;j++)x[j]+=w*y[j]},rss=(x,b)=>x[2]-2*b*x[1]+b*b*x[0],noise=(x,s)=>[x[0]+s*norm(),x[1]+s*norm()/Math.sqrt(2),x[2]+s*norm()];
 function trial(N,lo,lam,tau,rho){
  const cut=Math.sqrt(lo*5),K=Math.ceil(Math.log(cut/lo)/.33)+1,h=Math.log(cut/lo)/(K-1),knots=[lo,cut].map(l=>Array.from({length:K},(_,j)=>l*Math.exp(j*h))),G=zero(),D=[zero(),zero()],H=[Array(K).fill(0),Array(K).fill(0)],F=grid.map(()=>[0,0]);let nobs=0,clips=0;
  for(let i=0;i<N;i++){let n=3+Math.floor(rand()*10),x=norm(),e=norm(),b=Math.sqrt(tau)*norm(),y=beta*x+b+e,first=outer(x,y),raw=first.slice(),ref=zero(),ds=[zero(),zero()];
   for(let j=1;j<n;j++){let g=lo*Math.exp(rand()*Math.log(5/lo)),r=Math.exp(-.7*g),s=Math.exp(-lam*g),xx=r*x+Math.sqrt(1-r*r)*norm(),ee=s*e+Math.sqrt(1-s*s)*norm(),yy=beta*xx+b+ee,m=outer((x-xx)/2,(y-yy)/2),p=outer((x+xx)/2,(y+yy)/2),c=+(g>=cut);add(raw,outer(xx,yy));add(ref,m,1/a(g));add(ref,p,a(g));add(ds[c],m,1/a(g));x=xx;y=yy;e=ee;let pos=clip(Math.log(g/knots[c][0])/h,0,K-1),k=Math.min(K-2,Math.floor(pos)),t=pos-k;H[c][k]+=1-t;H[c][k+1]+=t;for(let j=0;j<grid.length;j++)F[j][c]+=f(grid[j],g)}
   add(ref,first,.5);add(ref,outer(x,y),.5);let w=Math.min(1,U/Math.max(tr(raw),tr(ref)));clips+=+(w<1);add(G,raw,w);add(D[0],ds[0],w);add(D[1],ds[1],w);nobs+=n;
  }
  function fit(g,d,hist,n,exact=false){let b=clip(g[1]/Math.max(1,g[0]),-3,3),v=clip(rss(g,b)/Math.max(n,1),.05,6),y=d.map(x=>rss(x,b)),best=Infinity,out=null;for(let j=0;j<grid.length;j++){let fc=exact?F[j]:knots.map((gs,c)=>gs.reduce((s,g,k)=>s+hist[c][k]*f(grid[j],g),0)),den=fc[0]**2+fc[1]**2,s=den>0?clip((fc[0]*y[0]+fc[1]*y[1])/den,0,v):0,loss=(y[0]-s*fc[0])**2+(y[1]-s*fc[1])**2;if(loss<best){best=loss;out=[b,grid[j],s,v-s]}}return out}
  let cs=1/Math.sqrt(.2*rho),hn=H.map(x=>x.map(v=>v+(L-1)*cs*norm())),nn=N+cs*norm()+hn.flat().reduce((s,x)=>s+x,0),s=U/Math.sqrt(.8*rho),gn=noise(G,s),dn=D.map(x=>noise(x,s)),pool=noise(G,U/Math.sqrt(2*rho));return {values:[fit(gn,dn,hn,nn),fit(G,D,H,nobs),fit(G,D,H,nobs,true),[clip(pool[1]/Math.max(pool[0],1),-3,3)]],clip:clips/N}
 }
 const rows=[];for(const lo of [.05,.5])for(const lam of [.5,2])for(const tau of [.25,1])for(const N of [128,512,2048])for(const rho of [.25,2]){let sums=Array.from({length:4},()=>[0,0,0,0]),cl=0;for(let rep=0;rep<12;rep++){const r=trial(N,lo,lam,tau,rho);cl+=r.clip;r.values.forEach((x,i)=>{sums[i][0]+=(x[0]-beta)**2;if(i!==3){sums[i][1]+=Math.log(x[1]/lam)**2;sums[i][2]+=(x[2]-1)**2;sums[i][3]+=(x[3]-tau)**2}})}rows.push({lo,lam,tau,N,rho,clip:cl/12,rmse:sums.map(x=>x.map(y=>Math.sqrt(y/12)))})}return rows
}
console.log(JSON.stringify(study(),null,2));
