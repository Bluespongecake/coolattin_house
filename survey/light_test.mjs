// Light: does the eye settle and then hold still, is the sun study readable from noon to night and the same wherever you stand, do opened-up rooms show their walls?
//   cd build; node ../survey/light_test.mjs      exit 1 on a fault, pictures in ren/light_*.jpg
import fs from 'fs';import {pathToFileURL} from 'url';
const {open}=await import(pathToFileURL(process.cwd()+'/work/shot.mjs')),o=await open({query:'?test'}),{p}=o,ev=(f,...a)=>p.evaluate(f,...a),REN=process.cwd()+'/ren/';fs.mkdirSync(REN,{recursive:true});let n=0,bad=0;
const ok=(t,v,x='')=>{n++;if(!v){bad++;console.log('   FAIL',t,x);}else console.log('  ',t,x);},pic=f=>p.screenshot({path:REN+'light_'+f+'.jpg',type:'jpeg',quality:86});
try{
  await ev(()=>{document.body.classList.add('shot');app.go(0);const c=document.createElement('canvas');c.width=160;c.height=90;const g=c.getContext('2d',{willReadFrequently:true});
    window.look=(k=30)=>{for(let i=0;i<k;i++)app.step(.05);app.render();g.drawImage(app.renderer.domElement,0,0,160,90);const d=g.getImageData(0,0,160,90).data;let s=0,w=0,b=0;for(let i=0;i<d.length;i+=4){const l=(d[i]+d[i+1]+d[i+2])/3;s+=l;w+=l>240;b+=l<8;}const q=d.length/4;return{mean:Math.round(s/q),white:+(w/q*100).toFixed(1),black:+(b/q*100).toFixed(1)};};
    window.sunAt=(d,h)=>{document.getElementById('day').value=d;document.getElementById('hr').value=h;app.setSky('sun');};});
  for(const c of['MH-L2010','MH-L2011','MH-ST02','WW-L1023']){const e=await ev(c=>{app.go(0);look(40);app.goRoom(c);const e=[];for(let i=0;i<200;i++){app.step(.05);e.push(app.renderer.toneMappingExposure);}return e;},c),end=e[199];ok(c+' settles within 1.5 s and holds',e.slice(30).every(v=>Math.abs(v/end-1)<.03),`${e[30].toFixed(2)} ${e[60].toFixed(2)} ${end.toFixed(2)}`);}
  for(const [t,d,h,lo,hi] of[['21 June 13:00',172,13,85,130],['21 June 20:30',172,20.5,70,120],['21 June 05:30',172,5.5,55,110],['21 December 12:00',355,12,85,130],['21 December 18:00',355,18,8,45]]){
    const a=await ev((d,h)=>{app.setMode('fly');app.look([68,-46,46],[-8,24,2]);sunAt(d,h);return look();},d,h);await pic(t.replace(/\W+/g,'_'));const b=await ev((d,h)=>{sunAt(d,h);return look();},d,h);ok(t+' brightness',a.mean>=lo&&a.mean<=hi,JSON.stringify(a));ok(t+' the same when set again from here',Math.abs(a.mean-b.mean)<3,b.mean);}
  await ev(()=>app.setSky('photo'));const shut=await ev(()=>{app.look([-31,14,30],[-31,42,2]);return look();});
  const open1=await ev(()=>{[...document.querySelectorAll('#layers button')].filter(b=>b._g&&b._g[0].name.endsWith('_Roof')).forEach(b=>b.click());return look();});await pic('open');ok('with the roofs off the yard is hardly brighter than before',open1.mean<shut.mean+16,`${shut.mean} ${open1.mean}`);
}finally{await o.close();}
ok('no page errors',!o.errors.length,o.errors.join());console.log(n,'checks,',bad,'failed');process.exit(bad?1:0);
