// Room labels on both maps, and the room panel: the plan's code first, the name under it in brackets, nothing on top of anything else.
//   cd build; node ../survey/labels_test.mjs      exit 1 on a fault, pictures in ren/labels_*.jpg
import fs from 'fs';import {pathToFileURL} from 'url';
const {open}=await import(pathToFileURL(process.cwd()+'/work/shot.mjs')),o=await open({query:''}),{p}=o,ev=(f,...a)=>p.evaluate(f,...a),wait=t=>new Promise(r=>setTimeout(r,t)),REN=process.cwd()+'/ren/';fs.mkdirSync(REN,{recursive:true});let n=0,bad=0;
const ok=(t,v,x='')=>{n++;if(!v){bad++;console.log('   FAIL',t,x);}},pic=(f,clip)=>p.screenshot({path:REN+f+'.jpg',type:'jpeg',quality:90,...(clip&&{clip})});
const check=async t=>{const L=await ev(()=>app.map.labels());const over=[];for(let i=0;i<L.length;i++){for(let j=0;j<i;j++){const a=L[i].box,b=L[j].box;if(a[0]<b[0]+b[2]&&a[0]+a[2]>b[0]&&a[1]<b[1]+b[3]&&a[1]+a[3]>b[1])over.push(L[i].code+' / '+L[j].code);}}ok(t+': no label on another',!over.length,over.join(', '));ok(t+': the code comes first, a name in brackets',L.every(l=>(l.text[0]===l.code||l.code.endsWith('-'+l.text[0]))&&(l.text.length<2||/^\(.*\)$/.test(l.text.slice(1).join(' ')))),JSON.stringify(L.find(l=>l.text[0]!==l.code&&!l.code.endsWith('-'+l.text[0]))));return L;};
try{
  await p.click('#goW');await wait(400);const R=await ev(()=>app.R().rooms.map(r=>({code:r.code,floor:r.floor,c:r.c})));
  for(const [w,h] of[[1280,720],[1920,1080]]){await p.setViewport({width:w,height:h});await wait(200);
    for(const f of[1,2,3]){await ev(()=>app.map.isOpen()||app.map.open());await p.keyboard.press('0');await p.keyboard.press(String(f));await wait(80);const L=await check(`${w} large map, level ${f}`),all=R.filter(r=>r.floor===f);console.log(`${w} large map, level ${f}, whole house: ${L.length} of ${all.length} rooms labelled, ${L.filter(l=>l.text[1]).length} with the name`);if(w<1500)await pic('labels_large_L'+f);}
    await ev(()=>app.map.close());}
  await p.setViewport({width:1280,height:720});await wait(200);const none=[];await ev(()=>{app.map.close();app.goRoom('Library');});await wait(200);
  for(const r of R){await ev(()=>app.map.isOpen()&&app.map.close());await ev(([x,y])=>app.map.open(x,y),r.c);await p.keyboard.press(String(r.floor));for(let i=0;i<8;i++)await p.keyboard.press('+');const L=await check('close up, '+r.code);if(!L.some(l=>l.code===r.code))none.push(r.code);}
  ok('every room shows its code close up',!none.length,none.join(' '));
  await ev(()=>app.map.close());for(const [c,name] of[['MH-L2-u01',"Lady Juliet's Study"],['MH-L2009','Dining Room'],['MH-L3015',"Lady Juliet's Bedroom"],['MH-L1009','']]){ok('go to '+c,await ev(c=>app.goRoom(c),c));await wait(500);const t=await ev(()=>document.getElementById('room').innerText);ok(c+' panel',t.startsWith(name||c)&&t.includes(c)&&/no number on the plan/.test(t)===/-u\d/.test(c),t);await check('small map in '+c);await pic('labels_room_'+c);}
  for(const r of R){if(await ev(c=>app.goRoom(c),r.code)===false)continue;await ev(()=>{app.step(.2);app.map.small();});await check('small map in '+r.code);}
  for(const [q,c] of[["lady juliet's bedroom",'MH-L3015'],['mh-l2010','MH-L2010'],['Library','MH-L2010']]){await ev(q=>app.goRoom(q),q);await wait(150);ok('search '+q,await ev(()=>app.info().room)===c);}
}finally{await o.close();}
ok('no page errors',!o.errors.length,o.errors.join());console.log(n,'checks,',bad,'failed');process.exit(bad?1:0);
