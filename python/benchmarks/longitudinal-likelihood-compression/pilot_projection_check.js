// node pilot_projection_check.js [reps]; diagnostic only, no private estimates
function run(reps=160){
 const T=8, R=4*Math.sqrt(T), N=8, rt=Math.sqrt(2), unit=T/R**2;
 const ar=(n,f)=>Array.from({length:n},(_,i)=>f(i)),mat=(n,m,f)=>ar(n,i=>ar(m,j=>f(i,j))),zero=(n,m)=>mat(n,m,()=>0),I=n=>mat(n,n,(i,j)=>+(i===j)),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>k*x),tr=A=>A[0].map((_,j)=>A.map(r=>r[j])),mv=(A,x)=>A.map(r=>dot(r,x)),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),ma=(A,B)=>A.map((r,i)=>add(r,B[i])),ms=(A,k)=>A.map(r=>mul(r,k)),outer=(a,b)=>a.map(x=>b.map(y=>x*y)),norm=a=>Math.sqrt(dot(a,a)),fn=A=>norm(A.flat()),sym=A=>ms(ma(A,tr(A)),.5);
 const sv=A=>[A[0][0],A[1][1],rt*(A[0][1]+A[1][0])/2],sm=v=>[[v[0],v[2]/rt],[v[2]/rt,v[1]]],basis=ar(3,i=>sm(I(3)[i])),op=(H,J)=>tr(basis.map(S=>sv(mm(mm(H,S),J))));
 function inv(A){let n=A.length,M=A.map((r,i)=>[...r,...I(n)[i]]);for(let j=0;j<n;j++){let k=j;for(let i=j+1;i<n;i++)if(Math.abs(M[i][j])>Math.abs(M[k][j]))k=i;[M[j],M[k]]=[M[k],M[j]];let a=M[j][j];if(Math.abs(a)<1e-12)throw Error("singular");M[j]=mul(M[j],1/a);for(let i=0;i<n;i++)if(i!==j)M[i]=sub(M[i],mul(M[j],M[i][j]));}return M.map(r=>r.slice(n));}
 function rank(A,tol=1e-9){let M=A.map(r=>r.slice()),i=0;for(let j=0;j<M[0].length&&i<M.length;j++){let k=i;for(let l=i+1;l<M.length;l++)if(Math.abs(M[l][j])>Math.abs(M[k][j]))k=l;if(Math.abs(M[k][j])<tol)continue;[M[k],M[i]]=[M[i],M[k]];for(let l=i+1;l<M.length;l++)M[l]=sub(M[l],mul(M[i],M[l][j]/M[i][j]));i++;}return i;}
 function rng(seed){let x=seed>>>0;return()=>{x=(x+0x6D2B79F5)>>>0;let t=x;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};}const normal=f=>Math.sqrt(-2*Math.log(Math.max(1e-16,f())))*Math.cos(2*Math.PI*f());
 let u=rng(930019), truth=[.5,.25,rt*.1],lambda=mul(truth,unit),phi=.65;
 function load(){let a=normal(u);return ar(T,()=>a+normal(u));}
 function get(x){let e=x.map(Math.tanh),L=[ar(T,()=>1/Math.sqrt(2*T)),mul(e,1/Math.sqrt(2*T))];return {e,L,H:mm(L,tr(L))};}
 function accum(groups,shift=[0,0]){
   let G=groups.length,W=0,M=[0,0],Mw=[0,0],S=zero(2,2),Sw=zero(2,2),A=zero(2,2),C=zero(3,3);
   for(let group of groups){let n=group.length,w=n-1,v=[0,0],vv=zero(2,2),H=zero(2,2),HH=zero(3,3);for(let {x,z} of group){let d=get(x),p=add(mv(d.L,z),shift);v=add(v,p);vv=ma(vv,outer(p,p));H=ma(H,d.H);HH=ma(HH,op(d.H,d.H));}let p=mul(v,1/n),P=outer(p,p);W+=w;M=add(M,p);Mw=add(Mw,mul(p,w));S=ma(S,P);Sw=ma(Sw,ms(P,w));A=ma(A,ms(ma(outer(v,v),ms(vv,-1)),1/n));C=ma(C,ms(ma(op(H,H),ms(HH,-1)),1/n));}
   let B=ms(ma(sym(outer(Mw,M)),ms(Sw,-1)),2/(G-2)); B=ma(B,ms(ma(outer(M,M),ms(S,-1)),-W/((G-1)*(G-2))));
   return {A,B,C,W,G,M,Mw,S,Sw,corrected:ma(A,ms(B,-1))};
 }
 function directCross(groups){let n=groups.length,w=groups.map(g=>g.length-1),W=w.reduce((a,b)=>a+b,0),p=groups.map(g=>mul(g.reduce((a,{x,z})=>add(a,mv(get(x).L,z)),[0,0]),1/g.length)),B=zero(2,2);for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(i!==j)B=ma(B,ms(sym(outer(p[i],p[j])),(w[i]+w[j])/(n-2)-W/((n-1)*(n-2))));return B;}
 // Local covariance projection ranks: all marginal derivative tests and cross tests.
 function rows(groups,kind){let out=[];for(let group of groups){let d=group.map(get);for(let i=0;i<d.length;i++){let e=d[i].e;let q=(t,s)=>[phi**Math.abs(t-s),t===s?0:Math.abs(t-s)*phi**(Math.abs(t-s)-1),1,1,e[t]*e[s],(e[t]+e[s])/rt];if(kind==="full"||kind==="projected"){for(let t=0;t<T;t++)for(let s=t;s<T;s++)out.push(q(t,s));}else for(let l=0;l<3;l++){let z=ar(6,()=>0);for(let t=0;t<T-l;t++)z=add(z,q(t,t+l));out.push(z);}
 for(let j=i+1;j<d.length;j++){let a=d[i],b=d[j];if(kind==="full")for(let t=0;t<T;t++)for(let s=0;s<T;s++)out.push([0,0,0,1,a.e[t]*b.e[s],(a.e[t]+b.e[s])/rt]);else{for(let k=0;k<3;k++){let z=op(a.H,b.H)[k];out.push([0,0,0,...z]);out.push([0,0,0,...op(b.H,a.H)[k]]);}}}}}return out;}
 // A single person per institution has no cross tests. Varying loading can identify shared slope/cross,
 // but shared and individual intercept are exactly confounded.
 const designOrd=ar(4,()=>ar(4,()=>load())), designConstant=ar(4,()=>ar(4,()=>ar(T,()=>.5))),designSingleton=ar(4,()=>[load()]);
 let ranks={};for(let [name,g] of Object.entries({ordinary:designOrd,constant:designConstant,singleton:designSingleton})){ranks[name]=["full","projected","lags"].map(k=>rank(rows(g,k)));}
 let results=[],checks={translation:0,accumulation:0,rowSum:0};
 for(let G of [32,128])for(let shift of [0,.6,1.2])for(let clipped of [false,true]){
  let sum=[0,0,0],cor=[0,0,0],sq=[0,0],diff=0,diff2=0,clip=0,den=0;
  for(let rep=0;rep<reps;rep++){let groups=[];for(let g=0;g<G;g++){let b0=Math.sqrt(.5)*normal(u),b1=.1/Math.sqrt(.5)*b0/Math.sqrt(.5)+Math.sqrt(.25-.1**2/.5)*normal(u); // covariance .1
    let n=4+Math.floor(u()*5),rows=[];for(let i=0;i<n;i++){let x=load(),d=get(x),v=Math.sqrt(.5)*normal(u),e=normal(u),z=[];let mean=x.reduce((a,b)=>a+b,0)/T;
    for(let t=0;t<T;t++){if(t)e=phi*e+Math.sqrt(1-phi**2)*normal(u);let m=shift*(1+.5*mean+.4*(t-3.5)/Math.sqrt(5.25)*(x[t]-mean));z.push((b0+b1*d.e[t]+v+e+m)/R);}let r=norm(z);clip+=r>1;den++;if(clipped&&r>1)z=mul(z,1/r);rows.push({x,z});}groups.push(rows);}
   let m=accum(groups),decoder=inv(ms(m.C,2)),a=mul(mv(decoder,sv(m.A)),1/unit),b=mul(mv(decoder,sv(m.corrected)),1/unit);sum=add(sum,a);cor=add(cor,b);
   let l0=dot(sub(a,truth),sub(a,truth)),l1=dot(sub(b,truth),sub(b,truth));sq=add(sq,[l0,l1]);diff+=l1-l0;diff2+=(l1-l0)**2;
   if(rep<2){checks.translation=Math.max(checks.translation,fn(ma(accum(groups,[.31,-.19]).corrected,ms(m.corrected,-1))));checks.accumulation=Math.max(checks.accumulation,fn(ma(directCross(groups),ms(m.B,-1))));}
  }
  results.push({G,shift,clipped,mean:mul(sum,1/reps),correctedMean:mul(cor,1/reps),mse:mul(sq,1/reps),paired:diff/reps,se:Math.sqrt(Math.max(0,(diff2-diff**2/reps)/(reps*(reps-1)))),clip:clip/den});
 }
 return {reps,ranks,checks,truth,results};
}
console.log(JSON.stringify(run(Number(process.argv[2]||160)),null,2));
