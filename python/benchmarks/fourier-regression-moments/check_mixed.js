// Ideal Gaussian research diagnostic. Run node check_mixed.js
function experiment(){
 let state=291135; const u=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return(state+.5)/4294967296}, norm=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());
 const mat=n=>Array.from({length:n},()=>Array(n).fill(0)), sum=a=>a.reduce((s,x)=>s+x,0), mean=a=>sum(a)/a.length, pc=a=>{let s=0;while(a){s+=a&1;a>>>=1}return s}, char=(a,z)=>pc(a&z)%2?-1:1;
 function noise(d,s){let m=mat(d);for(let i=0;i<d;i++)for(let j=i;j<d;j++)m[i][j]=m[j][i]=norm()*s/(i===j?1:Math.sqrt(2));return m}
 function solve(G,h,floor,alpha){let d=h.length,A=G.map(r=>r.slice()),V=mat(d);for(let i=0;i<d;i++)V[i][i]=1;
 for(let it=0;it<100*d*d;it++){let i=0,j=1;for(let a=0;a<d;a++)for(let b=a+1;b<d;b++)if(Math.abs(A[a][b])>Math.abs(A[i][j])){i=a;j=b}if(Math.abs(A[i][j])<1e-8)break;
 let t=.5*Math.atan2(2*A[i][j],A[j][j]-A[i][i]),c=Math.cos(t),s=Math.sin(t),aa=A[i][i],bb=A[j][j],ab=A[i][j];for(let k=0;k<d;k++)if(k!==i&&k!==j){let x=A[k][i],y=A[k][j];A[k][i]=A[i][k]=c*x-s*y;A[k][j]=A[j][k]=s*x+c*y}A[i][i]=c*c*aa-2*c*s*ab+s*s*bb;A[j][j]=s*s*aa+2*c*s*ab+c*c*bb;A[i][j]=A[j][i]=0;for(let k=0;k<d;k++){let x=V[k][i],y=V[k][j];V[k][i]=c*x-s*y;V[k][j]=s*x+c*y}}
 let b=Array(d).fill(0);for(let k=0;k<d;k++){let z=sum(V.map((r,i)=>r[k]*h[i]))/(Math.max(A[k][k],floor)+alpha);for(let i=0;i<d;i++)b[i]+=z*V[i][k]}return b}
 const d=2, failure=.05, b=.08, alpha=1, names=["clean","staging","fusion","balanced","local","known_design","null","fusion_common_floor","balanced_common_floor","local_common_floor"], rows=[];
 for(let F of [[0,1,2,3],[0,1,2,4]]){
 let k=F.length,D=d*k,S=[...new Set(F.flatMap(a=>F.map(c=>a^c)))].sort((a,b)=>a-b),m=S.map(s=>sum(F.flatMap(a=>F.map(c=>+((a^c)===s))))),ix=F.map(a=>F.map(c=>S.indexOf(a^c)));
 if(sum(m)!==k*k)throw Error("multiplicity");
 for(let prob of [.5,.75])for(let n of [100,500])for(let rho of [.1,1]){
  let sourceScale=k/Math.sqrt(rho), sourceFloor=sourceScale*Math.min(Math.sqrt(2*D)+Math.sqrt(-2*Math.log(failure)),Math.sqrt((D+1)*Math.log(D/failure)));
  let alloc=[{g:m.map(a=>rho*a/(k*k)),h:rho/k},{g:m.map(a=>rho*Math.sqrt(a)/sum(m.map(Math.sqrt))),h:rho/k}];
  let w=m.map(a=>b*b*a*d*(d+1)/2),den=sum(w.map(Math.sqrt))+k*Math.sqrt(d);
  alloc.push({g:w.map(a=>2*rho*Math.sqrt(a)/den),h:2*rho*Math.sqrt(d)/den});
  for(let a of alloc){if(Math.abs(sum(a.g)+k*a.h-2*rho)>1e-10)throw Error("calibration");a.floor=Math.sqrt((d+1)*Math.max(...ix.map(row=>sum(row.map(i=>1/a.g[i]))))*Math.log(2*D/failure));}
  let C=F.flatMap((a,i)=>Array.from({length:d},(_,l)=>F.flatMap((c,j)=>Array.from({length:d},(_,r)=>l===r?.25*Math.pow(1-2*prob,pc(a^c)):0))));
  let out=names.map(()=>[]);for(let rep=0;rep<180;rep++){
   let beta=Array.from({length:D},()=>u()<.5?-b:b),Gs=S.map(()=>mat(d)),h=Array(D).fill(0);
   for(let i=0;i<n;i++){let z=0;for(let j=0;j<3;j++)if(u()<prob)z|=1<<j;let a=u()*2*Math.PI,r=Math.sqrt(u()),x=[r*Math.cos(a),r*Math.sin(a)],v=F.flatMap(f=>x.map(t=>t*char(f,z))),y=u()<(1+sum(v.map((t,j)=>t*beta[j])))/2?1:-1;
    for(let j=0;j<S.length;j++)for(let l=0;l<d;l++)for(let r=0;r<d;r++)Gs[j][l][r]+=char(S[j],z)*x[l]*x[r];for(let j=0;j<D;j++)h[j]+=v[j]*y}
   const expand=G=>Array.from({length:D},(_,i)=>Array.from({length:D},(_,j)=>G[ix[Math.floor(i/d)][Math.floor(j/d)]][i%d][j%d]));
   let G=expand(Gs),raw=noise(D,sourceScale),hc=h.map(()=>norm()),blockNoise=S.map(()=>noise(d,1));
   let fits=[solve(G,h,1e-9,alpha),solve(G.map((row,i)=>row.map((v,j)=>v+raw[i][j])),h.map((v,i)=>v+Math.sqrt(k/rho)*hc[i]),sourceFloor,alpha)];
   for(let a of alloc){let q=Gs.map((M,i)=>M.map((row,j)=>row.map((v,l)=>v+blockNoise[i][j][l]/Math.sqrt(a.g[i]))));fits.push(solve(expand(q),h.map((v,i)=>v+hc[i]/Math.sqrt(a.h)),a.floor,alpha))}
   fits.push(solve(C.map(row=>row.map(x=>n*x)),h.map((v,i)=>v+Math.sqrt(k/(2*rho))*hc[i]),1e-9,alpha));
   fits.push(Array(D).fill(0));for(let a of alloc){let q=Gs.map((M,i)=>M.map((row,j)=>row.map((v,l)=>v+blockNoise[i][j][l]/Math.sqrt(a.g[i]))));fits.push(solve(expand(q),h.map((v,i)=>v+hc[i]/Math.sqrt(a.h)),sourceFloor,alpha))}
   for(let i=0;i<fits.length;i++){let e=fits[i].map((v,j)=>v-beta[j]);out[i].push(sum(e.map((v,j)=>v*sum(C[j].map((x,l)=>x*e[l])))))}
  }
  let delta=out[3].map((v,i)=>v-out[1][i]),md=mean(delta);
  rows.push({F:F.join(","),prob,n,rho,q:S.length,mse:out.map(mean),floors:[sourceFloor,...alloc.map(a=>a.floor)],balancedMinusStaging:md,se:Math.sqrt(mean(delta.map(v=>(v-md)**2))/(delta.length-1))})
 }
 }
 return {names,rows}
}
console.log(JSON.stringify(experiment(),null,2));
