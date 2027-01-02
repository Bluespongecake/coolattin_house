// Is every layer that the Roof and storey buttons switch still in the scene after loading, with something to draw?
//   cd build; node ../survey/layers.mjs        exit 1 if one is missing or empty
import {pathToFileURL} from 'url';
const {open}=await import(pathToFileURL(process.cwd()+'/work/shot.mjs')),o=await open({w:320,h:200});
try{
 const r=await o.p.evaluate(()=>Object.entries(app.groups).map(([n,g])=>{let top=g,k=0;while(top.parent)top=top.parent;g.traverse(m=>k+=!!m.isMesh);return[n,top===app.scene&&k>0]}));
 const bad=r.filter(q=>!q[1]).map(q=>q[0]);console.log(r.length,'layers |',bad.length?'missing or empty: '+bad.join(' '):'all present');process.exitCode=+(bad.length>0||!r.length);
}finally{await o.close();}
