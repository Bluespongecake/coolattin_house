// Walks the front drive from the public road to the house with the real body and collisions, then checks the water. Exit 1 on failure.
import {open} from './shot.mjs';
const o=await open({w:640,h:360}),{p}=o;let bad=0;
try{const r=await p.evaluate(async()=>{app.go(0);const L=await fetch('assets/land.json').then(r=>r.json()),E=L.estate,out={};
  const D=E.roads.find(r=>r.name==='Front drive').pts,s0=[-819.5,-457.8],pts=(Math.hypot(D[0][0]-s0[0],D[0][1]-s0[1])<60?D:[...D].reverse()).concat([[-98,0.5],[-79,-5],[-54,-10.5],[-6,-8],[12,-10]]);
  const g=app.groundZ;app.setMode('walk');app.look([...s0,g(...s0)+1.65],[pts[4][0],pts[4][1],g(...s0)+1.65]);const c=app.cam;let t=0,stuck=null,i=3,maxStep=0,doorMax=0,y=c.position.y;app.keys.KeyW=true;app.keys.ShiftLeft=true;
  while(i<pts.length&&t<600){const [x,yy]=pts[i],dx=x-c.position.x,dz=-yy-c.position.z;if(Math.hypot(dx,dz)<1.6){i++;continue;}app.turn(Math.atan2(-dx,-dz),0);app.sim(1/60);t+=1/60;maxStep=Math.max(maxStep,Math.abs(c.position.y-y));y=c.position.y;doorMax=Math.max(doorMax,...app.doors.filter(d=>Math.hypot(d.x+816.75,d.z-439.75)<4).map(d=>Math.abs(d.a)));
    if(!(Math.round(t*60)%180)){const k=c.position.toArray();if(stuck&&Math.hypot(k[0]-stuck[0],k[2]-stuck[2])<1){out.stuckAt=[k[0],-k[2],i];break;}stuck=k;}}
  app.keys.KeyW=app.keys.ShiftLeft=false;Object.assign(out,{reached:i,of:pts.length,seconds:+t.toFixed(0),end:[+c.position.x.toFixed(1),+(-c.position.z).toFixed(1)],maxStep:+maxStep.toFixed(3),gateOpened:+doorMax.toFixed(2)});
  out.rivers=E.rivers.map(r=>{let up=0,dry=0,flood=0;r.pts.forEach((q,k)=>{if(k&&q[2]>r.pts[k-1][2]+1e-6)up++;if(g(q[0],q[1])>q[2]-.3)dry++;if(k){const a=r.pts[k-1],l=Math.hypot(q[0]-a[0],q[1]-a[1]),n=[-(q[1]-a[1])/l,(q[0]-a[0])/l];for(const s of[-1,1])if(g(q[0]+n[0]*s*(r.hw+4.6),q[1]+n[1]*s*(r.hw+4.6))<q[2]+.1)flood++;}});return {name:r.name,points:r.pts.length,uphill:up,dryBed:dry,lowBank:flood};});
  out.bridges=E.bridges.map(b=>{const x=(b[0]+b[2])/2,y=(b[1]+b[3])/2;return +(app.floorAt(x,y,Math.max(g(b[0],b[1]),g(b[2],b[3]))+.5)-g(x,y)).toFixed(2);});return out;});
  console.log(JSON.stringify(r,null,1));bad=r.stuckAt||r.reached<r.of||r.gateOpened<.9||r.rivers.some(q=>q.uphill||q.dryBed>1);
}finally{await o.close();}
process.exit(bad?1:0);
