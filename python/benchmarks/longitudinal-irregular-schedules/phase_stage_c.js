// Research only, synthetic RNG and ideal arithmetic. Derived from varying_stage_c.js.
function study(){
 const RHO=[.1,1],sizes=[32,256],regimes=[{name:"interior",lambda:-Math.log(.65),vi:.5,vg:.5},{name:"weak_components",lambda:.52,vi:.03,vg:.02}],R2=[128],truth=[.2,.1,.6,.2,-.4,-.15],pdim=6,L=8,lo=.6,hi=7.4,cut=2.1;
 const lambdaGrid=Array.from({length:41},(_,i)=>.08*25**(i/40)),sGrid=Array.from({length:81},(_,i)=>.025+.05*i),K1=Math.ceil(Math.log(cut/lo)/.3)+1,K2=Math.ceil(Math.log(hi/cut)/.3)+1,knots=[[lo,cut,K1],[cut,hi,K2]].map(([a,b,k])=>Array.from({length:k},(_,j)=>a*Math.exp(Math.log(b/a)*j/(k-1)))),flat=knots.flat(),C=flat.map((_,i)=>+(i>=K1)),m=flat.length;
 const a=g=>Math.tanh(g/2),f=(l,g)=>-Math.expm1(-l*g)/(2*a(g)),r=(l,g)=>-Math.expm1(-l*g)/(-Math.expm1(-g)),h=v=>1-1/Math.sqrt(1+v),score=x=>-Math.expm1(-x*x/2),clip=(x,l,u)=>Math.min(u,Math.max(l,x)),F=lambdaGrid.map(l=>flat.map(g=>f(l,g))),RR=lambdaGrid.map(l=>flat.map(g=>r(l,g)));
 function rng(seed){let z=seed>>>0;const u=()=>{z=(Math.imul(z,1664525)+1013904223)>>>0;return(z+.5)/4294967296};return {u,n:()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u())}}
 const mean=x=>x.reduce((a,b)=>a+b,0)/x.length,dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
 function gen(G,reg,seed){let q=rng(seed);return Array.from({length:G},(_,gid)=>{let n=4+Math.floor(5*q.u()),shared=Math.sqrt(reg.vg)*q.n();return Array.from({length:n},()=>{let k=4+Math.floor(5*q.u()),times=Array.from({length:8},(_,j)=>j);for(let j=7;j>0;j--){let a=Math.floor(q.u()*(j+1));[times[j],times[a]]=[times[a],times[j]]}times=times.slice(0,k).sort((a,b)=>a-b).map(t=>t+.4*q.u()-.2);let u=q.n(),x=times.map(()=>u+q.n()),bar=mean(x),X=x.map((v,j)=>{let b=(times[j]-3.5)/Math.sqrt(5.25);return [1,b,v-bar,(v-bar)*b,bar,bar*b]}),b=Math.sqrt(reg.vi)*q.n(),e=q.n(),y=[dot(X[0],truth)+shared+b+e],g=[];for(let j=1;j<k;j++){let d=times[j]-times[j-1],p=Math.exp(-reg.lambda*d);g.push(d);e=p*e+Math.sqrt(1-p*p)*q.n();y.push(dot(X[j],truth)+shared+b+e)}return {X,y,g}})})}
 function pilot(train,R,rho,q,stable){let A=Array.from({length:pdim},()=>Array(pdim).fill(0)),B=Array(pdim).fill(0),cl=0,N=0;for(let group of train)for(let p of group){let t=p.y.length,E=p.X.reduce((s,x,i)=>s+x.slice(1).reduce((a,b)=>a+b*b,0)+p.y[i]**2,0),w=Math.min(1,Math.sqrt((R-t)/Math.max(E,1e-30)));cl+=+(w<1);N++;for(let i=0;i<t;i++){let x=p.X[i].map((v,k)=>k===0?1:w*v),y=w*p.y[i];for(let j=0;j<pdim;j++){B[j]+=x[j]*y;for(let k=0;k<pdim;k++)A[j][k]+=x[j]*x[k]}}}let s=R/Math.sqrt(2*rho);for(let j=0;j<pdim;j++){B[j]+=s*q.n()/Math.SQRT2;for(let k=j;k<pdim;k++){let e=s*q.n()/(j===k?1:Math.SQRT2);A[j][k]+=e;if(j!==k)A[k][j]+=e}}
 // Jacobi eigendecomposition; public floor 1.
 let V=Array.from({length:pdim},(_,i)=>Array.from({length:pdim},(_,j)=>+(i===j)));for(let it=0;it<200;it++){let p=0,k=1;for(let i=0;i<pdim;i++)for(let j=i+1;j<pdim;j++)if(Math.abs(A[i][j])>Math.abs(A[p][k])){p=i;k=j}if(Math.abs(A[p][k])<1e-9)break;let theta=.5*Math.atan2(2*A[p][k],A[k][k]-A[p][p]),c=Math.cos(theta),z=Math.sin(theta),P=A[p][p],Q=A[k][k],W=A[p][k];for(let j=0;j<pdim;j++)if(j!==p&&j!==k){let x=A[j][p],y=A[j][k];A[j][p]=A[p][j]=c*x-z*y;A[j][k]=A[k][j]=z*x+c*y}A[p][p]=c*c*P+z*z*Q-2*c*z*W;A[k][k]=z*z*P+c*c*Q+2*c*z*W;A[p][k]=A[k][p]=0;for(let j=0;j<pdim;j++){let x=V[j][p],y=V[j][k];V[j][p]=c*x-z*y;V[j][k]=z*x+c*y}}
 let b=Array(pdim).fill(0);for(let j=0;j<pdim;j++){let proj=V.reduce((s,v,i)=>s+v[j]*B[i],0)/Math.max(stable?2*s:1,A[j][j]);for(let i=0;i<pdim;i++)b[i]+=V[i][j]*proj}return {b:b.map(x=>clip(x,-3,3)),clip:cl/N}}
 function moments(groups,b,R){let H=Array(m).fill(0),N=0,J=0,nobs=0,clipN=0,raw=[0,0,0,0],cl=[0,0,0,0],bd=[0,0,0,0],err=[0,0],exactF=lambdaGrid.map(()=>[0,0]);for(let group of groups){let means=[],cm=[],sign=[];J+=group.length-1;for(let p of group){let res=p.y.map((y,j)=>y-dot(p.X[j],b)),n=res.length,rawE=dot(res,res),refE=(res[0]**2+res[n-1]**2)/2;for(let j=0;j<n-1;j++){let g=p.g[j],plus=(res[j]+res[j+1])/2,minus=(res[j+1]-res[j])/2;refE+=a(g)*plus**2+minus**2/a(g)}let w=Math.min(1,R/Math.max(rawE,refE,1e-30));clipN+=+(w<1);N++;nobs+=n;raw[0]+=rawE;cl[0]+=w*rawE;bd[0]+=mean(res.map(score));means.push(mean(res));cm.push(Math.sqrt(w)*mean(res));sign.push(Math.sign(res[0]));for(let j=0;j<n-1;j++){let g=p.g[j],c=+(g>=cut),d=res[j+1]-res[j],z=d*d/(4*a(g));raw[c+1]+=z;cl[c+1]+=w*z;bd[c+1]+=score(d/Math.sqrt(-2*Math.expm1(-g)))/(L-1);let ks=knots[c],pos=clip(Math.log(g/ks[0])/Math.log(ks[1]/ks[0]),0,ks.length-1),k=Math.min(ks.length-2,Math.floor(pos)),t=pos-k,off=c?K1:0;H[off+k]+=(1-t)/(L-1);H[off+k+1]+=t/(L-1);for(let k=0;k<lambdaGrid.length;k++)exactF[k][c]+=f(lambdaGrid[k],g)}
 let shift=p.X.map(x=>dot(x,b.map((z,i)=>z-truth[i])));err[0]+=mean(shift.map(x=>x*x));err[1]+=shift.slice(1).reduce((s,x,j)=>s+(x-shift[j])**2/(-2*Math.expm1(-p.g[j])),0)/(n-1);
 }let cross=u=>((u.reduce((s,x)=>s+x,0))**2-dot(u,u))/u.length;raw[3]+=cross(means);cl[3]+=cross(cm);bd[3]+=cross(sign)}return {H,N,J,nobs,raw,cl,bd,clip:clipN/N,err:err.map(x=>x/N),exactF}}
 function fit(z,counts,mode,exactF=null){let {H,N,J}=counts,nobs=N+(L-1)*H.reduce((s,x)=>s+x,0);let v=mode==="bounded"?clip(1/(1-clip(z[0]/Math.max(1,N),0,h(8)))**2-1,.025,8):clip(z[0]/Math.max(1,nobs),.025,8);let best=Infinity,out=null;for(let k=0;k<lambdaGrid.length;k++){if(mode==="bounded"){for(let ss of sGrid){let s=Math.min(v,ss),fc=[0,0];for(let i=0;i<m;i++)fc[C[i]]+=H[i]*h(s*RR[k][i]);let loss=(z[1]-fc[0])**2+(z[2]-fc[1])**2;if(loss<best){best=loss;let vg=clip(v*Math.sin(Math.PI/2*clip(z[3]/Math.max(1,J),-1,1)),0,v-s);out=[Math.log(lambdaGrid[k]),s,v-s-vg,vg]}}}else{let fc=exactF?exactF[k]:[0,0];if(!exactF)for(let i=0;i<m;i++)fc[C[i]]+=(L-1)*H[i]*F[k][i];let den=dot(fc,fc),s=den?clip((fc[0]*z[1]+fc[1]*z[2])/den,0,v):0,loss=(z[1]-s*fc[0])**2+(z[2]-s*fc[1])**2;if(loss<best){best=loss;let vg=clip(z[3]/Math.max(1,J),0,v-s);out=[Math.log(lambdaGrid[k]),s,v-s-vg,vg]}}}return out}
 function noisy(o,R,rho,q,common){let c=Math.sqrt(3/(2*.25*rho)),H=o.H.map((x,i)=>Math.max(0,x+c*common[i])),N=Math.max(1,o.N+c*common[m]),J=Math.max(1,o.J+c*common[m+1]),counts={H,N,J},sc=R/Math.sqrt(.55*rho),bc=1/Math.sqrt(.55*rho),cross=3*R/4/Math.sqrt(2*.2*rho),bs=3/Math.sqrt(2*.2*rho),n=Array.from({length:4},()=>q.n());return [fit(o.cl.map((x,i)=>x+n[i]*(i===3?cross:sc)),counts,"quadratic"),fit(o.bd.map((x,i)=>x+n[i]*(i===3?bs:bc)),counts,"bounded")]}

 // Nonprivate known-shape GLS, via OU whitening and two rank-one updates.
 function ref(groups,reg){
  let G=Array.from({length:pdim+1},()=>Array(pdim+1).fill(0));
  for(const group of groups){let S=Array(pdim+1).fill(0),mass=0;
   for(const person of group){let z=person.X.map((x,j)=>[...x,person.y[j]]),w=z.map((x,j)=>j===0?x:x.map((v,k)=>(v-Math.exp(-reg.lambda*person.g[j-1])*z[j-1][k])/Math.sqrt(-Math.expm1(-2*reg.lambda*person.g[j-1])))),u=z.map((_,j)=>j===0?1:Math.sqrt(Math.tanh(reg.lambda*person.g[j-1]/2))),a=dot(u,u),t=Array.from({length:pdim+1},(_,k)=>w.reduce((s,x,j)=>s+u[j]*x[k],0)),den=1+reg.vi*a;
    for(let i=0;i<=pdim;i++){S[i]+=t[i]/den;for(let j=0;j<=pdim;j++)G[i][j]+=w.reduce((s,x)=>s+x[i]*x[j],0)-reg.vi*t[i]*t[j]/den;}mass+=a/den;
   }
   for(let i=0;i<=pdim;i++)for(let j=0;j<=pdim;j++)G[i][j]-=reg.vg*S[i]*S[j]/(1+reg.vg*mass);
  }
  return solve(G.slice(0,pdim).map(x=>x.slice(0,pdim)),G.slice(0,pdim).map(x=>x[pdim]));
 }
 function solve(A,b){A=A.map(x=>x.slice());b=b.slice();for(let j=0;j<b.length;j++){let p=j;for(let k=j+1;k<b.length;k++)if(Math.abs(A[k][j])>Math.abs(A[p][j]))p=k;[A[j],A[p]]=[A[p],A[j]];[b[j],b[p]]=[b[p],b[j]];if(Math.abs(A[j][j])<1e-12)throw Error("singular reference");for(let k=j+1;k<b.length;k++){let f=A[k][j]/A[j][j];for(let l=j;l<b.length;l++)A[k][l]-=f*A[j][l];b[k]-=f*b[j]}}for(let j=b.length-1;j>=0;j--){for(let k=j+1;k<b.length;k++)b[j]-=A[j][k]*b[k];b[j]/=A[j][j]}return b}
 // Independent dense known-shape reference, small group only.
 function dense(group,reg){let all=[];for(let i=0;i<group.length;i++){let t=0;for(let j=0;j<group[i].y.length;j++){if(j)t+=group[i].g[j-1];all.push({i,t,z:[...group[i].X[j],group[i].y[j]]})}}
 let V=all.map(a=>all.map(b=>reg.vg+(a.i===b.i?reg.vi+Math.exp(-reg.lambda*Math.abs(a.t-b.t)):0)));
 let W=Array.from({length:pdim+1},(_,k)=>solve(V,all.map(a=>a.z[k])));let G=Array.from({length:pdim},(_,i)=>Array.from({length:pdim},(_,j)=>dot(all.map(a=>a.z[i]),W[j]))),b=Array.from({length:pdim},(_,i)=>dot(all.map(a=>a.z[i]),W[pdim]));return solve(G,b)}
 function pred(groups,b){let sum=0,n=0;for(let group of groups)for(let p of group)for(let x of p.X){sum+=dot(x,b.map((v,i)=>v-truth[i]))**2;n++}return sum/n}

 const omega=.8;
 function phase(groups,b,commonShift=0){
  let re=0,im=0,pair=0;
  for(const group of groups){let gr=0,gi=0,P=0,n=0;
   for(const person of group){let w=person.y[0]-dot(person.X[0],b)+commonShift,x=Math.cos(omega*w),y=Math.sin(omega*w);
    P+=2*(gr*x+gi*y);gr+=x;gi+=y;n++;
   }
   pair+=P/n;re+=gr;im+=gi;
  }return [re,im,pair]
 }
 function noisyPhase(o,ph,rho,j,cn,noise,rotate=0){
  const c=Math.sqrt(3/(2*.25*rho)),H=o.H.map((x,i)=>Math.max(0,x+c*cn[i])),N=Math.max(1,o.N+c*cn[m]),J=Math.max(1,o.J+c*cn[m+1]),sd=1/Math.sqrt(.55*rho),pc=3/Math.sqrt(2*.2*rho);
  let re=ph[0]+sd*(noise[0]*Math.cos(rotate)-noise[4]*Math.sin(rotate)),im=ph[1]+sd*(noise[0]*Math.sin(rotate)+noise[4]*Math.cos(rotate));
  let total=clip(-2*Math.log(clip(Math.hypot(re,im)/N,Math.exp(-omega*omega*8/2),1))/(omega*omega),.025,8);
  let within=clip(-Math.log(clip((ph[2]+pc*noise[3])/J,Math.exp(-omega*omega*8),1))/(omega*omega),0,total);
  let y=[o.bd[1]+sd*noise[1],o.bd[2]+sd*noise[2]],best=Infinity,out;
  for(let k=0;k<lambdaGrid.length;k++)for(let ss of sGrid){let s=Math.min(within,ss),fc=[0,0];for(let i=0;i<m;i++)fc[C[i]]+=H[i]*h(s*RR[k][i]);let loss=(y[0]-fc[0])**2+(y[1]-fc[1])**2;if(loss<best){best=loss;out=[Math.log(lambdaGrid[k]),s,within-s,total-within]}}
  return out
 }
 let rows=[],maxCheck=0;
 for(let G of sizes)for(let reg of regimes)for(let rho of RHO){let reps=[];for(let j=0;j<16;j++){
 let data=gen(G,reg,200000+j),train=data.slice(0,G/4),test=data.slice(G/4),R=128,p=pilot(train,R,rho,rng(400000+j),true),q=rng(500000+j),cn=Array.from({length:m+2},()=>q.n()),nr=rng(600000+j),noise=Array.from({length:5},()=>nr.n());
 let vals={};
 for(let [label,b] of [["oracle",truth],["pilot",p.b]]){
  let o=moments(test,b,R),ph=phase(test,b),shift=1.5,bs=b.slice();bs[0]-=shift;let sh=moments(test,bs,R),ps=phase(test,bs);
  let real=noisy(o,R,rho,rng(600000+j),cn)[1],realShift=noisy(sh,R,rho,rng(600000+j),cn)[1],z=noisyPhase(o,ph,rho,j,cn,noise),zs=noisyPhase(sh,ps,rho,j,cn,noise,omega*shift);
  maxCheck=Math.max(maxCheck,...z.map((x,i)=>Math.abs(x-zs[i])));
  vals[label]={bounded:real,bounded_shift:realShift,phase:z,phase_shift:zs};
 }
 reps.push(vals);
 }rows.push({G,reg:reg.name,rho,reps})}return {rows,maxCheck}
}

console.log(JSON.stringify(study(),null,2));
