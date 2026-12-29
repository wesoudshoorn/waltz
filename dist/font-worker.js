// Cuts a smaller font from the release, away from the page so nothing freezes.
// Started by font-export.js on the first request, never when a page opens. The first
// request fetches three things: the subsetter (harfbuzz-subset.wasm), the WOFF2 packer
// (woff2-encoder) and the release webfont, which is unpacked here and cut from.
import {engine,cut,title,sets,typed,characters,axes} from './font-cut.js';
const release='release/0.92/WaltzWorks-Display.woff2',subsetter='./vendor/harfbuzzjs-1.6.4/harfbuzz-subset.wasm',packer='./vendor/woff2-encoder-2.0.0/index.js';
const bytes=async url=>{const r=await fetch(url);if(!r.ok)throw Error('Could not load '+url.split('?')[0]+'.');return new Uint8Array(await r.arrayBuffer())};
let tools;
// given: the compiled subsetter and the unpacked font from an earlier worker, so a worker
// started to replace one that was stopped fetches and unpacks nothing again.
function load(given){
 if(!tools){
  tools=(given?import(packer).then(woff2=>({module:given.module,font:given.font,woff2}))
   :Promise.all([bytes(subsetter),bytes(release),import(packer)]).then(async([wasm,packed,woff2])=>{
    const kept={module:await engine(wasm),font:await woff2.decompress(packed)};
    postMessage({tools:kept});
    return {...kept,woff2};
   })).then(t=>({...t,all:new Set(characters(t.font))}));
  tools.catch(()=>{tools=null});
 }
 return tools;
}
async function make({scope,text,fixed,format},given,early){
 const pins=Object.fromEntries(axes.filter(a=>fixed&&a.tag in fixed).map(a=>[a.tag,Math.min(a.max,Math.max(a.min,+fixed[a.tag]))]));
 // The whole font is the release file. It is never rebuilt here.
 if(scope==='all'&&!Object.keys(pins).length)throw Error('The whole font is the release file.');
 const {module,font,woff2,all}=await load(given),started=performance.now();
 const wanted=scope==='all'?null:(scope==='typed'?typed(text||''):sets[scope]).filter(c=>all.has(c));
 if(wanted&&wanted.length<2)throw Error('None of these characters are in the font.');
 const pick={unicodes:wanted,axes:pins,names:format==='ttf',scope};
 const made=await cut(module,font,pick),ttf=made.font,cutMs=performance.now()-started;
 const name=title(pick)+'.'+format,count=characters(ttf).length;
 // The cut takes a moment and the packing takes seconds. Say what is known already.
 early({name,characters:count});
 const file=format==='ttf'?ttf:await woff2.compress(ttf);
 return {file,name,characters:count,parts:made.parts,cutMs:Math.round(cutMs),packMs:Math.round(performance.now()-started-cutMs)};
}
// One job at a time. The page stops this worker when it wants a different file (font-export.js).
onmessage=async({data})=>{
 try{const out=await make(data.pick,data.tools,early=>postMessage({id:data.id,early:true,...early}));postMessage({id:data.id,...out},[out.file.buffer])}
 catch(error){postMessage({id:data.id,error:error.message||String(error)})}
};
