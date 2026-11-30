// node centered_cross.js [reps]; ideal Gaussian shared covariance-only diagnostic
function run(reps=48){
 const T=8,N=8,R=4*Math.sqrt(T),unit=T/R**2,rt=Math.sqrt(2),d=3-4/N;
 const arr=(n,f)=>Array.from({length:n},(_,i)=>f(i)),mat=(n,m,f)=>arr(n,i=>arr(m,j=>f(i,j))),zero=(n,m)=>mat(n,m,()=>0),I=n=>mat(n,n,(i,j)=>+(i===j)),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>k*x),tr=A=>A[0].map((_,j)=>A.map(r=>r[j])),mv=(A,x)=>A.map(r=>dot(r,x)),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),ma=(A,B)=>A.map((r,i)=>add(r,B[i])),ms=(A,k)=>A.map(r=>mul(r,k)),outer=(a,b)=>a.map(x=>b.map(y=>x*y)),norm=a=>Math.sqrt(dot(a,a)),fn=A=>norm(A.flat()),sym=A=>ms(ma(A,tr(A)),.5),clamp=(x,l,h)=>Math.max(l,Math.min(x,h));
 const sv=A=>[A[0][0],A[1][1],rt*(A[0][1]+A[1][0])/2],sm=v=>[[v[0],v[2]/rt],[v[2]/rt,v[1]]],basis=arr(3,i=>sm(I(3)[i])),op=(H,J)=>tr(basis.map(S=>sv(mm(mm(H,S),J))));
 function inv(A){let n=A.length,M=A.map((r,i)=>[...r,...I(n)[i]]);for(let j=0;j<n;j++){let k=j;for(let i=j+1;i<n;i++)if(Math.abs(M[i][j])>Math.abs(M[k][j]))k=i;[M[j],M[k]]=[M[k],M[j]];let a=M[j][j];if(Math.abs(a)<1e-14)throw Error("singular");M[j]=mul(M[j],1/a);for(let i=0;i<n;i++)if(i!==j)M[i]=sub(M[i],mul(M[j],M[i][j]));}return M.map(r=>r.slice(n));}
 function rng(seed){let x=seed>>>0;return()=>{x=(x+0x6D2B79F5)>>>0;let t=x;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};}const normal=f=>Math.sqrt(-2*Math.log(Math.max(1e-16,f())))*Math.cos(2*Math.PI*f());
 function proj(v){let [a,b,c]=v,m=(a+b)/2,q=Math.hypot((a-b)/2,c/rt),hi=clamp(m+q,0,4),lo=clamp(m-q,0,4),k=q>1e-15?(hi-lo)/(2*q):0;return [(hi+lo)/2+k*(a-b)/2,(hi+lo)/2-k*(a-b)/2,k*c];}
 function accum(groups){let A=zero(2,2),C=zero(3,3),S=[0,0],W=0;
 for(let group of groups){let n=group.length;if(!n)continue;let p=[0,0],H=zero(2,2),a=zero(2,2),c=zero(3,3);for(let {v,h} of group){a=ma(a,ms(sym(outer(p,v)),2));c=ma(c,ma(op(H,h),op(h,H)));p=add(p,v);H=ma(H,h);}
 A=ma(A,ms(a,1/n));C=ma(C,ms(c,1/n));S=add(S,mul(p,(n-1)/n));W+=n-1;}
 return {A,C,S,W,Q:W?ma(A,ms(outer(S,S),-1/W)):A};}
 function noiseSym(f){let a=zero(3,3);for(let i=0;i<3;i++)for(let j=i;j<3;j++)a[i][j]=a[j][i]=normal(f)/(i===j?1:rt);return a;}
 function fit(a,C,rho){let X=ms(C,2),ridge=4*d*d/rho+1e-6;return proj(mul(mv(inv(ma(mm(tr(X),X),ms(I(3),ridge))),mv(tr(X),a)),1/unit));}
 let data=rng(82947),noise=rng(82948),truth=[.5,.25,rt*.1],results=[],checks={center:0,raw:0,translation:0};
 for(let G of [32,128])for(let rho of [.1,1,10])for(let shift of [0,.6,1.2]){
 let losses=arr(4,()=>0),diff=0,diff2=0,clipped=0;
 for(let rep=0;rep<reps;rep++){let groups=[],hits=0,total=0;for(let g=0;g<G;g++){let a=Math.sqrt(.5)*normal(data),b=.2*a+Math.sqrt(.23)*normal(data),n=4+Math.floor(data()*5),rows=[];for(let i=0;i<n;i++){let u=normal(data),x=arr(T,()=>u+normal(data)),ell=x.map(Math.tanh),xbar=x.reduce((s,v)=>s+v,0)/T,L=[arr(T,()=>1/Math.sqrt(2*T)),mul(ell,1/Math.sqrt(2*T))],h=mm(L,tr(L)),v=Math.sqrt(.5)*normal(data),e=normal(data),z=[];for(let t=0;t<T;t++){if(t)e=.65*e+Math.sqrt(1-.65**2)*normal(data);z.push((a+b*ell[t]+v+e+shift*(1+.5*xbar+.4*(t-3.5)/Math.sqrt(5.25)*(x[t]-xbar)))/R);}let zn=norm(z);if(zn>1){z=mul(z,1/zn);hits++;}total++;rows.push({v:mv(L,z),h});}groups.push(rows);}
 clipped+=hits/total/reps;
 let m=accum(groups),sd=1/Math.sqrt(rho),C=ma(m.C,ms(noiseSym(noise),d*sd)),g=arr(3,()=>normal(noise));let aa=sv(m.A),qq=sv(m.Q);
 let est=[fit(add(aa,mul(g,d*sd)),C,rho),fit(add(qq,mul(g,(d+3)*sd)),C,rho),fit(aa,m.C,1e15),fit(qq,m.C,1e15)];
 let ls=est.map(x=>dot(sub(x,truth),sub(x,truth)));for(let k=0;k<4;k++)losses[k]+=ls[k]/reps;let dd=ls[1]-ls[0];diff+=dd;diff2+=dd*dd;
 let g0=groups.at(-1),m1=accum(groups),m0=accum([...groups.slice(0,-1),g0.slice(0,-1)]);let dc=fn(ma(m1.Q,ms(m0.Q,-1)))/(d+3),da=fn(ma(m1.A,ms(m0.A,-1)))/d;checks.center=Math.max(checks.center,dc);checks.raw=Math.max(checks.raw,da);if(dc>1+1e-9||da>1+1e-9)throw Error("radius");
 if(rep===0){let shifted=groups.map(g=>g.map(({v,h})=>({v:add(v,[.3,-.4]),h})));checks.translation=Math.max(checks.translation,fn(ma(accum(shifted).Q,ms(m.Q,-1))));}
 }
 results.push({G,rho,shift,losses,paired:diff/reps,se:Math.sqrt(Math.max(0,(diff2-diff**2/reps)/(reps*(reps-1)))),clipped});
 }
 return {reps,truth,checks,results};
}
console.log(JSON.stringify(run(Number(process.argv[2]||48)),null,2));
