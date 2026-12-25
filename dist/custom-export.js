/* Static TTF from the actual browser outlines. No external font library. */
(function(root){
'use strict';
const W=(n)=>{let a=[];return {a,u8(v){a.push(v&255);return this},u16(v){a.push(v>>>8&255,v&255);return this},i16(v){return this.u16(v)},u32(v){a.push(v>>>24&255,v>>>16&255,v>>>8&255,v&255);return this},ascii(s){for(let c of s)a.push(c.charCodeAt(0)&255);return this},bytes(v){for(let x of v)a.push(x);return this},zero(n){while(n-->0)a.push(0);return this},data(){return Uint8Array.from(a)}}};
const area=p=>p.reduce((s,v,i)=>{let q=p[(i+1)%p.length];return s+v[0]*q[1]-q[0]*v[1]},0)/2;
function contains(p,q){let b=false;for(let i=0,j=p.length-1;i<p.length;j=i++){let a=p[i],c=p[j];if((a[1]>q[1])!==(c[1]>q[1])&&q[0]<(c[0]-a[0])*(q[1]-a[1])/(c[1]-a[1])+a[0])b=!b}return b}
function clean(g,G){let ps=G.samplePathContours(g.path,9).map(p=>p.map(([x,y])=>[Math.round(x*10+75),Math.round((100-y)*10)])).map(p=>p.filter((v,i)=>!i||v[0]!==p[i-1][0]||v[1]!==p[i-1][1])).map(p=>{if(p.length>1&&String(p[0])===String(p.at(-1)))p.pop();return p}).filter(p=>p.length>2&&Math.abs(area(p))>=3);
return ps.map(p=>{let depth=ps.filter(q=>q!==p&&Math.abs(area(q))>Math.abs(area(p))&&contains(q,p[0])).length;let want=depth%2?1:-1;return Math.sign(area(p))===want?p:p.slice().reverse()})}
function glyphData(ps){if(!ps.length)return {data:new Uint8Array(0),b:[0,0,0,0],points:0,contours:0};let vs=ps.flat(),xs=vs.map(p=>p[0]),ys=vs.map(p=>p[1]),b=[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)],a=W().i16(ps.length);b.forEach(v=>a.i16(v));let i=-1;ps.forEach(p=>{i+=p.length;a.u16(i)});a.u16(0);vs.forEach(()=>a.u8(1));for(let dim of [0,1]){let prev=0;for(let v of vs){a.i16(v[dim]-prev);prev=v[dim]}}return {data:a.data(),b,points:vs.length,contours:ps.length}}
function checksum(a){let sum=0;for(let i=0;i<a.length;i+=4)sum=(sum+(((a[i]||0)<<24)|((a[i+1]||0)<<16)|((a[i+2]||0)<<8)|(a[i+3]||0)))>>>0;return sum}
function sfnt(t){let keys=Object.keys(t).sort(),n=keys.length,p=2**Math.floor(Math.log2(n)),h=W().u32(0x00010000).u16(n).u16(p*16).u16(Math.log2(p)).u16(n*16-p*16),offset=12+16*n,body=W(),head=0;for(let k of keys){let v=t[k];h.ascii(k).u32(checksum(v)).u32(offset).u32(v.length);if(k==='head')head=offset;body.bytes(v);let pad=(4-v.length%4)%4;body.zero(pad);offset+=v.length+pad}let out=W().bytes(h.data()).bytes(body.data()).data(),adj=(0xB1B0AFBA-checksum(out))>>>0;new DataView(out.buffer).setUint32(head+8,adj);return out}
const caps='ABCDEFGHIJKLMNOPQRSTUVWXYZ',cvGlyphs='AYMWVNP';
const alts={A:[0,2],Y:[1,2],M:[1,2],W:[1,2,3],V:[1,2],N:[1],P:[1]};
function build(state={},G=typeof WaltzGeometry!=='undefined'?WaltzGeometry:null,font){
 if(!G)throw Error('Glyph engine unavailable');
 // font-name.js: what the font may be called, and the notices every font file carries.
 if(!font?.naming||!font?.notice)throw Error('Font name and licence unavailable');
 let weight=Math.max(100,Math.min(1000,+state.weight||400)),width=Number(state.width??100),cutter=Number(state.cutter??3),ecc=Number(state.eccentricity??0);
 let extras=[...(typeof accentChars!=='undefined'?accentChars:[]),...(typeof punctuationInventory!=='undefined'?punctuationInventory:[])];
 let inventory=[...new Set([...G.chars,...extras,...caps,'[',']'])].filter(c=>[...c].length===1&&c!==' ');
 let baseOpt={width,cutterRadius:cutter,eccentricity:ecc,terminalRadius:Number(state.terminalRadius??.7),insideAcute:Number(state.insideAcute??100),insideObtuse:Number(state.insideObtuse??100),outsideAcute:Number(state.outsideAcute??100),outsideObtuse:Number(state.outsideObtuse??100),wear:0,drift:0};
 // Width used as nominal multiplier, not post-transform of the outlines.
 const getOpt=(c)=>{let b=c.normalize('NFD')[0],o=state.overrides?.[c]??state.overrides?.[b]??{},f=state.features||{},i=cvGlyphs.indexOf(b),v=Number(f['cv'+String(i+1).padStart(2,'0')]||0),chosen=Number.isInteger(o.alt)?o.alt:v>0?alts[b]?.[v-1]:undefined;
 let options=G.settings(weight,{...baseOpt,glyphWidths:{[b]:Number(o.width??100),[c]:Number(o.width??100)},glyphEccentricities:{[b]:Number(o.eccentricity??ecc),[c]:Number(o.eccentricity??ecc)},variantLock:false});
 return {options,chosen:chosen??G.defaultAlt(c)}}
 let glyphs=[glyphData([[[75,0],[75,1000],[675,1000],[675,0]],[[150,100],[600,100],[600,900],[150,900]]]),glyphData([])],adv=[750,360],map=new Map([[32,1],[160,1]]),forms={},omitted=[];
 for(let c of inventory){let {options,chosen}=getOpt(c),g=G.get(c,options,chosen),p=clean(g,G);if(!p.length){omitted.push(c);continue}let i=glyphs.length;map.set(c.codePointAt(0),i);if(c.toUpperCase()===c&&c.toLowerCase()!==c&&[...c.toLowerCase()].length===1)map.set(c.toLowerCase().codePointAt(0),i);glyphs.push(glyphData(p));adv.push(Math.max(100,Math.round(g.w*10+150)));forms[c]={g,i,options}}
 const all=glyphs.flatMap(g=>g.b),b=[Math.min(...glyphs.map(g=>g.b[0])),Math.min(...glyphs.map(g=>g.b[1])),Math.max(...glyphs.map(g=>g.b[2])),Math.max(...glyphs.map(g=>g.b[3]))],n=glyphs.length;
 let glyf=W(),loca=W(),hm=W();for(let i=0;i<n;i++){let g=glyphs[i];loca.u32(glyf.a.length);glyf.bytes(g.data);if(glyf.a.length%2)glyf.zero(1);hm.u16(adv[i]).i16(g.b[0])}loca.u32(glyf.a.length);
 let head=W().u32(0x10000).u32(0x00070000).u32(0).u32(0x5F0F3CF5).u16(3).u16(1400).u32(0).u32(Math.floor(Date.now()/1000)+2082844800).u32(0).u32(Math.floor(Date.now()/1000)+2082844800);b.forEach(v=>head.i16(v));head.u16(0).u16(8).i16(2).i16(1).i16(0);
 let hhea=W().u32(0x10000).i16(1350).i16(-400).i16(75).u16(Math.max(...adv)).i16(b[0]).i16(Math.min(...glyphs.map((g,i)=>adv[i]-g.b[2]))).i16(b[2]).i16(1).i16(0).i16(0).zero(8).i16(0).u16(n);
 let maxp=W().u32(0x10000).u16(n).u16(Math.max(...glyphs.map(g=>g.points))).u16(Math.max(...glyphs.map(g=>g.contours))).u16(0).u16(0).u16(1).zero(16);
 let cps=[...map].sort((a,b)=>a[0]-b[0]),bmp=cps.filter(x=>x[0]<65535),seg=[...bmp,[65535,0]],sc=seg.length,pow=2**Math.floor(Math.log2(sc));
 let f4=W().u16(4).u16(16+8*sc).u16(0).u16(sc*2).u16(pow*2).u16(Math.log2(pow)).u16(sc*2-pow*2);seg.forEach(([cp])=>f4.u16(cp));f4.u16(0);seg.forEach(([cp])=>f4.u16(cp));seg.forEach(([cp,id])=>f4.u16((id-cp)&65535));seg.forEach(()=>f4.u16(0));
 let f12=W().u16(12).u16(0).u32(16+cps.length*12).u32(0).u32(cps.length);cps.forEach(([cp,id])=>f12.u32(cp).u32(cp).u32(id));
 let cmap=W().u16(0).u16(2).u16(3).u16(1).u32(20).u16(3).u16(10).u32(20+f4.a.length).bytes(f4.data()).bytes(f12.data());
 let ident=String(Date.now()).slice(-8),family=font.naming.family+' Custom '+ident,postName=font.naming.file+'-Custom-'+ident;
 // Copyright, licence and licence URL travel in the file, in the Mac record as well as the Windows one, as build.py writes them.
 let legal=[0,13,14].map(id=>[id,font.notice[id]]),names=[...legal.map(r=>[1,0,0,...r]),...[...legal,[1,family],[2,'Regular'],[3,postName+';0.7'],[4,family],[5,'Version 0.700 Custom'],[6,postName],[16,family],[17,'Regular']].sort((a,b)=>a[0]-b[0]).map(r=>[3,1,0x409,...r])];
 let name=W().u16(0).u16(names.length).u16(6+12*names.length),str=W();for(let [pid,eid,lid,id,s] of names){let a=W();if(pid===1)a.ascii(s);else for(let c of s)a.u16(c.charCodeAt(0));name.u16(pid).u16(eid).u16(lid).u16(id).u16(a.a.length).u16(str.a.length);str.bytes(a.data())}name.bytes(str.data());
 let os2=W().u16(4).i16(Math.round(adv.reduce((a,b)=>a+b,0)/n)).u16(Math.min(1000,weight)).u16(Math.max(1,Math.min(9,Math.round(width/25)+1))).u16(0);
 [650,600,0,80,650,600,0,400,65,300,0].forEach(v=>os2.i16(v));os2.zero(10).u32(1).u32(0).u32(0).u32(0).ascii('WALT').u16(64).u16(Math.min(...bmp.map(x=>x[0]))).u16(Math.max(...bmp.map(x=>x[0]))).i16(1350).i16(-400).i16(75).u16(Math.max(1350,b[3])).u16(Math.max(400,-b[1])).u32(1).u32(0).i16(1000).i16(1000).u16(0).u16(32).u16(1);
 let post=W().u32(0x30000).u32(0).i16(-120).i16(40).u32(0).zero(16);
 let tables={head:head.data(),hhea:hhea.data(),maxp:maxp.data(),glyf:glyf.data(),loca:loca.data(),hmtx:hm.data(),cmap:cmap.data(),name:name.data(),post:post.data(),'OS/2':os2.data()};
 // Optical kern table for letter pairs, including Polish/European accents. Legacy kern is supported by most desktop shapers.
 if(state.features?.kerning!==false){let eligible=Object.entries(forms).filter(([c])=>/\p{L}/u.test(c)),pairs=[], priority=new Set(Object.entries(forms).filter(([c])=>(caps+'ĄĆĘŁŃÓŚŹŻ').includes(c)).map(([,r])=>r.i));for(let [c,l] of eligible)for(let [d,r] of eligible){let k=G.pair(l.g,r.g,l.options),v=-Math.round(Math.min(20,k*.72)*10);if(v< -8)pairs.push([l.i,r.i,v])}pairs.sort((a,b)=>(Number(priority.has(b[0]))+Number(priority.has(b[1])))-(Number(priority.has(a[0]))+Number(priority.has(a[1])))||a[2]-b[2]);pairs=pairs.slice(0,10918).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);if(pairs.length){let m=pairs.length,p=2**Math.floor(Math.log2(m)),k=W().u16(0).u16(1).u16(0).u16(14+m*6).u16(1).u16(m).u16(p*6).u16(Math.log2(p)).u16(m*6-p*6);pairs.forEach(([a,b,v])=>k.u16(a).u16(b).i16(v));tables.kern=k.data()}}
 return {bytes:sfnt(tables),glyphCount:n,codepoints:map.size,omitted,family}
}
root.WaltzCustomExport={build};
if(typeof document!=='undefined')document.addEventListener('click',e=>{let b=e.target.closest('#custom-font-export');if(!b)return;e.preventDefault();let prev=b.textContent;b.disabled=true;b.textContent='Building font…';setTimeout(async()=>{try{let font=await import('./font-name.js'),state=root.waltzCustomState();let f=build(state,undefined,font),blob=new Blob([f.bytes],{type:'font/ttf'}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=font.naming.file+'-Custom.ttf';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);b.textContent='Exported '+f.glyphCount+' glyphs';let status=document.getElementById('custom-export-status');if(status)status.textContent='Static TTF · '+f.codepoints+' Unicode mappings · selected outlines baked in. '+(f.omitted.length?'Omitted: '+f.omitted.join(' '):'');}catch(err){b.textContent='Export failed';console.error(err);let status=document.getElementById('custom-export-status');if(status)status.textContent=err.message}finally{b.disabled=false;setTimeout(()=>b.textContent=prev,3500)}},30)});
})(typeof window!=='undefined'?window:globalThis);
