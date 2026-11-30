// node matrix_moments.js [reps]; ideal Gaussian synthetic study
function run(reps=40){
 const rt=Math.sqrt(2),R=5,N=8,aN=3-4/N;
 const vec=(n,f)=>Array.from({length:n},(_,i)=>f(i)), mat=(n,m,f)=>vec(n,i=>vec(m,j=>f(i,j))), dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0), tr=A=>A[0].map((_,j)=>A.map(r=>r[j])), mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))), mv=(A,x)=>A.map(r=>dot(r,x)), add=(a,b)=>a.map((x,i)=>x+b[i]), sub=(a,b)=>a.map((x,i)=>x-b[i]), mul=(a,k)=>a.map(x=>x*k), outer=(a,b)=>a.map(x=>b.map(y=>x*y)), ma=(A,B)=>A.map((r,i)=>add(r,B[i])), ms=(A,k)=>A.map(r=>mul(r,k)), id=n=>mat(n,n,(i,j)=>+(i===j)), norm=a=>Math.sqrt(dot(a,a)), fn=A=>norm(A.flat());
 function inv(A){let n=A.length,M=A.map((r,i)=>[...r,...id(n)[i]]);for(let j=0;j<n;j++){let k=j;for(let i=j+1;i<n;i++)if(Math.abs(M[i][j])>Math.abs(M[k][j]))k=i;[M[j],M[k]]=[M[k],M[j]];let a=M[j][j];if(Math.abs(a)<1e-11)throw Error("singular");M[j]=mul(M[j],1/a);for(let i=0;i<n;i++)if(i!==j)M[i]=sub(M[i],mul(M[j],M[i][j]));}return M.map(r=>r.slice(n));}
 function chol(A){let n=A.length,L=mat(n,n,()=>0);for(let i=0;i<n;i++)for(let j=0;j<=i;j++){let x=A[i][j]-dot(L[i].slice(0,j),L[j].slice(0,j));L[i][j]=i===j?Math.sqrt(x):x/L[j][j];}return L;}
 function orth(B){let cols=[];for(let x of tr(B)){for(let q of cols)x=sub(x,mul(q,dot(q,x)));let n=norm(x);if(n<1e-9)throw Error("rank deficient");cols.push(mul(x,1/n));}return tr(cols);}
 function symnoise(n,normal){let A=mat(n,n,()=>0);for(let i=0;i<n;i++)for(let j=i;j<n;j++)A[j][i]=A[i][j]=normal()/(i===j?1:rt);return A;}
 const h=x=>[x[0]**2,x[1]**2,rt*x[0]*x[1]], c=(x,y)=>[x[0]*y[0],x[1]*y[1],(x[0]*y[1]+x[1]*y[0])/rt], t=x=>[1,...h(x)];
 const zero=(n,m)=>mat(n,m,()=>0);
 // Identity <U,J>=0, with ||U||F=1.
 const U=zero(4,4);U[1][2]=U[2][1]=1/Math.sqrt(3);U[3][3]=-1/Math.sqrt(3);
 const theta0=[.04,.04,.025,rt*.008],lam0=theta0.slice(1),lambdaOp=(lam0[0]+lam0[1]+Math.hypot(lam0[0]-lam0[1],rt*lam0[2]))/2;
 // Exact contrast-noise covariance from raw blocks, normalized raw release
 // (J/2,b/sqrt2,C/aN,A/aN), unit variance in each coordinate.
 function symAction(theta){return ms(ma(ms(id(theta.length),dot(theta,theta)),outer(theta,theta)),.5);}
 const Vm=ma(ms(id(4),2),ms(ma(symAction(theta0),ms(outer(mv(U,theta0),mv(U,theta0)),-1)),4));
 const Vc=ms(ma(id(3),symAction(lam0)),aN*aN);
 const V=mat(7,7,(i,j)=>i<4&&j<4?Vm[i][j]:i>=4&&j>=4?Vc[i-4][j-4]:0);
 const L=chol(V),Li=inv(L);
 const e1=[1,0],e2=[0,1],p=[1/rt,1/rt],m=[1/rt,-1/rt],z=[0,0];
 const designs={angular:[[e1,.25],[e2,.25],[p,.25],[m,.25]],axis:[[z,.25],[e1,.375],[e2,.375]],sparse:[[z,.8],[e1,.1],[e2,.1]]};
 function rng(seed){let x=seed>>>0;return()=>{x=(x+0x6D2B79F5)>>>0;let t=x;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};}
 let u=rng(71582),v=rng(71583);const normal=f=>Math.sqrt(-2*Math.log(Math.max(1e-16,f())))*Math.cos(2*Math.PI*f());
 function choose(dist){let a=u();for(let [x,p] of dist){a-=p;if(a<=0)return x;}return dist.at(-1)[0];}
 function moments(groups){let J=zero(4,4),C=zero(3,3),b=vec(4,()=>0),A=vec(3,()=>0);for(let g of groups){let n=g.length;if(!n)continue;for(let [x,y] of g){let w=t(x);J=ma(J,outer(w,w));b=add(b,mul(w,y*y));}
 for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){let w=c(g[i][0],g[j][0]);C=ma(C,ms(outer(w,w),2/n));A=add(A,mul(w,2*g[i][1]*g[j][1]/n));}}
 return{J,C,b,A};}
 function contrast(q){return [...sub(q.b,mv(q.J,theta0)),...sub(q.A,mv(q.C,lam0))];}
 function ref(dist,G){let J=zero(4,4),C=zero(3,3);for(let [x,px] of dist){J=ma(J,ms(outer(t(x),t(x)),6*G*px));for(let [y,py] of dist){let w=c(x,y);C=ma(C,ms(outer(w,w),5*G*px*py));}}return {J,C,F:[...J,...C.map(r=>[0,...r])]};}
 function normBound(A){let M=mm(tr(A),A);return Math.sqrt(Math.min(fn(A)**2,Math.max(...M.map(r=>r.reduce((s,x)=>s+Math.abs(x),0)))));}
 function trace(A){return A.reduce((s,r,i)=>s+r[i],0);}
 function psd(theta){let a=theta[1],b=theta[2],d=theta[3]/rt,m=(a+b)/2,q=Math.hypot((a-b)/2,d);let hi=Math.max(0,m+q),lo=Math.max(0,m-q),k=q>1e-15?(hi-lo)/(2*q):0;return [Math.max(0,theta[0]),(hi+lo)/2+k*(a-b)/2,(hi+lo)/2-k*(a-b)/2,k*theta[3]];}
 function loss(est,truth){return [(est[0]-truth[0])**2*R**4,dot(sub(est.slice(1),truth.slice(1)),sub(est.slice(1),truth.slice(1)))*R**4];}
 let result=[],checks={raw:0,score:0,identities:0}; 
 for(let [design,dist] of Object.entries(designs))for(let G of [32,256]){
   let {J,C,F}=ref(dist,G),Q=orth(mm(Li,F)),W=mm(tr(Q),Li),decoder=inv(mm(W,F));
   let Wm=W.map(r=>r.slice(0,4)),Wc=W.map(r=>r.slice(4));
   let direct=Math.min(2,Math.hypot(Math.max(1-theta0[0],theta0[0]+lambdaOp),1+lambdaOp),normBound(Wm)*rt*Math.max(1-theta0[0],theta0[0]+lambdaOp)+normBound(Wc)*aN*(1+lambdaOp));
   let localCov=mm(decoder,tr(decoder));
   for(let rho of [.5,4])for(let alt of [false,true]){
     let truth=alt?[.05,.024,.046,rt*.004]:theta0, risks=mat(3,2,()=>0),paired=vec(2,()=>0),paired2=vec(2,()=>0),clipped=0;
     let Lam=[[truth[1],truth[3]/rt],[truth[3]/rt,truth[2]]],S=chol(Lam);
     for(let rep=0;rep<reps;rep++){
       let groups=[],clip=0,count=0;
       for(let g=0;g<G;g++){let n=4+Math.floor(u()*5),b=mv(S,[normal(u),normal(u)]),rows=[];for(let i=0;i<n;i++){let x=choose(dist),y=dot(x,b)+Math.sqrt(truth[0])*normal(u);clip+=Math.abs(y)>1?1:0;count++;rows.push([x,Math.max(-1,Math.min(1,y))]);}groups.push(rows);}
       clipped+=clip/count/reps;
       let q=moments(groups),s=mv(W,contrast(q));checks.identities=Math.max(checks.identities,Math.abs(q.J.flat().reduce((a,b,i)=>a+b*U.flat()[i],0)));
       let g=vec(4,()=>normal(v)),est=[2,direct,0].map(d=>psd(add(theta0,mv(decoder,add(s,mul(g,d/Math.sqrt(2*rho)))))));
       let ls=est.map(x=>loss(x,truth));for(let j=0;j<3;j++)risks[j]=add(risks[j],mul(ls[j],1/reps));
       let diff=sub(ls[1],ls[0]);paired=add(paired,diff);paired2=add(paired2,diff.map(x=>x*x));
       // Sample a person deletion, check raw and direct change. The last group's final row is deleted.
       let old=groups.at(-1),q1=moments([old]),q0=moments([old.slice(0,-1)]);
       let dJ=ma(q1.J,ms(q0.J,-1)),dC=ma(q1.C,ms(q0.C,-1)),db=sub(q1.b,q0.b),da=sub(q1.A,q0.A);
       let rr=Math.sqrt(fn(dJ)**2/4+dot(db,db)/2+fn(dC)**2/aN**2+dot(da,da)/aN**2);
       let ss=norm(mv(W,sub(contrast(q1),contrast(q0))));
       checks.raw=Math.max(checks.raw,rr/2);checks.score=Math.max(checks.score,ss/direct);if(rr>2+1e-9||ss>direct+1e-9)throw Error("sensitivity");
     }
     let se=paired2.map((x,i)=>Math.sqrt(Math.max(0,(x-paired[i]**2/reps)/(reps*(reps-1)))));
     result.push({design,G,rho,alt,direct,noiseRatio:direct**2/4,linearNoiseRisk:[localCov[0][0],trace(localCov)-localCov[0][0]].map(x=>R**4*x*4/(2*rho)),risks,pairedDifference:mul(paired,1/reps),pairedSE:se,clip:clipped});
   }
 }
 // Exact linear rank counterexamples via determinants of 4x4 J+C, Gaussian elimination.
 function rank(A,tol=1e-9){let M=A.map(r=>r.slice()),i=0;for(let j=0;j<M[0].length&&i<M.length;j++){let k=i;for(let l=i+1;l<M.length;l++)if(Math.abs(M[l][j])>Math.abs(M[k][j]))k=l;if(Math.abs(M[k][j])<tol)continue;[M[k],M[i]]=[M[i],M[k]];for(let l=i+1;l<M.length;l++)M[l]=sub(M[l],mul(M[i],M[l][j]/M[i][j]));i++;}return i;}
 let ranks={};for(let [d,dist] of Object.entries(designs)){let {J,C,F}=ref(dist,1);ranks[d]=[rank(J),rank(C),rank(F)];}
 const segregated=moments([[[e1,0],[e1,0]],[[e2,0],[e2,0]],[[z,0],[z,0]]]);
 ranks.segregated=[rank(segregated.J),rank(segregated.C),rank([...segregated.J,...segregated.C.map(r=>[0,...r])])];
 return {reps,theta0,lambdaOp,ranks,checks,result};
}
console.log(JSON.stringify(run(Number(process.argv[2]||40)),null,2));
