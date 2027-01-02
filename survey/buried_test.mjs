// A room under unbroken lawn (a tunnel): can it be walked, and is the lawn over it still solid? Digs a made-up one into the running viewer:
// two rooms in line with a doorway between them, the far end left open to the earth on purpose.
//   cd build; node ../survey/buried_test.mjs       exit 1 on any fault
import {pathToFileURL} from 'url';
const {open}=await import(pathToFileURL(process.cwd()+'/work/shot.mjs'));const o=await open({w:320,h:200});let bad=1;
try{const r=await o.p.evaluate(()=>{
 const out=[],ok=(t,v,x='')=>out.push([!!v,t,v?'':String(x)]);app.go(0);const W=app.W,E=app.BODY.eye,c=app.cam.position,g=app.groundZ,X=12,Y0=-62,Y1=-44;           // open lawn south of the forecourt
 const lawn=[];for(let y=Y0;y<=Y1;y+=.5)for(const d of[-1,0,1])lawn.push(g(X+d,y));const z1=Math.min(...lawn)-.12,z0=z1-2.2;                                 // roof 12 cm under the lowest grass
 const at=(x,y,feet)=>c.clone().set(x,feet+E,-y),go=(m,x,y,z)=>{app.setMode(m);app.look([x,y,z],[x,y+1,z]);};
 ok('refused before there is a room',!W.clear(at(X,-60,z0),true));
 const P=[],I=[],box=(x0,y0,a,x1,y1,b)=>{const n=P.length/3;for(const z of[a,b])for(const[x,y]of[[x0,y0],[x1,y0],[x1,y1],[x0,y1]])P.push(x,z,-y);for(const[p,q,s,t]of[[0,1,2,3],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])I.push(n+p,n+q,n+s,n+p,n+s,n+t);};
 const M=-53;box(X-1.2,Y0-.2,z0-.1,X+1.2,Y1,z0);box(X-1.2,Y0-.2,z1,X+1.2,Y1,z1+.1);box(X-1.2,Y0-.2,z0,X-1,Y1,z1);box(X+1,Y0-.2,z0,X+1.2,Y1,z1);box(X-1.2,Y0-.2,z0,X+1.2,Y0,z1);   // floor, roof, sides, south end. The north end is open
 box(X-1,M-.25,z0,X-.45,M+.25,z1);box(X+.45,M-.25,z0,X+1,M+.25,z1);                                                                                        // cross wall with a doorway 0.9 m wide
 const G=W.colliders[0].geo,geo=new G.constructor();geo.setAttribute('position',new G.attributes.position.constructor(new Float32Array(P),3));geo.setIndex(I);W.add(geo);
 const room=(code,a,b)=>app.R().rooms.push({code,wing:'MainHouse',floor:1,z0,z1,c:[X,(a+b)/2],area:2*(b-a),height:2.2,volume:1,ext_wall_area:0,windows:0,window_area:0,poly:[[X-1,a],[X+1,a],[X+1,b],[X-1,b]]});room('TEST-A',Y0,M-.25);room('TEST-B',M+.25,Y1);
 const foot=()=>c.y-E,run=(yaw,s,see)=>{app.turn(yaw,0);app.keys.KeyW=true;for(let t=0;t<s;t+=1/60){app.sim(1/60);see?.();}app.keys.KeyW=false;for(let i=0;i<20;i++)app.sim(1/60);};
 // what is clear
 ok('clear inside',W.clear(at(X,-60,z0),true));ok('clear in the doorway',W.clear(at(X,M,z0),true));ok('refused beside it',!W.clear(at(X+3,-60,z0),true));ok('refused past the open end',!W.clear(at(X,Y1+.5,z0),true));ok('refused under its floor',!W.clear(at(X,-60,z0-2.5),true));ok('sphere clear inside',W.clear(at(X,-60,z0),false));ok('sphere refused beside it',!W.clear(at(X+3,-60,z0),false));
 ok('floor is the tunnel floor',Math.abs(W.floor(X,60,z0)-z0)<.01,W.floor(X,60,z0));ok('go to room',app.goRoom('TEST-A')&&Math.abs(foot()-z0)<.02,foot()-z0);
 // walk it from end to end, then lean on everything, at a poor frame rate too
 go('walk',X,-61,z0+E);let hi=-9,out1=0;const inside=()=>{hi=Math.max(hi,foot()-z0);if(Math.abs(c.x-X)>1||-c.z<Y0||-c.z>Y1+.02)out1++;};run(0,9,inside);ok('walks through the doorway to the open end',-c.z>Y1-.4,-c.z);ok('never lifted',hi<.02,hi);ok('stops at the earth',!out1,out1);
 for(const[x,y]of[[X,-61],[X,-57],[X,M],[X,-48],[X,Y1-.5]])for(let k=0;k<16;k++){go('walk',x,y,z0+E);app.turn(k*Math.PI/8,0);app.keys.KeyW=app.keys.ShiftLeft=true;for(let i=0;i<40;i++){app.sim(i%5?.03:.1);inside();}app.keys.KeyW=app.keys.ShiftLeft=false;}ok('pushing in 80 directions never leaves it',!out1&&hi<.02,out1+' '+hi);
 for(const m of[[0,-1],[0,1],[1,0],[-1,0],[.7,.7],[0,0,1],[0,0,-1]]){go('fly',X,-57,z0+1.2);app.cam.updateMatrixWorld();const v=c.clone().set(m[0]*13,(m[2]||0)*13,-m[1]*13);for(let i=0;i<90;i++){W.fly(c,v,1/60);if(Math.abs(c.x-X)>1||c.y<z0||c.y>z1||-c.z<Y0||-c.z>Y1+.02)out1++;}}ok('flying never leaves it',!out1,out1);
 // the lawn above: along it, across it, and on top of it at a run
 let off=0;const on=()=>{off=Math.max(off,Math.abs(foot()-g(c.x,-c.z)));};for(const[x,y,yaw]of[[X,-64,0],[X,-42,Math.PI],[X-4,-57,-Math.PI/2],[X+4,-50,Math.PI/2],[X-4,M,-Math.PI/2]]){app.setMode('walk');app.look([x,y,g(x,y)+E],[x,y+1,g(x,y)+E]);for(let i=0;i<20;i++)app.sim(1/60);run(yaw,8,on);}ok('the lawn above holds',off<.12,off);
 let deep=9;for(const x of[X,X+.9,X+1.5,X+3]){go('fly',x,-57,g(x,-57)+3);const v=c.clone().set(0,-30,0);for(let i=0;i<120;i++){W.fly(c,v,1/60);deep=Math.min(deep,c.y-g(c.x,-c.z));}}ok('nobody flies down through the lawn',deep>.1,deep);
 return out;});bad=0;for(const[v,t,x]of r){if(!v){bad++;console.log('FAIL',t,x);}}console.log(`== buried room: ${r.length} checks, ${bad} failed`);
}finally{await o.close();}process.exitCode=bad?1:0;
