import {open} from './shot.mjs';
const o=await open({w:1920,h:1080,query:''});console.log(await o.p.evaluate(()=>{const c=document.querySelector('canvas');return `draws ${c.width}x${c.height} in a ${innerWidth}x${innerHeight} window; red list ${[...document.querySelectorAll('#red')].length?'button present':'missing'}`}),'errors',o.errors.length);await o.close();
