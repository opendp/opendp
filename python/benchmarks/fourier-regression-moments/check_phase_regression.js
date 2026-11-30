// Ideal Gaussian research diagnostic; run node check_phase_regression.js
function experiment(){
 let seed=291136;const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296},gauss=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u()),clip=(x,b)=>Math.max(-b,Math.min(b,x)),mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
 const B=1.5, L=5, ts=[.25,.5], bounds=[1,3,6,12], names=["null","raw","phase_clean_.25","phase_.25","phase_.5",...bounds.map(x=>"source_clip_"+x),"pilot_clip_1","pilot_clip_3","clean_clip_3","pilot_clip_6","pilot_clip_12","phase_clean_.5"],rows=[];
 function momentRatio(q,s){
  let a=0,b=0,c=0,d=0,p=1;
  for(let j=0;j<=L;j++){if(j%4===0){a+=p*q[j];c+=p*q[j+1]}else if(j%4===1){b+=p*q[j];d+=p*q[j+1]}else if(j%4===2){a-=p*q[j];c-=p*q[j+1]}else{b-=p*q[j];d-=p*q[j+1]}p*=s/(j+1)}
  return (d*a-c*b)/Math.max(a*a+b*b,1e-12);
 }
 function decode(q,C,t,n0){let R=(C[3]*C[0]-C[2]*C[1])/Math.max(C[0]**2+C[1]**2,(.05*n0)**2);let best=Infinity,est=0;for(let i=0;i<=150;i++){let b=-B+2*B*i/150,d=Math.abs(momentRatio(q,t*b)-R);if(d<best){best=d;est=b}}return est}
 function phaseNoise(q,C,t,rho,g,h){let a=[1];for(let j=1;j<=L;j++)a.push(a[j-1]*t*B/j);let w=q.map((_,j)=>(a[j]||0)+(a[j-1]||0)),W=w.reduce((s,x)=>s+x,0);let p=w.map(x=>rho*x/W);if(Math.abs(p.reduce((s,x)=>s+x,0)+rho-2*rho)>1e-10)throw Error("privacy");return [q.map((x,j)=>x+g[j]/Math.sqrt(p[j])),C.map((x,j)=>x+h[j]*Math.sqrt(2/rho))]}
 function source(q,Y,cap,rho,g){ // q=[n,sum x,sum x²], Y=[sum clipped y,sum x clipped y]
  let n=q[0],sx=q[1],xx=q[2],sy=Y[0],xy=Y[1],floor=0;
  if(rho!==Infinity){let s=1/Math.sqrt(rho),common=Math.sqrt(2)*g[0]*s,diff=Math.sqrt(2/11)*g[1]*s;n+=common+diff;xx+=common-diff;sx+=Math.sqrt(2)*s*g[2];sy+=Math.sqrt(2)*s*cap*g[3];xy+=Math.sqrt(2)*s*cap*g[4];floor=2*s*Math.min(2+Math.sqrt(-2*Math.log(.05)),Math.sqrt(3*Math.log(2/.05)))}
  let tr=(xx+n)/2,delta=(xx-n)/2,r=Math.hypot(delta,sx),hi=Math.max(tr+r,floor,1e-10),lo=Math.max(tr-r,floor,1e-10);let a=(hi+lo)/2,b=(hi-lo)/2,xx2=a+(r?b*delta/r:0),n2=a-(r?b*delta/r:0),sx2=r?b*sx/r:0;return clip((n2*xy-sx2*sy)/Math.max(xx2*n2-sx2*sx2,1e-10),B)
 }
 for(let skew of [false,true])for(let sigma of [.5,2])for(let shift of [0,4])for(let n of [200,1000])for(let rho of [.1,1]){
  let out=names.map(()=>[]),dif=[];for(let rep=0;rep<160;rep++){
   let beta=u()<.5?-1:1,q=Array(L+2).fill(0),Cs=ts.map(()=>Array(4).fill(0)),Ys=bounds.map(()=>[0,0]),raw=[0,0],data=[],sumPilot=0;
   for(let i=0;i<n;i++){let v=u(),x=2*(skew?v*v:v)-1,y=shift+beta*x+sigma*gauss();data.push([x,y]);let a=1;for(let j=0;j<q.length;j++){q[j]+=a;a*=x}for(let k=0;k<ts.length;k++){let c=Math.cos(ts[k]*y),s=Math.sin(ts[k]*y);Cs[k][0]+=c;Cs[k][1]+=s;Cs[k][2]+=x*c;Cs[k][3]+=x*s}raw[0]+=y;raw[1]+=x*y;sumPilot+=clip(y,12);for(let k=0;k<bounds.length;k++){let z=clip(y,bounds[k]);Ys[k][0]+=z;Ys[k][1]+=x*z}}
   let g=q.map(()=>gauss()),h=Array.from({length:4},gauss),gSource=Array.from({length:5},gauss),pilotNoise=[gauss(),gauss()],rp=rho/4,center=clip((sumPilot+12*pilotNoise[0]/Math.sqrt(rp))/Math.max(q[0]+pilotNoise[1]/Math.sqrt(rp),n*.25),12);
   // n in the lower floor is a public planned sample size, not read from the protected count.
   let fit=[0,source(q,raw,1,Infinity,gSource),decode(q,Cs[0],ts[0],n)];
   for(let k=0;k<ts.length;k++){let [Q,C]=phaseNoise(q,Cs[k],ts[k],rho,g,h);fit.push(decode(Q,C,ts[k],n))}
   for(let k=0;k<bounds.length;k++)fit.push(source(q,Ys[k],bounds[k],rho,gSource));
   for(let cap of [1,3]){let Y=[0,0];for(let [x,y] of data){let z=clip(y-center,cap);Y[0]+=z;Y[1]+=x*z}fit.push(source(q,Y,cap,rho-rp,gSource))}
   fit.push(source(q,Ys[1],3,Infinity,gSource));
   for(let cap of [6,12]){let Y=[0,0];for(let [x,y] of data){let z=clip(y-center,cap);Y[0]+=z;Y[1]+=x*z}fit.push(source(q,Y,cap,rho-rp,gSource))}
   fit.push(decode(q,Cs[1],ts[1],n));
   for(let j=0;j<fit.length;j++)out[j].push((fit[j]-beta)**2);
  }
  let d=out[3].map((x,i)=>x-out[10][i]),md=mean(d);rows.push({skew,sigma,shift,n,rho,mse:out.map(mean),phase25MinusPilot3:md,se:Math.sqrt(mean(d.map(x=>(x-md)**2))/(d.length-1)),comparisons:[[4,10],[3,12],[4,12]].map(([a,b])=>{let e=out[a].map((x,i)=>x-out[b][i]),m=mean(e);return {a,b,diff:m,se:Math.sqrt(mean(e.map(x=>(x-m)**2))/(e.length-1))}})})
 }
 // Deterministic Taylor ratio check on an exact discrete empirical design, independent of private simulation.
 let maxErr=0;for(let i=0;i<100;i++){let x=Array.from({length:20},()=>2*u()-1),q=Array.from({length:L+2},(_,j)=>x.reduce((s,v)=>s+v**j,0)),s=.75*(2*u()-1),a=0,b=0,c=0,d=0;for(let v of x){a+=Math.cos(s*v);b+=Math.sin(s*v);c+=v*Math.cos(s*v);d+=v*Math.sin(s*v)}maxErr=Math.max(maxErr,Math.abs(momentRatio(q,s)-(d*a-c*b)/(a*a+b*b)))}
 let invariant=0;for(let i=0;i<100;i++){let q=[1000,10,333,4,200,2,142].map(x=>x+gauss()),C=[800,200,10,100].map(x=>x+gauss()),theta=40*u()-20,rot=(a,b)=>[Math.cos(theta)*a-Math.sin(theta)*b,Math.sin(theta)*a+Math.cos(theta)*b],D=[...rot(C[0],C[1]),...rot(C[2],C[3])];invariant=Math.max(invariant,Math.abs(decode(q,C,.5,1000)-decode(q,D,.5,1000)))}
 return {names,rows,maxErr,invariant}
}
console.log(JSON.stringify(experiment(),null,2));
