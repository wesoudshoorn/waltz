(()=>{
 const photos=document.getElementById('photos'),level=document.getElementById('ink-level');
 function update(){
  photos.style.setProperty('--outline-opacity',Number(level.value)/100);
  document.querySelector('output[for="ink-level"]').value=level.value+'%';
  level.setAttribute('aria-valuetext',level.value+' percent');
  window.paintRange(level);
 }
 level.addEventListener('input',update);
 update();
})();
// Older comparison bookmarks now lead straight to the corresponding photograph.
(()=>{
 const archive=document.getElementById('references');
 if(!archive)return;
 const url=new URL(location.href),id=url.searchParams.get('photo');
 if(!id&&!['#compare','#words','#steel'].includes(url.hash))return;
 const target=(id&&document.getElementById('photo-'+id))||archive;
 url.searchParams.delete('view');url.searchParams.delete('photo');url.hash=target.id;
 history.replaceState(null,'',url);
 requestAnimationFrame(()=>target.scrollIntoView({block:'start',behavior:'instant'}));
})();
