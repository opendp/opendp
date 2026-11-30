// node trajectory_moments.js [reps]; synthetic known-mean trajectory study
function run(reps=32){
const T=8,N=8,R=4*Math.sqrt(T),unit=T/(R*R),dN=3-4/N,rt=Math.sqrt(2);
const ar=(n,f)=>Array.from({length:n},(_,i)=>f(i)),mat=(n,m,f)=>ar(n,i=>ar(m,j=>f(i,j))),I=n=>mat(n,n,(i,j)=>+(i===j)),zero=(n,m)=>mat(n,m,()=>0),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>x*k),tr=A=>A[0].map((_,j)=>A.map(r=>r[j])),mv=(A,x)=>A.map(r=>dot(r,x)),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),ma=(A,B)=>A.map((r,i)=>add(r,B[i])),ms=(A,k)=>A.map(r=>mul(r,k)),outer=(a,b)=>a.map(x=>b.map(y=>x*y)),norm=a=>Math.sqrt(dot(a,a)),fn=A=>norm(A.flat()),clamp=(x,l,h)=>Math.max(l,Math.min(h,x));
function inv(A){let n=A.length,M=A.map((r,i)=>[...r,...I(n)[i]]);for(let j=0;j<n;j++){let k=j;for(let i=j+1;i<n;i++)if(Math.abs(M[i][j])>Math.abs(M[k][j]))k=i;[M[j],M[k]]=[M[k],M[j]];let a=M[j][j];if(Math.abs(a)<1e-13)throw Error("singular");M[j]=mul(M[j],1/a);for(let i=0;i<n;i++)if(i!==j)M[i]=sub(M[i],mul(M[j],M[i][j]));}return M.map(r=>r.slice(n));}
function chol(A){let L=zero(A.length,A.length);for(let i=0;i<A.length;i++)for(let j=0;j<=i;j++){let q=A[i][j]-dot(L[i].slice(0,j),L[j].slice(0,j));L[i][j]=i===j?Math.sqrt(q):q/L[j][j];}return L;}
function rng(seed){let x=seed>>>0;return()=>{x=(x+0x6D2B79F5)>>>0;let t=x;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};}
const normal=f=>Math.sqrt(-2*Math.log(Math.max(1e-16,f())))*Math.cos(2*Math.PI*f());
const sv=A=>[A[0][0],A[1][1],rt*(A[0][1]+A[1][0])/2],sm=v=>[[v[0],v[2]/rt],[v[2]/rt,v[1]]],basis=ar(3,i=>sm(I(3)[i]));
function op(H,J){return tr(basis.map(S=>sv(mm(mm(H,S),J))));}
function symNoise(n,normal){let M=zero(n,n);for(let i=0;i<n;i++)for(let j=i;j<n;j++)M[i][j]=M[j][i]=normal()/(i===j?1:rt);return M;}
function proj(v){let [a,b,c]=v,m=(a+b)/2,q=Math.hypot((a-b)/2,c/rt),hi=clamp(m+q,0,8*unit),lo=clamp(m-q,0,8*unit),k=q>1e-15?(hi-lo)/(2*q):0;return [(hi+lo)/2+k*(a-b)/2,(hi+lo)/2-k*(a-b)/2,k*c];}
function repair(x){return [clamp(x[0],0,8*unit),clamp(x[1],-.95,.95),clamp(x[2],0,8*unit),...proj(x.slice(3))];}
const k=ar(3,l=>(T-l)/T);
const theta0=[unit,.65,.5*unit,.5*unit,.25*unit,rt*.1*unit],lambda0=theta0.slice(3),lambdaOp=(lambda0[0]+lambda0[1]+Math.hypot(lambda0[0]-lambda0[1],rt*lambda0[2]))/2;
const base0=k.map((v,l)=>v*(theta0[0]*theta0[1]**l+theta0[2]+lambda0[0]));
function load(f,design){let u=normal(f);return ar(T,()=>design==="ordinary"?Math.tanh(u+normal(f)):Math.tanh(.7+.08*(u+normal(f))));}
function design(ell){let D=[ar(T,()=>1/Math.sqrt(2*T)),mul(ell,1/Math.sqrt(2*T))],H=mm(D,tr(D));let w=ar(3,l=>[rt/T*ell.slice(0,T-l).reduce((s,x,i)=>s+(x+ell[i+l])/2,0),ell.slice(0,T-l).reduce((s,x,i)=>s+x*ell[i+l],0)/T]); // correction: svec coefficient sqrt(2) times sum average of loadings; physical lambdaoff = sqrt2 covariance.
return {D,H,w};}
function moment(groups){let P=0,w=zero(3,2),q=ar(3,()=>0),C=zero(3,3),a=ar(3,()=>0);
 for(let group of groups){let n=group.length;if(!n)continue;let H=zero(2,2),HH=zero(3,3),s=[0,0],self=zero(2,2);
 for(let [ell,z] of group){let x=design(ell),v=mv(x.D,z);P++;w=ma(w,x.w);q=add(q,ar(3,l=>z.slice(0,T-l).reduce((r,y,j)=>r+y*z[j+l],0)));H=ma(H,x.H);HH=ma(HH,op(x.H,x.H));s=add(s,v);self=ma(self,outer(v,v));}
 C=ma(C,ms(ma(op(H,H),ms(HH,-1)),1/n));a=add(a,mul(sv(ma(outer(s,s),ms(self,-1))),1/n));}
 return {P,w,q,C,a};}
function contrast(m){return [...m.q.map((v,l)=>v-m.P*base0[l]-dot(m.w[l],[lambda0[2],lambda0[1]])),...sub(m.a,mul(mv(m.C,lambda0),2))];}
const V_m=ma(ms(I(3),3+9*(lambda0[1]**2+lambda0[2]**2)),outer(base0,base0));
const V_c=ms(ma(I(3),ms(ma(ms(I(3),dot(lambda0,lambda0)),outer(lambda0,lambda0)),2)),dN*dN);
const V=mat(6,6,(i,j)=>i<3&&j<3?V_m[i][j]:i>=3&&j>=3?V_c[i-3][j-3]:0);
const L=chol(V),Li=inv(L);
const margin=1+theta0[0]+theta0[2]+2*lambdaOp;
const direct=Math.min(Math.sqrt(5),Math.hypot(margin,1+2*lambdaOp));
function ref(des,G){let f=rng(15941),H=zero(2,2),w=zero(3,2);const B=8192;for(let i=0;i<B;i++){let d=design(load(f,des));H=ma(H,ms(d.H,1/B));w=ma(w,ms(d.w,1/B));}
 let P=6*G,C=ms(op(H,H),5*G);
 let F=[...ar(3,l=>[P*k[l]*theta0[1]**l,l===0?0:P*k[l]*theta0[0]*l*theta0[1]**(l-1),P*k[l],P*k[l],P*w[l][1],P*w[l][0]]),...C.map(r=>[0,0,0,...mul(r,2)])];
 return {P,C,w,F};}
function perturb(m,rho,f){let sd=Math.sqrt(5/(2*rho));return {P:m.P+sd*normal(f),w:ma(m.w,mat(3,2,()=>3*sd*normal(f))),q:add(m.q,ar(3,()=>Math.sqrt(3)*sd*normal(f))),C:ma(m.C,ms(symNoise(3,()=>normal(f)),dN*sd)),a:add(m.a,ar(3,()=>dN*sd*normal(f)))};}
function global(m,rho){let P=Math.max(1,m.P),sd=Math.sqrt(5/(2*rho)),ridge=(dN*sd)**2*4+1e-6;let A=ms(m.C,2),lambda=proj(mv(inv(ma(mm(tr(A),A),ms(I(3),ridge))),mv(tr(A),m.a)));
 let y=m.q.map((v,l)=>(v-dot(m.w[l],[lambda[2],lambda[1]]))/(P*k[l])-lambda[0]);let best=[Infinity,0,0,0];for(let j=0;j<=76;j++){let phi=-.95+j*.025,u=ar(3,l=>phi**l),uu=dot(u,u),uv=u.reduce((a,b)=>a+b,0),uy=dot(u,y),vy=y.reduce((a,b)=>a+b,0);let d=3*uu-uv*uv,s=(3*uy-uv*vy)/d,vi=(uu*vy-uv*uy)/d;for(let [a,b] of [[s,vi],[0,vy/3],[uy/uu,0],[0,0]]){a=clamp(a,0,8*unit);b=clamp(b,0,8*unit);let loss=dot(sub(y,add(mul(u,a),[b,b,b])),sub(y,add(mul(u,a),[b,b,b])));if(loss<best[0])best=[loss,a,phi,b];}}
 return [...best.slice(1),...lambda];}
function loss(x,t){return [(x[0]-t[0])**2/unit**2,(x[1]-t[1])**2,(x[2]-t[2])**2/unit**2,dot(sub(x.slice(3),t.slice(3)),sub(x.slice(3),t.slice(3)))/unit**2];}
let data=rng(11829),noise=rng(11830),out=[],checks={raw:0,direct:0,meanIdentity:0},names=["full_local","direct_local","full_global","noiseless_local","noiseless_global"];
for(let des of ["ordinary","collinear"])for(let G of [32,256]){let {F}=ref(des,G),Finv=inv(F);
 let D=mm(Finv,L);let riskNoise=ar(6,i=>dot(D[i],D[i])*5);
 for(let rho of [.1,1,10])for(let alt of [false,true]){
 let truth=alt?[unit,.52,.03*unit,.5*unit,.01*unit,0]:theta0,risk=mat(5,4,()=>0),diff=ar(4,()=>0),diff2=ar(4,()=>0),clip=0;
 let S=chol(sm(truth.slice(3))),sig=Math.sqrt(truth[0]/T),vi=Math.sqrt(truth[2]/T);
 for(let rep=0;rep<reps;rep++){let groups=[],hits=0,total=0;for(let g=0;g<G;g++){let b=mul(mv(S,[normal(data),normal(data)]),1/Math.sqrt(T)),n=4+Math.floor(data()*5),rows=[];for(let i=0;i<n;i++){let ell=load(data,des),v=vi*normal(data),e=sig*normal(data),z=[];for(let t=0;t<T;t++){if(t)e=truth[1]*e+sig*Math.sqrt(1-truth[1]**2)*normal(data);z.push(b[0]+b[1]*ell[t]+v+e);}let a=norm(z);if(a>1){hits++;z=mul(z,1/a);}total++;rows.push([ell,z]);}groups.push(rows);}clip+=hits/total/reps;
 let m=moment(groups),mn=perturb(m,rho,noise),e=contrast(m),en=contrast(mn),delta=sub(en,e),local=c=>repair(add(theta0,mv(Finv,c)));
 let est=[local(en),local(add(e,mul(delta,direct/Math.sqrt(5)))),global(mn,rho),local(e),global(m,1e15)];
 let ls=est.map(x=>loss(x,truth));for(let i=0;i<5;i++)risk[i]=add(risk[i],mul(ls[i],1/reps));let dif=sub(ls[1],ls[0]);diff=add(diff,dif);diff2=add(diff2,dif.map(x=>x*x));
 let g=groups.at(-1),m1=moment([g]),m0=moment([g.slice(0,-1)]),dw=ma(m1.w,ms(m0.w,-1)),dq=sub(m1.q,m0.q),dc=ma(m1.C,ms(m0.C,-1)),da=sub(m1.a,m0.a);
 let raw=Math.sqrt(1+fn(dw)**2/9+dot(dq,dq)/3+fn(dc)**2/dN**2+dot(da,da)/dN**2);
 let dr=norm(mv(Li,sub(contrast(m1),contrast(m0))));checks.raw=Math.max(checks.raw,raw/Math.sqrt(5));checks.direct=Math.max(checks.direct,dr/direct);if(raw>Math.sqrt(5)+1e-9||dr>direct+1e-9)throw Error("radius");
 }
 out.push({des,G,rho,alt,risk,clip,pairedDiff:mul(diff,1/reps),pairedSE:diff2.map((x,i)=>Math.sqrt(Math.max(0,(x-diff[i]**2/reps)/(reps*(reps-1))))),riskNoise});
 }}
return{reps,names,theta0,unit,direct,ratio:direct**2/5,checks,out};
}
console.log(JSON.stringify(run(Number(process.argv[2]||24)),null,2));
