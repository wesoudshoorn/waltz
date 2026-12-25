// A smaller font file, made in the visitor's browser: the Download page and the
// Playground's "This style" button both ask here. Nothing is fetched until the first
// request. Then a worker starts (font-worker.js) and loads the tools and the release font.
(()=>{
 'use strict';
 let worker,count=0;
 const waiting=new Map();
 function start(){
  if(worker)return worker;
  worker=new Worker('font-worker.js',{type:'module'});
  worker.onmessage=({data})=>{
   const job=waiting.get(data.id);if(!job)return;
   waiting.delete(data.id);
   if(data.error)job.reject(Error(data.error));else job.resolve(data.dropped?null:data);
  };
  worker.onerror=event=>{
   for(const job of waiting.values())job.reject(Error(event.message||'The font tools did not load.'));
   waiting.clear();worker.terminate();worker=null;
  };
  return worker;
 }
 // pick: {scope:'all'|'western'|'basic'|'typed', text, fixed:{wght:750,…}, format:'woff2'|'ttf'}
 // Resolves with {file, name, characters, …}, or with null when a newer request replaced this one.
 function cut(pick){
  return new Promise((resolve,reject)=>{
   const id=++count;waiting.set(id,{resolve,reject});
   try{start().postMessage({id,pick})}catch(error){waiting.delete(id);reject(error)}
  });
 }
 function save(file,name){
  const link=document.createElement('a'),url=URL.createObjectURL(new Blob([file],{type:name.endsWith('.ttf')?'font/ttf':'font/woff2'}));
  link.href=url;link.download=name;document.body.append(link);link.click();link.remove();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
 }
 // 986 KB, 4.76 MB. Sizes are counted in thousands of bytes, as the page shell does.
 const size=n=>n<999500?Math.max(1,Math.round(n/1000))+' KB':(n/1e6).toFixed(2)+' MB';
 window.WaltzFont={cut,save,size,started:()=>!!worker};
})();
