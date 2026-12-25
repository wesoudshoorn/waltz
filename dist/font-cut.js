// Cut the release font down to chosen characters and axes. The same code runs in the
// page's worker and in the checks under Node.
//
// HarfBuzz's subsetter (vendor/harfbuzzjs-1.6.4/harfbuzz-subset.wasm, MIT) does the work.
// It runs in a fixed 65 MB of memory. That is too little to remove an axis from all
// 1,187 glyphs at once while other axes stay variable: it then returns a font without
// its variation table, and says nothing. cut() notices and takes the long way round:
// the same cut made in parts, a few hundred glyphs at a time, and joined again here.

import {naming,axes} from './font-name.js';
export {naming,axes,title} from './font-name.js';
const span=(from,to)=>Array.from({length:to-from+1},(_,i)=>from+i);
// Basic Latin is the range the site's own small webfont covers (system.css).
const basic=[...span(0x20,0x7e),0xa0,0xb7,0xd7,0x2013,0x2014,0x2018,0x2019,0x201c,0x201d,0x2026];
export const sets={
 basic,
 western:[...span(0x20,0x7e),...span(0xa0,0xff),0x152,0x153,0x160,0x161,0x178,0x17d,0x17e,0x192,0x2013,0x2014,0x2018,0x2019,0x201a,0x201c,0x201d,0x201e,0x2020,0x2021,0x2022,0x2026,0x2030,0x2039,0x203a,0x20ac,0x2122,0x2212]
};
// Both cases of every typed character, so the file works whatever the page's text-transform.
export function typed(text){
 const out=new Set([0x20]);
 for(const c of text.normalize('NFC'))for(const form of [c,c.toUpperCase(),c.toLowerCase()])for(const one of form)out.add(one.codePointAt(0));
 return [...out].filter(c=>c>=0x20).sort((a,b)=>a-b);
}

// --- Reading and writing the font file itself ---------------------------------------
const tag=s=>(s.charCodeAt(0)<<24|s.charCodeAt(1)<<16|s.charCodeAt(2)<<8|s.charCodeAt(3))>>>0;
const view=b=>new DataView(b.buffer,b.byteOffset,b.byteLength);
export function tables(font){
 const v=view(font),out=new Map();
 for(let i=0,n=v.getUint16(4);i<n;i++){
  const at=12+16*i;
  out.set(String.fromCharCode(font[at],font[at+1],font[at+2],font[at+3]),font.subarray(v.getUint32(at+8),v.getUint32(at+8)+v.getUint32(at+12)));
 }
 return out;
}
function sum(bytes){
 const v=view(bytes),whole=bytes.length&~3;let s=0;
 for(let i=0;i<whole;i+=4)s=(s+v.getUint32(i))>>>0;
 for(let i=whole,shift=24;i<bytes.length;i++,shift-=8)s=(s+(bytes[i]<<shift>>>0))>>>0;
 return s;
}
function assemble(parts){
 const names=[...parts.keys()].sort(),n=names.length,power=2**Math.floor(Math.log2(n));
 let size=12+16*n;const where=names.map(k=>{const at=size;size+=parts.get(k).length+3&~3;return at});
 const out=new Uint8Array(size),v=view(out);
 v.setUint32(0,0x00010000);v.setUint16(4,n);v.setUint16(6,power*16);v.setUint16(8,Math.log2(power));v.setUint16(10,n*16-power*16);
 let head=-1;
 names.forEach((k,i)=>{
  const data=parts.get(k),at=12+16*i;
  out.set(data,where[i]);
  if(k==='head'){head=where[i];v.setUint32(head+8,0)}
  v.setUint32(at,tag(k));v.setUint32(at+4,sum(out.subarray(where[i],where[i]+data.length)));v.setUint32(at+8,where[i]);v.setUint32(at+12,data.length);
 });
 if(head>=0)v.setUint32(head+8,(0xb1b0afba-sum(out))>>>0);
 return out;
}
// The characters a font file draws, read from its own character map.
export function characters(font){
 const cmap=tables(font).get('cmap'),v=view(cmap),found=new Set();
 for(let i=0,n=v.getUint16(2);i<n;i++){
  const at=v.getUint32(8+8*i),format=v.getUint16(at);
  if(format===4){
   const count=v.getUint16(at+6)/2;
   for(let s=0;s<count;s++){
    const end=v.getUint16(at+14+2*s),start=v.getUint16(at+16+2*count+2*s),delta=v.getInt16(at+16+4*count+2*s),range=v.getUint16(at+16+6*count+2*s),spot=at+16+6*count+2*s;
    for(let c=start;c<=end&&c<0xffff;c++){
     const glyph=range?v.getUint16(spot+range+2*(c-start)):c+delta&0xffff;
     if(glyph)found.add(c);
    }
   }
  }else if(format===12){
   for(let g=0,groups=v.getUint32(at+12);g<groups;g++)for(let c=v.getUint32(at+16+12*g),end=v.getUint32(at+20+12*g);c<=end;c++)found.add(c);
  }
 }
 return [...found].sort((a,b)=>a-b);
}
// Family names inside a cut. Copyright, licence and the reserved-name notice stay as written.
function rename(font,from,to){
 const parts=tables(font),name=parts.get('name'),v=view(name),count=v.getUint16(2),base=v.getUint16(4);
 const swap=s=>s.split(from).join(to).split(from.replace(/ /g,'')).join(to.replace(/ /g,''));
 const records=[];let length=0;
 for(let i=0;i<count;i++){
  const at=6+12*i,platform=v.getUint16(at),id=v.getUint16(at+6);
  let bytes=name.subarray(base+v.getUint16(at+10),base+v.getUint16(at+10)+v.getUint16(at+8));
  if([1,3,4,6,16,18,21,25].includes(id)){
   const wide=platform!==1;let text='';
   if(wide)for(let j=0;j<bytes.length;j+=2)text+=String.fromCharCode(bytes[j]<<8|bytes[j+1]);else text=String.fromCharCode(...bytes);
   text=swap(text);
   bytes=new Uint8Array(wide?text.length*2:text.length);
   for(let j=0;j<text.length;j++){const c=text.charCodeAt(j);if(wide){bytes[2*j]=c>>8;bytes[2*j+1]=c&255}else bytes[j]=c<128?c:63}
  }
  records.push([name.subarray(at,at+8),bytes]);length+=bytes.length;
 }
 const out=new Uint8Array(6+12*count+length),o=view(out);
 o.setUint16(0,0);o.setUint16(2,count);o.setUint16(4,6+12*count);
 let offset=0;
 records.forEach(([head,bytes],i)=>{out.set(head,6+12*i);o.setUint16(6+12*i+8,bytes.length);o.setUint16(6+12*i+10,offset);out.set(bytes,6+12*count+offset);offset+=bytes.length});
 parts.set('name',out);
 return assemble(parts);
}

// --- The subsetter -------------------------------------------------------------------
export const engine=bytes=>WebAssembly.compile(bytes);
// One run of the subsetter in fresh memory. `only` is a list of glyph numbers: with it the
// glyphs keep their numbers and nothing else is pulled in by the font's own substitutions.
async function run(module,font,{unicodes,axes:pins={},names=false,only=null,keep=false,drop=[]}){
 const {exports:x}=await WebAssembly.instantiate(module,{});x._initialize?.();
 const p=x.malloc(font.length);new Uint8Array(x.memory.buffer).set(font,p);
 const blob=x.hb_blob_create(p,font.length,2,0,0),face=x.hb_face_create(blob,0),input=x.hb_subset_input_create_or_fail();
 const all=n=>{const s=x.hb_subset_input_set(input,n);x.hb_set_clear(s);x.hb_set_invert(s)};
 if(only){const g=x.hb_subset_input_set(input,0);for(const id of only)x.hb_set_add(g,id)}
 else if(unicodes){const u=x.hb_subset_input_unicode_set(input);for(const c of unicodes)x.hb_set_add(u,c)}
 else all(1);
 if(keep&&!only)all(0);
 for(const t of drop)x.hb_set_add(x.hb_subset_input_set(input,3),tag(t));
 all(4);all(5);all(6);all(7); // every name record, name language, layout feature and script
 // 0x80 glyph names, 0x40 keep the .notdef outline, 0x20 pass unknown tables through, 0x08 legacy
 // name records, 0x02 glyphs keep their numbers, 0x200 do not follow substitutions.
 x.hb_subset_input_set_flags(input,(names?0x80:0)|0x40|0x20|0x08|(only||keep?0x02:0)|(only?0x200:0));
 for(const [axis,value] of Object.entries(pins)){
  if(!x.hb_subset_input_pin_axis_location(input,face,tag(axis),value))throw Error('The font has no axis '+axis+'.');
 }
 const made=x.hb_subset_or_fail(face,input);let out=null;
 if(made){const b=x.hb_face_reference_blob(made),at=x.malloc(4),data=x.hb_blob_get_data(b,at);out=new Uint8Array(x.memory.buffer).slice(data,data+x.hb_blob_get_length(b))}
 return out;
}
// A cut that still has axes must still carry the table that moves its outlines.
function sound(font,variable){
 if(!font)return false;
 const t=tables(font);
 return variable?t.has('fvar')&&t.has('gvar'):!t.has('fvar');
}
function variations(gvar){
 const v=view(gvar),axisCount=v.getUint16(4),shared=v.getUint16(6),sharedAt=v.getUint32(8),glyphs=v.getUint16(12),long=v.getUint16(14)&1,dataAt=v.getUint32(16);
 const offset=i=>long?v.getUint32(20+4*i):v.getUint16(20+2*i)*2;
 const key=at=>{let s='';for(let i=0;i<axisCount*2;i++)s+=String.fromCharCode(gvar[at+i]);return s};
 return {axisCount,glyphs,tuples:Array.from({length:shared},(_,i)=>key(sharedAt+i*axisCount*2)),data:i=>gvar.subarray(dataAt+offset(i),dataAt+offset(i+1))};
}
// Join the variation tables of the parts. Each part numbers the shared tuples its own way.
function join(parts,count){
 let axisCount=0;const tuples=new Map(),data=Array(count).fill(null);
 for(const {gvar,only} of parts){
  const part=variations(gvar);axisCount=part.axisCount;
  const number=part.tuples.map(t=>{if(!tuples.has(t))tuples.set(t,tuples.size);return tuples.get(t)});
  for(const id of only){
   if(id>=part.glyphs)continue;
   const d=part.data(id).slice(),v=view(d);
   if(d.length){
    let at=4;
    for(let i=0,n=v.getUint16(0)&0xfff;i<n;i++){
     const index=v.getUint16(at+2);
     if(!(index&0x8000))v.setUint16(at+2,index&0xf000|number[index&0xfff]);
     at+=4+(index&0x8000?axisCount*2:0)+(index&0x4000?axisCount*4:0);
    }
   }
   data[id]=d;
  }
 }
 if(tuples.size>0xfff)throw Error('Too many shared tuples to join.');
 const sharedAt=20+4*(count+1),dataAt=sharedAt+tuples.size*axisCount*2;
 let size=dataAt;const where=data.map(d=>{const at=size;size+=(d?d.length:0)+1&~1;return at});
 const out=new Uint8Array(size),v=view(out);
 v.setUint16(0,1);v.setUint16(4,axisCount);v.setUint16(6,tuples.size);v.setUint32(8,sharedAt);v.setUint16(12,count);v.setUint16(14,1);v.setUint32(16,dataAt);
 where.forEach((at,i)=>{v.setUint32(20+4*i,at-dataAt);if(data[i])out.set(data[i],at)});
 v.setUint32(20+4*count,size-dataAt);
 for(const [t,i] of tuples)for(let j=0;j<t.length;j++)out[sharedAt+i*axisCount*2+j]=t.charCodeAt(j);
 return out;
}
// pick: {unicodes: [code points] or null for every character, axes: {tag: value} for each
// axis to fix, names: keep glyph names (desktop files)}.
// Returns {font, parts}: parts is 1 for a single run of the subsetter.
export async function cut(module,font,pick){
 const variable=Object.keys(pick.axes||{}).length<view(tables(font).get('fvar')).getUint16(8);
 // pick.split is for the checks: it takes the long way round even when the short one works.
 let out=pick.split?null:await run(module,font,pick),parts=1;
 if(!sound(out,variable)){
  // First the characters alone, which fixes the glyph numbers. Then the axes: once for
  // everything but the variation table, and once per part for that table.
  const chosen=await run(module,font,{...pick,axes:{}});
  if(!sound(chosen,true))throw Error('Could not cut the font.');
  const count=view(tables(chosen).get('maxp')).getUint16(4);
  const body=await run(module,chosen,{axes:pick.axes,names:pick.names,keep:true,drop:['gvar']});
  if(!body||!tables(body).has('fvar'))throw Error('Could not cut the font.');
  for(parts=2;;parts*=2){
   if(parts>32)throw Error('Could not cut the font.');
   const made=[];
   for(let i=0;i<parts;i++){
    const only=span(Math.floor(count*i/parts),Math.floor(count*(i+1)/parts)-1);
    const piece=await run(module,chosen,{axes:pick.axes,only,drop:['GSUB','GPOS','GDEF']});
    if(!sound(piece,true))break;
    made.push({only,gvar:tables(piece).get('gvar')});
   }
   if(made.length<parts)continue;
   const whole=tables(body);whole.set('gvar',join(made,count));
   out=assemble(whole);break;
  }
 }
 if(naming.family!==naming.release)out=rename(out,naming.release,naming.family);
 return {font:out,parts};
}
