// Photo and model: is every camera where cams.json says, does the slider work, does closing put you back, is it hidden without pictures?
//   cd build; node ../survey/photo_test.mjs      exit 1 on a fault. Works without the owner's photographs (a grey picture is served in their place);
//   with them it also writes photo | half | model to ren/photo_<n>.jpg (git-ignored).
import fs from 'fs';import {pathToFileURL} from 'url';
const {open}=await import(pathToFileURL(process.cwd()+'/work/shot.mjs')),D='viewer/photos/',cams=JSON.parse(fs.readFileSync(D+'cams.json')),REN=process.cwd()+'/ren/';fs.mkdirSync(REN,{recursive:true});
let n=0,bad=0;const ok=(t,v,x='')=>{n++;if(!v){bad++;console.log('   FAIL',t,x);}},wait=t=>new Promise(r=>setTimeout(r,t)),o=await open({query:'',wait:false}),{p}=o,ev=(f,...a)=>p.evaluate(f,...a);
let none=true;const GREY=a=>`<svg xmlns="http://www.w3.org/2000/svg" width="800" height="${800*a}"><rect width="100%" height="100%" fill="#888"/></svg>`;
await p.setRequestInterception(true);p.on('request',r=>{const f=decodeURIComponent(r.url().split('/photos/')[1]||''),c=cams.find(c=>c.file===f);if(!c)return r.continue();if(none)return r.respond({status:404});fs.existsSync(D+f)?r.continue():r.respond({contentType:'image/svg+xml',body:GREY(c.aspect)});});
try{
  await o.load();ok('hidden when no picture is there',await ev(()=>document.getElementById('cmpD').hidden&&!app.pics.list.length));none=false;await o.load();ok('every picture is listed',await ev(()=>app.pics.list.length)===cams.length);
  await p.click('#goW');await wait(500);const at=()=>ev(()=>({p:app.cam.position.toArray(),d:app.cam.getWorldDirection(app.cam.position.clone()).toArray(),mode:app.mode(),fov:app.cam.fov,near:app.cam.near})),before=await at();
  for(const [w,h] of[[1280,720],[700,900]]){await p.setViewport({width:w,height:h});
    for(const [i,c] of cams.entries()){
      await ev(i=>app.pics.open(i),i);await wait(w>1000?900:200);
      const r=await ev(()=>{const c=app.pics.cur,q=e=>{const b=e.getBoundingClientRect();return[b.left,b.top,b.width,b.height];},im=q(document.getElementById('photo')),cv=q(app.renderer.domElement),e=c.pts.map(([u,v,x,y,z])=>{const s=app.cam.position.clone().set(x,z,-y).project(app.cam);const k=1280/Math.max(1,c.aspect);return Math.hypot((s.x/2+.5-u)*k,(.5-s.y/2-v)*k*c.aspect);}).sort((a,b)=>a-b),bar=q(document.getElementById('pbar')),nat=document.getElementById('photo');return{im,cv,err:(e[(e.length-1)>>1]+e[e.length>>1])/2,bar,nat:nat.naturalHeight/nat.naturalWidth,room:app.info().room,clip:nat.style.clipPath};});
      ok(`${w} ${c.title}: corners`,Math.abs(r.err-c.err)<.6,`${r.err.toFixed(1)} px, cams.json says ${c.err}`);ok(`${w} ${c.title}: picture lies on the model`,r.im.every((v,k)=>Math.abs(v-r.cv[k])<1.5)&&r.cv[1]>-1&&r.cv[1]+r.cv[3]<=r.bar[1]+1,JSON.stringify(r));ok(`${w} ${c.title}: shape`,Math.abs(r.nat-c.aspect)<.01,r.nat);
      if(w>1000){console.log(c.title.padEnd(34),r.err.toFixed(1),'px',r.room||'outside');const pic=async v=>{await ev(v=>app.pics.set(v),v);await wait(120);return p.screenshot({type:'jpeg',quality:85,encoding:'base64'});};
        if(fs.existsSync(D+c.file)){const b=[await pic(100),await pic(50),await pic(0)],j=await ev(async b=>{const q=document.createElement('canvas');q.width=1920;q.height=360;const g=q.getContext('2d');for(let i=0;i<3;i++){const m=new Image();m.src='data:image/jpeg;base64,'+b[i];await m.decode();g.drawImage(m,i*640,0,640,360);}return q.toDataURL('image/jpeg',.88);},b);fs.writeFileSync(`${REN}photo_${i}.jpg`,Buffer.from(j.split(',')[1],'base64'));}}
    }
    // slider: drag across the picture, arrows, and the viewer's own keys stay quiet
    const b=await ev(()=>{const r=document.getElementById('cut2').getBoundingClientRect();return[r.left,r.top,r.width,r.height];}),val=()=>ev(()=>+document.querySelector('#pbar input').value);await p.mouse.move(b[0]+b[2]*.9,b[1]+b[3]/2);await p.mouse.down();await p.mouse.move(b[0]+b[2]*.3,b[1]+b[3]/2,{steps:4});await p.mouse.up();ok(w+' drag',Math.abs(await val()-30)<1.5,await val());
    await p.focus('#pbar input');const v=await val(),c0=await at();await p.keyboard.press('ArrowRight');ok(w+' arrow key',await val()>v);await p.keyboard.press('m');await p.keyboard.down('w');await wait(300);await p.keyboard.up('w');const c1=await at();ok(w+' camera stays put',Math.hypot(...c0.p.map((q,k)=>q-c1.p[k]))<1e-6&&!await ev(()=>app.map.isOpen()));
  }
  await p.setViewport({width:1280,height:720});await wait(200);await p.keyboard.press('Escape');await wait(400);const after=await at();ok('Escape puts you back',after.mode===before.mode&&Math.hypot(...before.p.map((v,k)=>v-after.p[k]))<.3&&before.d.reduce((s,v,k)=>s+v*after.d[k],0)>.999&&Math.abs(after.fov-before.fov)<.01&&after.near===before.near,JSON.stringify([before,after]));
  ok('page as before',await ev(()=>!document.body.classList.contains('comparing')&&document.getElementById('photo').hidden&&app.renderer.domElement.getBoundingClientRect().height===innerHeight));
}finally{await o.close();}
ok('no page errors',!o.errors.length,o.errors.join('\n'));console.log(n,'checks,',bad,'failed');process.exit(bad?1:0);
