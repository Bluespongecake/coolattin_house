// Headless captures and timings from the real viewer. VIEWER=/other/dir (holding viewer/) runs another copy.
//   node shot.mjs '<js using app; returns>' name ...     captures ('-' as name: run the js, no picture)
//                                                        SIZE=1280x720 changes the picture size (cmp.py needs the default 1400x860)
//   node shot.mjs --perf [label]                         frame times, draw calls, memory at 10 fixed viewpoints, 720p then 1080p
import puppeteer from '../npm/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js';import http from 'http';import fs from 'fs';import path from 'path';import os from 'os';
const W=new URL('..',import.meta.url).pathname,S=process.env.VIEWER?path.resolve(process.env.VIEWER)+'/':W,T={html:'text/html',js:'text/javascript',json:'application/json',jpg:'image/jpeg',png:'image/png'};
export async function open({w=1280,h=720,query='?test',args=[],wait=true}={}){
  const srv=http.createServer((q,r)=>{const f=(S+'viewer'+decodeURIComponent(q.url.split('?')[0])).replace(/\/$/,'/index.html');fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();}else{r.writeHead(200,{'content-type':T[path.extname(f).slice(1)]||'application/octet-stream','content-length':d.length});r.end(d);}});}).listen(0,'127.0.0.1');await new Promise(r=>srv.on('listening',r));
  const prof=fs.mkdtempSync(path.join(os.tmpdir(),'clt-')),b=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',userDataDir:prof,protocolTimeout:900000,args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist',`--window-size=${w},${h}`,...args],defaultViewport:{width:w,height:h}});
  const p=await b.newPage(),errors=[];p.on('console',m=>{if(/error|warn/.test(m.type())&&!/favicon|404/.test(m.text())){errors.push(m.text());console.log('['+m.type()+']',m.text().slice(0,600))}});p.on('pageerror',e=>{errors.push(e.message);console.log('PAGEERR',e.message.slice(0,500))});
  const close=async()=>{await b.close();srv.close();fs.rmSync(prof,{recursive:true,force:true});};
  const load=async()=>{const t0=Date.now();await p.goto(`http://127.0.0.1:${srv.address().port}/${query}`);await p.waitForFunction('window.app||/Could not/.test(document.getElementById("load").textContent)',{timeout:120000});const m=await p.$eval('#load',e=>e.textContent).catch(()=>'');if(/Could not/.test(m)){await close();throw Error(m);}return Date.now()-t0;};
  try{return {b,p,errors,close,load,ms:wait?await load():0,url:`http://127.0.0.1:${srv.address().port}/`};}catch(e){await close();throw e;}
}
const PERF=[['South front','app.spot(0)'],['Entrance hall','app.spot(1)'],['Stair hall','app.spot(2)'],['Main room SE','app.spot(3)'],['L3 gallery','app.goRoom("MH-L3-u01")||app.goRoom(app.R().rooms.filter(r=>r.wing=="MainHouse"&&r.floor==3).sort((a,b)=>b.area-a.area)[0].code)'],['North portico','app.spot(4)'],['Middle Yard','app.spot(5)'],['East Wing room','app.goRoom(app.R().rooms.filter(r=>r.wing=="EastWing"&&r.floor==2).sort((a,b)=>b.area-a.area)[0].code)'],['House from the air','app.spot(10)'],['Yards from the air','app.spot(11)']];
async function perf(label,w,h){
  const o=await open({w,h,args:['--disable-gpu-vsync','--disable-frame-rate-limit','--enable-precise-memory-info']}),{p}=o;console.log(`\n${label} ${w}x${h}, load ms ${o.ms}`);
  await p.evaluate(()=>{app.go(0);window.settle=n=>{for(let i=0;i<n;i++)app.step(.05);};const gl=app.renderer.getContext(),px=new Uint8Array(4);window.sync=()=>gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);});
  console.log('| Viewpoint | GPU+CPU ms, still | ms, shadows redrawn | CPU ms | draw calls | with shadows | triangles | with shadows |\n|---|---|---|---|---|---|---|---|');
  for(const [n,js] of PERF){const r=await p.evaluate(`(()=>{${js};settle(40);const R=app.renderer,I=R.info,med=a=>a.sort((x,y)=>x-y)[a.length>>2]/* lower quartile: other work on the machine only ever adds time */,run=(sh,n)=>{const T=[],C=[];for(let i=0;i<n;i++){const t=performance.now();app.step(1/60);R.shadowMap.needsUpdate=sh;R.render(app.scene,app.cam);C.push(performance.now()-t);sync();T.push(performance.now()-t);}return [med(T),med(C),I.render.calls,I.render.triangles];};run(true,5);return [run(false,60),run(true,30)];})()`);
    const [a,b]=r;console.log(`| ${n} | ${a[0].toFixed(1)} | ${b[0].toFixed(1)} | ${a[1].toFixed(1)} | ${a[2]} | ${b[2]} | ${(a[3]/1e6).toFixed(2)}M | ${(b[3]/1e6).toFixed(2)}M |`);}
  console.log('memory',JSON.stringify(await p.evaluate(()=>({heapMB:Math.round(performance.memory.usedJSHeapSize/1e6),...app.renderer.info.memory,programs:app.renderer.info.programs.length}))));await o.close();
}
if(process.argv[1]&&fs.realpathSync(process.argv[1])===fs.realpathSync(new URL(import.meta.url).pathname)){
  const a=process.argv.slice(2);if(a[0]==='--perf')for(const [w,h] of[[1280,720],[1920,1080]])await perf(a[1]||'',w,h);
  else{const [w,h]=(process.env.SIZE||'1400x860').split('x').map(Number),o=await open({w,h}),{p}=o;try{console.log('loaded ms',o.ms);
    await p.evaluate(()=>{document.body.classList.add('shot');app.go(0);window.settle=(n=40)=>{for(let i=0;i<n;i++)app.step(.05);app.render();}});
    for(let i=0;i<a.length;i+=2){const r=await p.evaluate(`(async()=>{let r;${a[i]};settle();return [r,app.info()]})()`);console.log(a[i+1],JSON.stringify(r));if(a[i+1]!=='-'){fs.mkdirSync(S+'ren',{recursive:true});await p.screenshot({path:S+'ren/'+a[i+1]+'.jpg',type:'jpeg',quality:88});}}}
  finally{await o.close();}}
}
