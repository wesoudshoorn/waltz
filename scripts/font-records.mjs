// Reads the records a font file must carry, from any of the formats the site ships.
// Used by the checks. No library: WOFF is zlib and WOFF2 is Brotli, and Node has both.
import {inflateSync,brotliDecompressSync} from 'node:zlib';
import assert from 'node:assert/strict';
const view=b=>new DataView(b.buffer,b.byteOffset,b.byteLength);
const tag=(b,at)=>String.fromCharCode(...b.subarray(at,at+4));
function sfnt(b){
 const v=view(b),out=new Map();
 for(let i=0;i<v.getUint16(4);i++){const at=12+16*i;out.set(tag(b,at),b.subarray(v.getUint32(at+8),v.getUint32(at+8)+v.getUint32(at+12)))}
 return out;
}
function woff(b){
 const v=view(b),out=new Map();
 for(let i=0;i<v.getUint16(12);i++){
  const at=44+20*i,data=b.subarray(v.getUint32(at+4),v.getUint32(at+4)+v.getUint32(at+8));
  out.set(tag(b,at),v.getUint32(at+8)<v.getUint32(at+12)?new Uint8Array(inflateSync(data)):data);
 }
 return out;
}
// WOFF2 packs every table into one Brotli stream, in the order its directory lists them.
// The name and OS/2 tables are stored as they are, so only their place has to be found.
const known={5:'name',6:'OS/2',10:'glyf',11:'loca'};
function woff2(b){
 const v=view(b),out=new Map(),entries=[];let at=48;
 const number=()=>{let n=0;for(;;){const byte=b[at++];n=n*128+(byte&127);if(!(byte&128))return n}};
 for(let i=0;i<v.getUint16(12);i++){
  const flags=b[at++],index=flags&63,name=index===63?tag(b,(at+=4)-4):known[index]||'#'+index,changed=name==='glyf'||name==='loca'?flags>>6===0:flags>>6!==0;
  const length=number();entries.push([name,changed?number():length]);
 }
 const data=new Uint8Array(brotliDecompressSync(b.subarray(at,at+v.getUint32(20))));let from=0;
 for(const [name,length] of entries){out.set(name,data.subarray(from,from+length));from+=length}
 assert.equal(from,data.length,'the WOFF2 directory and its data disagree');
 return out;
}
// A map of table name to bytes, whatever the file is.
export function tables(bytes){
 const kind=tag(bytes,0);
 return kind==='wOFF'?woff(bytes):kind==='wOF2'?woff2(bytes):sfnt(bytes);
}
// Name records by id as text, for one platform: 3 is Windows, 1 is Mac.
export function names(found,platform=3){
 const name=found.get('name'),v=view(name),base=v.getUint16(4),out=new Map();
 for(let i=0;i<v.getUint16(2);i++){
  const at=6+12*i;if(v.getUint16(at)!==platform)continue;
  const raw=name.subarray(base+v.getUint16(at+10),base+v.getUint16(at+10)+v.getUint16(at+8));
  out.set(v.getUint16(at+6),platform===1?String.fromCharCode(...raw):new TextDecoder('utf-16be').decode(raw));
 }
 return out;
}
// The four things every font file carries: copyright, licence, licence URL, and the
// permission to embed (fsType 0). Give `notice` to hold the three to its exact words.
export function licensed(label,found,notice){
 const kept=names(found);
 assert.equal(view(found.get('OS/2')).getUint16(8),0,label+': embedding must stay unrestricted (fsType 0)');
 for(const [id,what] of [[0,'copyright'],[13,'licence'],[14,'licence URL']]){
  assert(kept.get(id),label+': no '+what+' record');
  if(notice)assert.equal(kept.get(id),notice[id],label+': the '+what+' record differs from font-name.js');
 }
 return kept;
}
