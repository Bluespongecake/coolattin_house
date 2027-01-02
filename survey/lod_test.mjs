// Trees must change from mesh to picture without a jump: fly past them in small steps and at each place compare the picture before and after the trees are sorted again.
//   cd build && node ../survey/lod_test.mjs        VIEWER=/other/dir (holding viewer/) runs another copy
import {pathToFileURL} from 'url';const {open}=await import(pathToFileURL(process.cwd()+'/work/shot.mjs'));const o=await open({w:960,h:540});let bad=1;
try{const r=await o.p.evaluate(()=>{document.body.classList.add('shot');app.go(0);app.setMode('fly');const W=960,H=540,B=30,g=app.renderer.getContext(),out={};
  const grab=()=>{const b=new Uint8Array(W*H*4);app.render();g.readPixels(0,0,W,H,g.RGBA,g.UNSIGNED_BYTE,b);const m=new Float32Array(W/B*H/B);for(let y=0;y<H;y++)for(let x=0;x<W;x++)m[(y/B|0)*(W/B)+(x/B|0)]+=b[(y*W+x)*4+1]/B/B;return m;};
  for(const[n,a,d,t]of[['lawn',[30,-50,14],[-.5,0],[-50,-60,-3]],['wood',[-30,-14,7.5],[-.5,-.05],[-80,-6,3]],['air',[-60,-70,48],[.5,0],[20,90,-25]]]){const J=[];
    for(let i=0;i<120;i++){const p=[a[0]+d[0]*i,a[1]+d[1]*i,a[2]];if(!i){app.look(p,p.map((v,j)=>v+t[j]));for(let k=0;k<30;k++)app.step(.05);continue;}
      app.cam.position.set(p[0],p[2],-p[1]);const was=grab();app.step(1e-4);const m=grab();let c=0;for(let k=0;k<m.length;k++)if(Math.abs(m[k]-was[k])>5)c++;J.push(c);if(Math.hypot(app.cam.position.x-p[0],app.cam.position.z+p[1],app.cam.position.y-p[2])>.01)throw Error(n+': the route runs into something at '+p);}
    J.sort((x,y)=>y-x);out[n]={blocksJumping:J.reduce((x,y)=>x+y),worstFrame:J[0]};}
  return out;});
 console.log(JSON.stringify(r));bad=Object.values(r).some(v=>v.worstFrame>+(process.env.MAX||12))?1:0;console.log(bad?'FAIL':'ok');
}catch(e){console.log('ERR',e.message)}finally{await o.close();process.exit(bad);}
