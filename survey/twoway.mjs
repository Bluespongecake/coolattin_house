// Walks the viewer's real body up and down every stair and through every door, both ways. reach.mjs floods cells and cannot see a way that is open in one direction only.
//   cd build; node ../survey/twoway.mjs [name filter]        exit 1 if a stair stops the walker in either direction, or a door does so one way only
import fs from 'fs';import {pathToFileURL} from 'url';
const {open}=await import(pathToFileURL(process.cwd()+'/work/shot.mjs')),M=JSON.parse(fs.readFileSync('work/model.json')),want=process.argv[2]||'';
const KNOWN=/^MY-ST00[12]$|garden steps|WestWing-L3-door-22$|MiddleYard-L1-extdoor-7$|OuterYard/;      // printed, not counted: two yard stairs that do not fit their place and the door beside one (unsure_A.json), the garden steps under a window, a .5 m deep cupboard, the stables
const L=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t],len=(a,b)=>Math.hypot(b[0]-a[0],b[1]-a[1]),R=[];
const fl={};for(const s of M.stairs)(fl[s.name.replace(/ (\d+|lower|upper)$/,'')]??=[]).push(s);                     // flights of one stair, in climbing order
for(const[n,F]of Object.entries(fl)){const P=[];for(const s of F.sort((p,q)=>p.z0-q.z0)){const e=.4/Math.max(len(s.a,s.b),.01);const A=L(s.a,s.b,-e),B=P.at(-1),F0=P.at(-2);if(B){const u=[B[0]-F0[0],B[1]-F0[1]],l=len(F0,B),t=((A[0]-B[0])*u[0]+(A[1]-B[1])*u[1])/l/l;P.push([...L(F0,B,1+t),s.z0]);}P.push([...A,s.z0],[...s.a,s.z0],[...s.b,s.z1],[...L(s.a,s.b,1+e),s.z1]);}R.push([n,'stair',P]);}   // on to and off each flight square, with a square turn on the landing
for(const d of M.doors){const c=L(d.a,d.b,.5),i=L(d.ai,d.bi,.5),t=Math.hypot(...d.out)||1,o=[d.out[0]/t,d.out[1]/t];R.push([d.name,'door',[[c[0]+o[0]*.45,c[1]+o[1]*.45,d.z0],[...c,d.z0],[...i,d.z0],[i[0]-o[0]*.45,i[1]-o[1]*.45,d.z0]]]);}
const o=await open({w:320,h:200});
try{const r=await o.p.evaluate(R=>{app.go(0);const W=app.W,E=app.BODY.eye,V=app.cam.position.clone(),out=[];
 const run=P=>{const s=W.stand(P[0][0],-P[0][1],P[0][2]+.9,{reach:.5,drop:2});if(!s)return'no place to stand';const p=s.clone(),w=V.clone();W.reset(p,true);
  for(let k=1;k<P.length;k++){const last=k===P.length-1;let best=1e9,still=0;for(;;){const dx=P[k][0]-p.x,dy=-P[k][1]-p.z,d=Math.hypot(dx,dy);if(d<(last?.15:.3))break;if(d<best-.01){best=d;still=0;}else if(++still>45){if(last&&d<.45)break;return`stops at ${p.x.toFixed(2)}, ${(-p.z).toFixed(2)}, feet ${(p.y-E).toFixed(2)}`;}
    w.set(dx/d*1.4,0,dy/d*1.4);W.walk(p,w,1/30);W.moveDoors(p,1/30,true);}}
  return Math.abs(p.y-E-P.at(-1)[2])<.6?'':`ends at feet ${(p.y-E).toFixed(2)}, not ${P.at(-1)[2].toFixed(2)}`;};
 const t=performance.now();for(const[n,k,P]of R)out.push([n,k,run(P),run([...P].reverse())]);return[out,performance.now()-t];},R.filter(q=>q[0].includes(want)));
 let bad=0;for(const[n,k,f,b]of r[0]){const fail=k==='stair'?f||b:!f!==!b;bad+=fail&&!KNOWN.test(n)?1:0;if(f||b)console.log(fail?KNOWN.test(n)?'known':'FAIL':'shut',k,n,'|',k==='stair'?'up:':'out to in:',f||'ok','|',k==='stair'?'down:':'in to out:',b||'ok');}
 console.log('routes',r[0].length,'seconds',(r[1]/1000).toFixed(1),'one-way or blocked:',bad);process.exitCode=bad?1:0;
}finally{await o.close();}
