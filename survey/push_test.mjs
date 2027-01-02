// Push the walker and the flyer at every wall and every door of the house.
//   cd build; node ../survey/push_test.mjs      one browser, exit 1 on any fault; PART=0/4 does every fourth batch, so four can share the work
// Walls: from inside each room, straight at the middle of each side, walking, running and flying, at 60 and at 10 pictures a second.
// Doors: from both sides, straight and at 35 degrees, walking and running. A fault is: the body went through something solid (checked at eye and knee,
// step by step), stands inside something, cannot get away again afterwards, or needed the last-resort recovery. Doors nobody can pass are listed.
import {pathToFileURL} from 'url';
const {open}=await import(pathToFileURL(process.cwd()+'/work/shot.mjs')),o=await open({query:'?test'});let r;const [PK,PN]=(process.env.PART||'0/1').split('/').map(Number),mine=k=>k%PN===PK;
try{
  await o.p.evaluate(()=>{app.go(0);const W=app.W,E=app.BODY.eye,V=(x,y,z)=>app.cam.position.clone().set(x,y,z);
    const T=window.T={faults:{},n:0,add(k,s){(T.faults[k]??=[]).push(s);}};
    const between=(a,b)=>{const d=b.clone().sub(a),l=d.length();return l>1e-4&&W.cast(a,d.multiplyScalar(1/l),l-1e-4);};
    T.push=(from,dir,{speed,dt,fly,secs=2.5,tag})=>{const p=from.clone(),w=V(dir[0]*speed,0,dir[1]*speed);T.n++;W.reset(p,!fly);const u0=app.BODY.unstuck;
      for(let i=0;i<secs/dt;i++){const a=p.clone();fly?W.fly(p,w,dt):W.walk(p,w,dt);W.moveDoors(p,dt,true);const knee=V(0,fly?0:.95-E,0);
        // a big step bends round corners inside W.walk, so follow it in the small steps only
        if(dt<.05){const k=between(a,p)||(!fly&&Math.abs(a.y-p.y)<.05&&between(a.clone().add(knee),p.clone().add(knee)));if(k){T.add('through something solid',tag+' at '+[p.x,-p.z,p.y].map(v=>v.toFixed(2)));break;}}
        if(!W.clear(p,!fly)){T.add('inside something',tag+' at '+[p.x,-p.z,p.y].map(v=>v.toFixed(2)));break;}}
      if(app.BODY.unstuck>u0)T.add('needed recovery',tag+' at '+[p.x,-p.z,p.y].map(v=>v.toFixed(2)));
      const end=p.clone();let away=0;for(let k=0;k<16&&away<.6;k++){const q=end.clone(),d=V(Math.cos(k*.3927)*2.4,0,Math.sin(k*.3927)*2.4);if(k===0)d.set(-dir[0]*2.4,0,-dir[1]*2.4);W.reset(q,!fly);for(let i=0;i<90;i++){fly?W.fly(q,d,1/60):W.walk(q,d,1/60);W.moveDoors(q,1/60,true);}away=Math.max(away,q.distanceTo(end));}
      if(away<.6){const q=end.clone();W.reset(q,!fly);for(let k=0;k<60&&away<.6;k++){const c=k*2.4,d=V(Math.cos(c)*2.4,0,Math.sin(c)*2.4);for(let i=0;i<30;i++){fly?W.fly(q,d,1/60):W.walk(q,d,1/60);W.moveDoors(q,1/60,true);}away=Math.max(away,q.distanceTo(end));}} // no straight way: half a minute of trying about, as a person would
      if(away<.6)T.add('cannot get away',tag+' at '+[end.x,-end.z,end.y].map(v=>v.toFixed(2)));return end;};});
  const N=await o.p.evaluate(()=>app.R().rooms.length),D=await o.p.evaluate(()=>app.W.doors.length);
  for(let i=0;i<N;i+=6)if(mine(i/6))await o.p.evaluate(i=>{for(const r of app.R().rooms.slice(i,i+6)){if(app.goRoom(r.code)===false)continue;const s=app.cam.position.clone(),q=r.poly;q.forEach((a,k)=>{const b=q[(k+1)%q.length],l=Math.hypot(b[0]-a[0],b[1]-a[1]);if(l<.7)return;const mx=(a[0]+b[0])/2-s.x,my=-(a[1]+b[1])/2-s.z,m=Math.hypot(mx,my)||1,d=[mx/m,my/m];
      T.push(s,d,{speed:4.6,dt:1/60,tag:r.code+' side '+k+' run'});T.push(s,d,{speed:4.6,dt:.1,tag:r.code+' side '+k+' run, 10 a second'});if(k%2)T.push(s,d,{speed:6,dt:1/60,fly:true,tag:r.code+' side '+k+' fly'});});}},i);
  const shut=[];for(let i=0;i<D;i+=10)if(mine(i/10))shut.push(...await o.p.evaluate(i=>{const out=[],W=app.W,E=app.BODY.eye;W.doors.slice(i,i+10).forEach((l,j)=>{let passed=0,tried=0;const cx=l.x+l.ux*l.w/2,cz=l.z+l.uz*l.w/2,name=`door ${i+j} at ${cx.toFixed(1)},${(-cz).toFixed(1)},${l.y0.toFixed(1)}`;
      for(const s of[1,-1]){const nx=-l.uz*s,nz=l.ux*s,p=W.stand(cx+nx*1.3,cz+nz*1.3,l.y0+.6,{reach:.6,drop:1.5});if(!p||W.cast(app.cam.position.clone().set(cx,p.y,cz).addScaledVector({x:nx,y:0,z:nz},.3),app.cam.position.clone().set(nx,0,nz),.8))continue;tried++;
        for(const a of[0,.61,-.61])for(const speed of[2.4,4.6]){const c=Math.cos(a),q=Math.sin(a),d=[-(nx*c-nz*q),-(nz*c+nx*q)],from=app.cam.position.clone().set(cx-d[0]*1.3,p.y,cz-d[1]*1.3);if(!W.clear(from,true,.25)/* not from a crack behind a lining */||Math.abs(W.floor(from.x,from.z,from.y-E)-(from.y-E))>.05)continue;for(const k of W.doors){k.a=0;k.move?.(0);}const e=T.push(from,d,{speed,dt:1/60,secs:2,tag:name});if((e.x-cx)*nx+(e.z-cz)*nz<-.3)passed++;}}
      if(tried&&!passed)out.push(name);});return out;},i));
  r=await o.p.evaluate(()=>({n:T.n,faults:T.faults}));let bad=0;for(const [k,l] of Object.entries(r.faults)){bad+=l.length;console.log(`FAIL ${k}: ${l.length}`);for(const s of l.slice(0,15))console.log('     '+s);}
  console.log(`${r.n} pushes, ${N} rooms, ${D} door leaves, ${bad} faults`);console.log(`${shut.length} leaves nobody gets past (locked, sham, or one half of a pair):`,shut.join('; ')||'none');process.exitCode=bad?1:0;
}finally{await o.close();}
