// The font cutter behind the Download page
// (dist/font-cut.js), run here on the release font. It checks what must hold for every
// file the site hands out: the licence, copyright and embedding records survive, a cut
// with axes left still moves, and the long way round gives the same font as the short one.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {engine,cut,tables,characters,sets,typed,title,naming,axes} from '../dist/font-cut.js';
import {compress} from '../dist/vendor/woff2-encoder-2.0.0/index.js';
import {notice} from '../dist/font-name.js';
import {tables as read,licensed} from './font-records.mjs';
const dist=new URL('../dist/',import.meta.url);
const module=await engine(readFileSync(new URL('vendor/harfbuzzjs-1.6.4/harfbuzz-subset.wasm',dist)));
const font=new Uint8Array(readFileSync(new URL('WaltzWorks-Display.ttf',dist)));
const view=b=>new DataView(b.buffer,b.byteOffset,b.byteLength);
const all=characters(font),defaults=Object.fromEntries(axes.map(a=>[a.tag,a.start]));
const without=(...keep)=>Object.fromEntries(Object.entries(defaults).filter(([tag])=>!keep.includes(tag)));
let count=0;
async function make(label,pick,expect){
 const made=await cut(module,font,pick),t=tables(made.font),left=axes.length-Object.keys(pick.axes).length;
 // Licence metadata and the permission to embed survive every cut.
 // The same test check-fonts.mjs puts to every file the site ships.
 const kept=licensed(label,read(made.font),notice);
 assert.equal(kept.get(1),naming.family+' Display');
 assert.equal(kept.get(16),kept.get(1));
 for(const id of [1,3,4,6,16])assert.doesNotMatch(kept.get(id),/Waltz ?Work/i);
 const packed=licensed(label+' WOFF2',read(await compress(made.font)),notice);
 for(const id of [1,3,4,6,16])assert.equal(packed.get(id),kept.get(id));
 // Axes left means outlines that still move.
 assert.equal(t.has('fvar'),left>0,label);assert.equal(t.has('gvar'),left>0,label+': the variation table is missing');
 if(left){
  const fvar=t.get('fvar'),v=view(fvar);
  assert.equal(v.getUint16(8),left,label+': axis count');
  const tags=Array.from({length:left},(_,i)=>String.fromCharCode(...fvar.slice(v.getUint16(4)+i*v.getUint16(10),v.getUint16(4)+i*v.getUint16(10)+4)));
  assert.deepEqual(tags,axes.map(a=>a.tag).filter(tag=>!(tag in pick.axes)));
  assert.equal(view(t.get('gvar')).getUint16(12),view(t.get('maxp')).getUint16(4),label+': every glyph needs its variations');
 }
 for(const need of ['GSUB','GPOS','cmap','glyf','name'])assert(t.has(need),label+': '+need+' is missing');
 assert.deepEqual(characters(made.font),pick.unicodes||all);
 if(expect.characters)assert.equal(characters(made.font).length,expect.characters,label+': characters');
 if(expect.parts)assert(expect.parts(made.parts),label+': took '+made.parts+' part(s)');
 count++;
 return made;
}
const western=sets.western.filter(c=>all.includes(c)).sort((a,b)=>a-b),basic=sets.basic.filter(c=>all.includes(c));
await make('western, every axis',{unicodes:western,axes:{}},{characters:western.length,parts:n=>n===1});
await make('basic Latin, weight and width',{unicodes:basic,axes:without('wght','wdth')},{characters:basic.length});
await make('everything, one static style',{unicodes:null,axes:{...defaults,wght:750}},{characters:all.length,parts:n=>n===1});
// This needed the fallback in 0.89. The smaller 0.90 font fits in one pass.
await make('everything, width fixed off its default',{unicodes:null,axes:{wdth:90}},{characters:all.length,parts:n=>n===1});
await make('everything, weight only',{unicodes:null,axes:without('wght')},{characters:all.length});
const words=typed('Waltz Works').filter(c=>all.includes(c));
await make('only "Waltz Works", weight only',{unicodes:words,axes:without('wght')},{characters:words.length});
// Where one run works, the long way round must give the same font: the same outlines, and
// a variation table that differs only in the order of its shared tuples.
for(const pins of [{wdth:90},{wdth:90,slnt:3,RNDS:20},without('wght')]){
 const pick={unicodes:western,axes:pins},short=tables((await cut(module,font,pick)).font),long=tables((await cut(module,font,{...pick,split:true})).font);
 for(const [name,data] of short){
  if(name==='head'||name==='gvar')continue;
  assert(long.has(name)&&Buffer.compare(Buffer.from(data),Buffer.from(long.get(name)))===0,'the long way round changed '+name);
 }
 assert.equal(long.get('gvar').length,short.get('gvar').length,'the long way round changed the size of the variation table');
 count++;
}
assert.equal(title({axes:{},scope:'all'}),naming.file+'-Display');
assert.equal(title({axes:{...defaults,wght:750},scope:'all'}),naming.file+'-750');
assert.equal(title({axes:without('wght'),scope:'western'}),naming.file+'-Wght-Western');
console.log(count,'font cuts keep their licence records, their variations and their outlines.');
