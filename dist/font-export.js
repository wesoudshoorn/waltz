// Start the font worker only when the Download page needs a custom file.
(()=>{
 'use strict';
 // Packing a WOFF2 is the slow part, seconds for a large variable file, and it cannot be
 // interrupted. So three things keep the page quick:
 //  - a file that is no longer wanted is dropped by stopping the worker in the middle of it;
 //  - the next worker is handed the tools the first one fetched and unpacked (kept);
 //  - a file once made is kept (made), so going back to a choice costs nothing.
 let worker,count=0,job=null,kept=null,fresh=false;
 const made=new Map(),room=16;
 function stop(){worker?.terminate();worker=null}
 function start(){
  worker=new Worker('font-worker.js',{type:'module'});fresh=true;
  worker.onmessage=({data})=>{
   if(data.tools){kept=data.tools;return}
   if(!job||data.id!==job.id)return;
   if(data.early){job.early?.(data);return}
   const done=job;job=null;
   if(data.error)return done.reject(Error(data.error));
   made.set(done.key,data);
   if(made.size>room)made.delete(made.keys().next().value);
   done.resolve(data);
  };
  worker.onerror=event=>{
   const failed=job;job=null;stop();
   failed?.reject(Error(event.message||'The font tools did not load.'));
  };
  return worker;
 }
 // pick: {scope:'all'|'western'|'basic'|'typed', text, fixed:{wght:750,…}, format:'woff2'|'ttf'}
 // Resolves with {file, name, characters, …}, or with null when a newer request replaced this one.
 // early({name, characters}) is called as soon as the font is cut, before it is packed.
 function cut(pick,early){
  const key=JSON.stringify(pick);
  // Asked again for the file already being made: keep waiting for that one.
  if(job&&job.key===key){job.early=early;return job.promise}
  if(job){job.resolve(null);job=null;stop()}
  if(made.has(key))return Promise.resolve(made.get(key));
  let mine;
  const promise=new Promise((resolve,reject)=>{
   mine=job={id:++count,key,resolve,reject,early};
   try{
    const to=worker||start(),message={id:job.id,pick};
    if(fresh&&kept)message.tools=kept;
    fresh=false;to.postMessage(message);
   }catch(error){job=null;reject(error)}
  });
  mine.promise=promise;
  return promise;
 }
 // 986 KB, 4.76 MB. Sizes are counted in thousands of bytes, as the page shell does.
 const size=n=>n<999500?Math.max(1,Math.round(n/1000))+' KB':(n/1e6).toFixed(2)+' MB';
 window.WaltzFont={cut,size,started:()=>!!(worker||kept)};
})();
