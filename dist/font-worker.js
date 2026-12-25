// Cuts a smaller font from the release, away from the page so nothing freezes.
// Started by font-export.js on the first request, never when a page opens. The first
// request fetches three things: the subsetter (harfbuzz-subset.wasm), the WOFF2 packer
// (woff2-encoder) and the release webfont, which is unpacked here and cut from.
import {engine,cut,title,sets,typed,characters,axes} from './font-cut.js';
const release='WaltzWork-Display.woff2?v=089',subsetter='./vendor/harfbuzzjs-1.6.4/harfbuzz-subset.wasm',packer='./vendor/woff2-encoder-2.0.0/index.js';
const bytes=async url=>{const r=await fetch(url);if(!r.ok)throw Error('Could not load '+url.split('?')[0]+'.');return new Uint8Array(await r.arrayBuffer())};
let tools;
function load(){
 if(!tools){
  tools=Promise.all([bytes(subsetter),bytes(release),import(packer)]).then(async([wasm,packed,woff2])=>{
   const font=await woff2.decompress(packed);
   return {module:await engine(wasm),font,woff2,all:new Set(characters(font))};
  });
  tools.catch(()=>{tools=null});
 }
 return tools;
}
async function make({scope,text,fixed,format}){
 const pins=Object.fromEntries(axes.filter(a=>fixed&&a.tag in fixed).map(a=>[a.tag,Math.min(a.max,Math.max(a.min,+fixed[a.tag]))]));
 // The whole font is the release file. It is never rebuilt here.
 if(scope==='all'&&!Object.keys(pins).length)throw Error('The whole font is the release file.');
 const {module,font,woff2,all}=await load(),started=performance.now();
 const wanted=scope==='all'?null:(scope==='typed'?typed(text||''):sets[scope]).filter(c=>all.has(c));
 if(wanted&&wanted.length<2)throw Error('None of these characters are in the font.');
 const pick={unicodes:wanted,axes:pins,names:format==='ttf',scope};
 const made=await cut(module,font,pick),ttf=made.font,cutMs=performance.now()-started;
 const file=format==='ttf'?ttf:await woff2.compress(ttf);
 return {file,name:title(pick)+'.'+format,characters:characters(ttf).length,parts:made.parts,cutMs:Math.round(cutMs),packMs:Math.round(performance.now()-started-cutMs)};
}
// One job at a time. A newer request replaces one that has not started yet.
let busy=false,next=null;
async function work(job){
 busy=true;
 try{const out=await make(job.pick);postMessage({id:job.id,...out},[out.file.buffer])}
 catch(error){postMessage({id:job.id,error:error.message||String(error)})}
 busy=false;
 if(next){const waiting=next;next=null;work(waiting)}
}
onmessage=({data})=>{
 if(!busy)return work(data);
 if(next)postMessage({id:next.id,dropped:true});
 next=data;
};
