// Every path that makes a font file, checked for what each file must carry: copyright,
// licence, licence URL and the permission to embed (fsType 0).
//  1. The font files the site ships, whichever script wrote them.
//  2. The font cutter behind the Download page and the Playground's "This style" button
//     (dist/font-cut.js), run here on the release font. A cut with axes left must also
//     still move, and the long way round must give the same font as the short one.
//  3. The Studio's "Export static TTF" (dist/custom-export.js), which writes a new font.
// A new way of making a font belongs here.
import {readFileSync,readdirSync} from 'node:fs';
import {inflateSync} from 'node:zlib';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {engine,cut,tables,characters,sets,typed,title,naming,axes} from '../dist/font-cut.js';
import * as fontName from '../dist/font-name.js';
import {decompress} from '../dist/vendor/woff2-encoder-2.0.0/index.js';
const dist=new URL('../dist/',import.meta.url);
const module=await engine(readFileSync(new URL('vendor/harfbuzzjs-1.6.4/harfbuzz-subset.wasm',dist)));
const font=new Uint8Array(readFileSync(new URL('WaltzWork-Display.ttf',dist)));
const view=b=>new DataView(b.buffer,b.byteOffset,b.byteLength);
// The earlier family under its earlier name: it has all three notices, and its copyright
// rightly leaves out the reserved name "Waltz Work".
const OTHER=/^specimen\/assets\/HutaKrolewska-/;
// Name records by id, as bytes, for the Windows platform.
function names(file){
 const name=(file instanceof Uint8Array?tables(file):file).get('name'),v=view(name),base=v.getUint16(4),out=new Map();
 for(let i=0;i<v.getUint16(2);i++){
  const at=6+12*i;
  if(v.getUint16(at)===3)out.set(v.getUint16(at+6),Buffer.from(name.subarray(base+v.getUint16(at+10),base+v.getUint16(at+10)+v.getUint16(at+8))).toString('hex'));
 }
 return out;
}
// The four things, read from any table map. `same` also holds the notices to the release's.
const utf16=s=>Buffer.from([...s].flatMap(c=>[c.charCodeAt(0)>>8,c.charCodeAt(0)&255])).toString('hex');
function licensed(label,file,same=true){
 const t=file instanceof Map?file:tables(file),kept=names({get:k=>t.get(k)});
 assert.equal(view(t.get('OS/2')).getUint16(8),0,label+': embedding must stay unrestricted (fsType 0)');
 for(const [id,what] of [[0,'copyright'],[13,'licence'],[14,'licence URL']]){
  assert(kept.get(id),label+': no '+what+' record');
  if(same)assert.equal(kept.get(id),utf16(fontName.notice[id]),label+': the '+what+' record differs from font-name.js');
 }
 return kept;
}
// 1. Every font file under dist. WOFF and WOFF2 are unpacked first.
function woff(b){
 const v=view(b),out=new Map();
 for(let i=0;i<v.getUint16(12);i++){
  const at=44+20*i,data=b.subarray(v.getUint32(at+4),v.getUint32(at+4)+v.getUint32(at+8));
  out.set(String.fromCharCode(...b.subarray(at,at+4)),v.getUint32(at+8)<v.getUint32(at+12)?new Uint8Array(inflateSync(data)):data);
 }
 return out;
}
let shipped=0;
for(const entry of readdirSync(dist,{recursive:true})){
 const path=String(entry).replaceAll('\\','/'),kind=path.split('.').pop();
 if(path.startsWith('vendor/')||!['ttf','otf','woff','woff2'].includes(kind))continue;
 const bytes=new Uint8Array(readFileSync(new URL(path,dist)));
 licensed(path,kind==='woff'?woff(bytes):kind==='woff2'?await decompress(bytes):bytes,!OTHER.test(path));
 shipped++;
}
assert(shipped>4,'the font files were not found');
const whole=names(font),all=characters(font),defaults=Object.fromEntries(axes.map(a=>[a.tag,a.start]));
const without=(...keep)=>Object.fromEntries(Object.entries(defaults).filter(([tag])=>!keep.includes(tag)));
let count=0;
async function make(label,pick,expect){
 const made=await cut(module,font,pick),t=tables(made.font),left=axes.length-Object.keys(pick.axes).length;
 // Licence metadata and the permission to embed survive every cut.
 const kept=licensed(label,made.font);
 assert.equal(kept.get(1),whole.get(1),label+': the family name changed');
 // Axes left means outlines that still move.
 assert.equal(t.has('fvar'),left>0,label);assert.equal(t.has('gvar'),left>0,label+': the variation table is missing');
 if(left){
  assert.equal(view(t.get('fvar')).getUint16(8),left,label+': axis count');
  assert.equal(view(t.get('gvar')).getUint16(12),view(t.get('maxp')).getUint16(4),label+': every glyph needs its variations');
 }
 for(const need of ['GSUB','GPOS','cmap','glyf','name'])assert(t.has(need),label+': '+need+' is missing');
 if(expect.characters)assert.equal(characters(made.font).length,expect.characters,label+': characters');
 if(expect.parts)assert(expect.parts(made.parts),label+': took '+made.parts+' part(s)');
 count++;
 return made;
}
const western=sets.western.filter(c=>all.includes(c)),basic=sets.basic.filter(c=>all.includes(c));
await make('western, every axis',{unicodes:western,axes:{}},{characters:western.length,parts:n=>n===1});
await make('basic Latin, weight and width',{unicodes:basic,axes:without('wght','wdth')},{characters:basic.length});
await make('everything, one static style',{unicodes:null,axes:{...defaults,wght:750}},{characters:all.length,parts:n=>n===1});
// The whole character set with an axis removed does not fit the subsetter's memory in one
// run. This is the case the long way round exists for.
await make('everything, width fixed off its default',{unicodes:null,axes:{wdth:90}},{characters:all.length,parts:n=>n>1});
await make('everything, weight only',{unicodes:null,axes:without('wght')},{characters:all.length});
const words=typed('Waltz Work').filter(c=>all.includes(c));
await make('only "Waltz Work", weight only',{unicodes:words,axes:without('wght')},{characters:words.length});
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
// 3. The Studio export, built the way the page builds it, with the engine's own scripts.
{
 const at=name=>fileURLToPath(new URL(name,dist)),studio={ClipperLib:createRequire(import.meta.url)(at('clipper.js'))};studio.window=studio;
 for(const script of ['geometry.js','accents.js','punctuation.js','custom-export.js'])vm.runInNewContext(readFileSync(at(script),'utf8'),studio);
 const state={weight:620,width:90,features:{kerning:false}};
 assert.throws(()=>studio.WaltzCustomExport.build(state),'the Studio export made a font without its name and licence');
 const made=studio.WaltzCustomExport.build(state,undefined,fontName),kept=licensed('Studio export',made.bytes);
 assert(Buffer.from(kept.get(1),'hex').swap16().toString('utf16le').startsWith(naming.family+' Custom '),'Studio export: the family name does not come from font-name.js');
 // The same notices again in the Mac record, as build.py writes them.
 const name=tables(made.bytes).get('name'),v=view(name);
 assert.deepEqual(Array.from({length:v.getUint16(2)},(_,i)=>6+12*i).filter(i=>v.getUint16(i)===1).map(i=>v.getUint16(i+6)),[0,13,14],'Studio export: Mac records');
 assert(made.glyphCount>200,'Studio export: glyphs');
}
console.log(shipped,'shipped font files,',count,'font cuts and the Studio export carry their copyright, licence and embedding records.');
