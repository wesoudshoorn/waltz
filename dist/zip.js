// A ZIP written in the page: the font a visitor made, its CSS and the licence in one download.
// files: [{name, data: Uint8Array, store}]. `store` is for a file that is packed already
// (a WOFF2). Anything else is deflated where the browser can, and stored where it cannot.
const table=(()=>{
 const t=new Uint32Array(256);
 for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xedb88320^(c>>>1):c>>>1;t[n]=c>>>0}
 return t;
})();
function crc(bytes){
 let c=~0;
 for(let i=0;i<bytes.length;i++)c=table[(c^bytes[i])&255]^(c>>>8);
 return ~c>>>0;
}
async function deflate(data){
 if(typeof CompressionStream!=='function')return null;
 try{
  const out=new Uint8Array(await new Response(new Blob([data]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer());
  return out.length<data.length?out:null;
 }catch{return null}
}
export async function zip(files,when=new Date()){
 const time=when.getHours()<<11|when.getMinutes()<<5|when.getSeconds()>>1,date=Math.max(0,when.getFullYear()-1980)<<9|when.getMonth()+1<<5|when.getDate();
 const text=new TextEncoder(),bodies=[],entries=[];let at=0;
 for(const file of files){
  const name=text.encode(file.name),packed=file.store?null:await deflate(file.data),body=packed||file.data;
  // What both records of a file share: version, UTF-8 names, method, time, checksum and the two sizes.
  const common=new DataView(new ArrayBuffer(26));
  common.setUint16(0,20,true);common.setUint16(2,0x800,true);common.setUint16(4,packed?8:0,true);common.setUint16(6,time,true);common.setUint16(8,date,true);
  common.setUint32(10,crc(file.data),true);common.setUint32(14,body.length,true);common.setUint32(18,file.data.length,true);common.setUint16(22,name.length,true);
  const local=new DataView(new ArrayBuffer(4)),entry=new DataView(new ArrayBuffer(6)),tail=new DataView(new ArrayBuffer(14));
  local.setUint32(0,0x04034b50,true);
  entry.setUint32(0,0x02014b50,true);entry.setUint16(4,20,true);
  tail.setUint32(10,at,true);
  bodies.push(local,common,name,body);entries.push(entry,common,tail,name);
  at+=30+name.length+body.length;
 }
 const end=new DataView(new ArrayBuffer(22));
 end.setUint32(0,0x06054b50,true);end.setUint16(8,files.length,true);end.setUint16(10,files.length,true);
 end.setUint32(12,entries.reduce((n,part)=>n+part.byteLength,0),true);end.setUint32(16,at,true);
 return new Blob([...bodies,...entries,end],{type:'application/zip'});
}
