import fs from 'node:fs';
import {G, gamma, alpha, theta, raw, noise, pilot, bounds, decode, reject, normal, clip} from './inference.mjs';
// Joint norm confidence event (per fold) and direct contrast.
function chiBound(d,p){const t=Math.log(1/p);return d+2*Math.sqrt(d*t)+2*t;}
function joint(p,cell,rho){
 // One joint event for both folds: each failure gamma/4.
 const q=Math.sqrt(chiBound(4*G,gamma/4)/rho);
 const s=.5*Math.sqrt(chiBound(3*G,gamma/4));
 let op=0,lin2=0,L=0;
 for(let j=0;j<G;j++){
  const [[n0],[n1]]=cell[j],l0=n0-q,l1=n1-q,lc=l0+l1;
  if(Math.min(l0,l1)<=0||Math.min(n0,n1)<1)return Infinity;
  const {e}=p[j],m=clip(n1/(n0+n1),0,1);
  L=Math.max(L,1/lc+.5/Math.min(l0,l1));
  const a=1/(G*e*Math.sqrt(l1)),b=1/(G*(1-e)*Math.sqrt(l0));
  op=Math.max(op,Math.hypot(a,b)/Math.sqrt(lc));
  lin2+=(e-m)**2*(a*a+b*b);
 }
 const radius=s+q*Math.sqrt(L);
 // max |bilinear + clipping-linear| over the joint Euclidean ball.
 // Elementary upper bound; no numerical optimization needed.
 return .5*op*radius*radius+Math.sqrt(lin2)*radius;
}
function pooled(f){return f[0].map((g,j)=>g.map((d,k)=>d.map((v,l)=>v+f[1][j][k][l])));}
function contrast(cell,rho,level=.05){
 // Noise variance 1/rho per coordinate. For pooled fold releases
 // rho here is effective precision rho_total/2. Alternative one-shot
 // pooled release has precision rho_total.
 const q=Math.sqrt(chiBound(2*G,level/2)/rho);
 let estimate=0,w2=0,w4=0,v0=0;
 for(let j=0;j<G;j++)for(let d=0;d<2;d++){
  const [n,s]=cell[j][d];
  if(n<=q)return [-1,1];
  const w=(d?1:-1)/(G*n);
  estimate+=w*s/2;w2+=w*w;w4+=w**4;v0+=w*w*n;
 }
 const varProxy=(v0+q*Math.sqrt(w4)+w2/rho)/4;
 const radius=Math.sqrt(2*varProxy*Math.log(4/level))+.5*q*Math.sqrt(w2);
 return [clip(estimate-radius,-1,1),clip(estimate+radius,-1,1)];
}
function runJoint(){
 const results=[],reps=120,grid=Array.from({length:401},(_,i)=>-1+i/200);
 for(const n of [512,4096,32768])for(const overlap of [.1,.3])for(const rho of [.25,2]){
  const labels=['box-reuse','joint-reuse','contrast-reuse','contrast-one-shot','contrast-nonprivate'],acc=labels.map(()=>[0,0,0,0]);let boxes=0,joints=0,jfinite=0,jgood=0;
  for(let i=0;i<reps;i++){
   const f=raw(n,overlap),z=f.map(a=>a.map(b=>b.map(c=>c.map(()=>normal())))),nr=noise(f,rho,z),p=nr.map((_,j)=>pilot(nr[1-j],rho)),r=p.map(x=>bounds(x,overlap));
   const j=p.map((x,k)=>joint(x,nr[1-k],rho));boxes+=r.reduce((s,x)=>s+Math.max(Math.abs(x.low),Math.abs(x.high))/2,0);
   for(let k=0;k<2;k++){if(Number.isFinite(j[k])){joints+=j[k];jfinite++;}jgood+=+(Math.abs(r[k].actual)<=j[k]);}
   const box=nr.map((x,k)=>({...decode(x,p[k],r[k],rho),range:r[k]}));
   // When a lower count is zero, use universal score bias range
   // (actual ATE in [-1,1], pseudo-outcome in [c-r,c+r]).
   const jr=r.map((x,k)=>({...x,low:Number.isFinite(j[k])?-j[k]:x.c-x.r-1,high:Number.isFinite(j[k])?j[k]:x.c+x.r+1}));
   const jf=nr.map((x,k)=>({...decode(x,p[k],jr[k],rho),range:jr[k]}));
   const one=pooled(f).map((g,j)=>g.map((d,k)=>d.map((v,l)=>v+(z[0][j][k][l]+z[1][j][k][l])/Math.sqrt(2*rho))));
   const ints=[contrast(pooled(nr),rho/2),contrast(one,rho),contrast(pooled(f),Infinity)];
   for(let k=0;k<labels.length;k++){
    let width,cover,whole,empty;
    if(k<2){const test=mu=>!reject(k===0?box:jf,mu,'cert',alpha);const v=grid.filter(test);width=v.length?v[v.length-1]-v[0]:0;cover=test(theta);whole=v.length===grid.length;empty=!v.length;}
    else {const [l,h]=ints[k-2];width=h-l;cover=l<=theta&&theta<=h;whole=l===-1&&h===1;empty=false;}
    const a=acc[k];a[0]+=+cover;a[1]+=width;a[2]+=+whole;a[3]+=+empty;
   }
  }
  labels.forEach((method,k)=>{const a=acc[k];results.push({n,overlap,rho,method,coverage:a[0]/reps,width:a[1]/reps,whole:a[2]/reps,empty:a[3]/reps,boxBound:boxes/reps,jointFiniteBound:jfinite?joints/jfinite:null,jointFinite:jfinite/(2*reps),jointGood:jgood/(2*reps)});});
 }
 return {seed:728105,reps,results};
}
function testJoint(){
 const f=raw(400,.3),p=pilot(f[0],Infinity);
 const bound=joint(p,f[0],Infinity),r=bounds(p,.3);
 if(!(Math.abs(r.actual)<=bound))throw Error('joint certificate smoke check');
 const ci=contrast(pooled(f),Infinity);if(ci[0]>ci[1])throw Error('contrast interval');
 const z=Array.from({length:G},()=>[[0,0,0],[0,0,0]]);
 if(contrast(z,1).join(',')!=='-1,1')throw Error('zero count fallback');
 return 'joint certificate and contrast smoke checks passed';
}
if(process.argv.includes('--test'))console.log(testJoint());
else fs.writeFileSync('joint-results.json',JSON.stringify(runJoint(),null,2)+'\n');
