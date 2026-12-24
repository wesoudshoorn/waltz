(() => {
 'use strict';
 const get=id=>document.getElementById(id);
 const sheet=get('sheet'), film=get('turn'), svg=get('steel'), cue=get('step'), slider=get('position');
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const ticks=get('ticks');
 ticks.innerHTML='<b></b>'.repeat(33)+'<i></i>';
 const stages=[[0,'Scroll to turn'],[.459,'From steel to type'],[.69,'Set the type'],[1,'See the original']];
 let step=0,width,height,travel,request,previous=-1,previousTick,manual=0;
 function measure(){
  width=svg.clientWidth;height=svg.clientHeight;
  travel=Math.max(0,film.offsetHeight-sheet.offsetHeight);
  svg.setAttribute('viewBox',[0,0,width,height].join(' '));
  previous=-1;
  schedule();
 }
 function paint(){
  request=0;
  const raw=reduced.matches?manual:Math.max(0,Math.min(1,(scrollY-film.offsetTop)/Math.max(1,travel)));
  const t=Math.round(raw*2000)/2000;
  if(t===previous||!width||!height)return;
  previous=t;
  const light=beamSequence.paper(t);
  const rgb=[17,18,16].map((c,j)=>Math.round(c+([246,245,239][j]-c)*light));
  sheet.style.setProperty('--sheet','rgb('+rgb.join(',')+')');
  sheet.style.setProperty('--letter',light>.43?'var(--steel)':'var(--stock)');
  svg.innerHTML=beamSequence.frame(t,width,height);
  step=t<.422?0:t<.657?1:t<.975?2:3;
  cue.textContent=reduced.matches&&step===0?'Turn the beam':stages[step][1];
  slider.value=Math.round(t*1000);
  slider.setAttribute('aria-valuetext',Math.round(t*100)+'% · '+['Beam','Section','Barred I','Built to last'][step]);
  ticks.style.setProperty('--at',t*100+'%');
  const dots=width<621?16:32, tick=ticks.children[Math.round(t*dots)*(32/dots)];
  if(tick!==previousTick){previousTick?.classList.remove('current');tick.classList.add('current');previousTick=tick}
 }
 function schedule(){if(!request)request=requestAnimationFrame(paint)}
 function seek(t,animate=false){
  if(reduced.matches){manual=t;schedule();return}
  scrollTo({top:film.offsetTop+travel*t,behavior:animate?'smooth':'instant'});
 }
 slider.addEventListener('input',()=>seek(slider.valueAsNumber/1000));
 cue.onclick=()=>{
  const next=stages[step+1];
  if(next)seek(next[0],true);
  else film.nextElementSibling.scrollIntoView({behavior:reduced.matches?'instant':'smooth'});
 };
 if('ResizeObserver' in window)new ResizeObserver(measure).observe(svg);
 window.addEventListener('resize',measure);
 reduced.addEventListener('change',measure);
 window.addEventListener('scroll',schedule,{passive:true});
 measure();
})();
