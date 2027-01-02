// Can every room be walked to from every other room, indoors? Floods the real viewer's walkable space from the entrance hall with the player's own body
// (doors stand open), then lists the rooms it never reached and what stood in the way.
//   cd build; node ../survey/reach.mjs [out.json]        exit 1 if a room that must be reachable is not
import fs from 'fs';import {pathToFileURL} from 'url';
const {open}=await import(pathToFileURL(process.cwd()+'/work/shot.mjs'));
const o=await open({w:320,h:200}),{p}=o;
try{
 const r=await p.evaluate(()=>{
  app.go(0);const W=app.W,B=app.BODY,S=.1,rooms=app.R().rooms,EYE=B.eye,cam=app.cam.position.clone();const shutDoors=W.doors.filter(l=>/ext$/.test(l.node?.name||''));W.doors.length=0;W.doors.push(...shutDoors);          // outside doors stay shut: indoors only
  const pip=(q,x,y)=>{let c=false;for(let i=0,j=q.length-1;i<q.length;j=i++){const[a,b]=q[i],[d,e]=q[j];if((b>y)!==(e>y)&&x<(d-a)*(y-b)/(e-b)+a)c=!c;}return c;};
  const at=(x,y,z)=>rooms.findIndex(r=>z>r.z0-.75&&z<r.z1-1&&pip(r.poly,x,y));
  const up=cam.clone().set(0,1,0),o0=cam.clone(),near=(x,y,z)=>!!W.cast(o0.set(x,z+1.7,-y),up,16);         // indoors = something overhead
  const v=cam.clone(),seen=new Map(),zs=new Map(),K=(i,j,z)=>i+','+j+','+Math.round(z/.5);
  const flood=(x,y,z,id)=>{const f0=W.floor(x,-y,z);const Q=[[Math.round(x/S),Math.round(y/S),f0]];seen.set(K(Q[0][0],Q[0][1],f0),id);zs.set(K(Q[0][0],Q[0][1],f0),f0);let n=0;const hit=new Set();
   while(Q.length){const[i,j,f]=Q.pop();n++;const m=at(i*S,j*S,f+.1);if(m>=0)hit.add(m);
    for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const I=i+a,J=j+b,X=I*S,Y=J*S;const g=W.floor(X,-Y,f);if(g<-900||Math.abs(g-f)>B.step)continue;const k=K(I,J,g);if(seen.has(k))continue;
     if(!near(X,Y,g))continue;
     v.set(X,g+EYE,-Y);if(!W.clear(v,true))continue;seen.set(k,id);zs.set(k,g);Q.push([I,J,g]);}}
   return[n,hit];};
  const comp=[],of=rooms.map(()=>-1),t0=performance.now();
  const order=[...rooms.keys()].sort((a,b)=>(rooms[b].code==='MH-L2-u01')-(rooms[a].code==='MH-L2-u01')||(rooms[b].wing==='MainHouse')-(rooms[a].wing==='MainHouse')||rooms[b].area-rooms[a].area);
  for(const n of order){if(of[n]>=0)continue;const r=rooms[n];const s=W.stand(r.c[0],-r.c[1],r.z0+.9,{reach:5,drop:3,ok:(a,b,g)=>pip(r.poly,a,-b)&&Math.abs(g-r.z0)<.8});if(!s){of[n]=-2;continue;}
   const[c,h]=flood(s.x,-s.z,s.y-EYE,comp.length);h.add(n);for(const m of h)if(of[m]<0)of[m]=comp.length;comp.push(c);}
  // what stands between two groups: neighbouring floor cells of different groups, up to 1.4 m apart, and the heights at which the way is shut
  const gaps={},cells=new Map();for(const[k,id]of seen){const[i,j]=k.split(',').map(Number);const kk=i+','+j;if(!cells.has(kk))cells.set(kk,[]);cells.get(kk).push([id,zs.get(k)]);}
  const o1=v.clone(),d1=v.clone();for(const[kk,L]of cells){const[i,j]=kk.split(',').map(Number);for(const[a,b]of[[1,0],[0,1]])for(let n=1;n<=14;n++){const M=cells.get((i+a*n)+','+(j+b*n));if(!M)continue;let done=false;for(const[A,za]of L)for(const[C,zb]of M){if(A===C||Math.abs(za-zb)>1.3)continue;
    const shut=[],hz=Math.max(za,zb);for(const h of[.06,.3,.5,.7,.9,1.1,1.3,1.5,1.7]){o1.set(i*S,hz+h,-j*S);d1.set(a,0,-b);const q=W.cast(o1,d1,n*S);if(q)shut.push([h,+q.distance.toFixed(2)]);}
    const g=gaps[Math.min(A,C)+'-'+Math.max(A,C)]??=[];g.push({x:+(i*S).toFixed(1),y:+(j*S).toFixed(1),z:+za.toFixed(2),z2:+zb.toFixed(2),dir:a?'E':'N',len:+(n*S).toFixed(1),shut});done=true;}if(done)break;}}
  for(const k in gaps)gaps[k]=gaps[k].sort((p,q)=>p.shut.length-q.shut.length||p.len-q.len).slice(0,4);
  return{ms:performance.now()-t0,comp,gaps,rooms:rooms.map((r,i)=>[r.code,r.wing,r.floor,r.area,of[i],r.c,r.z0])};});
 const by={};for(const q of r.rooms)(by[q[4]]??=[]).push(q);const main=+Object.entries(by).filter(e=>+e[0]>=0).sort((a,b)=>b[1].length-a[1].length)[0][0];
 console.log('seconds',(r.ms/1000).toFixed(1),'| rooms joined to the largest group:',by[main].length,'of',r.rooms.length);
 const VOID=new Set(JSON.parse((await import('node:fs')).readFileSync('work/model.json')).rooms.filter(q=>q.void).map(q=>q.code));let bad=0;for(const[k,q]of Object.entries(by))if(+k!==main){const need=q.filter(z=>!(VOID.has(z[0])||z[1]==='OuterYard'||(z[1]==='MiddleYard'&&z[2]===1)));bad+=need.length;console.log(k==='-2'?'nowhere to stand':'cut off together',q.map(z=>z[0]+(need.includes(z)?'':'(not needed)')).join(' '));}
 const nm=k=>r.rooms.filter(q=>q[4]===+k).map(q=>q[0]).slice(0,3).join('/');for(const[k,g]of Object.entries(r.gaps)){const[a,b]=k.split('-');const q=g[0];if(q.shut.length<9)console.log('  part-blocked',nm(a),'|',nm(b),`at x ${q.x} y ${q.y} z ${q.z}/${q.z2} going ${q.dir} ${q.len} m, shut at heights`,q.shut.map(h=>h[0]).join(' ')||'none (floor step or edge)');}
 if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(r));console.log('must be reachable but are not:',bad);process.exitCode=bad?1:0;
}finally{await o.close();}
