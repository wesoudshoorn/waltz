// "This style" in the Playground: the setting on screen as one small static font, with
// every character and every alternate letter, and the six axes fixed where the sliders
// stand. Without this script the same links hand over the whole webfont.
// The file is made on the first press (font-export.js); nothing loads before that.
import {axes,naming,title} from './font-name.js';
const field=document.getElementById('editable'),tools=window.WaltzFont,links=[...document.querySelectorAll('.style-file')];
if(field&&tools&&links.length){
 const status=document.getElementById('style-status'),note=document.getElementById('code-note');
 // Read what the editor is showing, as Copy SVG does, not a second copy of its state.
 const fixed=()=>{
  const found=Object.fromEntries(Array.from(getComputedStyle(field).fontVariationSettings.matchAll(/"([\x20-\x7e]{4})"\s+(-?[\d.]+)/g),([,tag,v])=>[tag,+v]));
  return Object.fromEntries(axes.map(a=>[a.tag,Math.min(a.max,Math.max(a.min,found[a.tag]??a.start))]));
 };
 // site.js writes the CSS for this file and asks here what it is called.
 window.WaltzStyle={family:naming.family,fixed,file:()=>title({axes:fixed()})+'.woff2'};
 if(note)note.innerHTML='This CSS is for one small file that holds exactly this style. Get it below, place it beside your stylesheet, paste the CSS and add the class <code>waltz-work</code> to your text.';
 // The first press costs a download of its own. The pages say so beside each button.
 for(const cost of document.querySelectorAll('.style-cost'))cost.hidden=false;
 let made=null,busy=false;
 // The size is shown only for the file that was really made. Change a slider and it goes.
 function label(){
  const fresh=made&&made.key===JSON.stringify(fixed());
  for(const link of links)link.textContent=busy?'Preparing':link.dataset.style+(fresh?' · '+tools.size(made.file.length):'');
 }
 for(const link of links)link.onclick=async event=>{
  event.preventDefault();
  if(busy)return;
  const style=fixed(),key=JSON.stringify(style);
  try{
   if(!made||made.key!==key){
    busy=true;label();if(status)status.textContent='Making the font file.';
    const out=await tools.cut({scope:'all',fixed:style,format:'woff2'});
    if(out)made={key,file:out.file,name:out.name};
   }
   busy=false;
   if(made&&made.key===key){tools.save(made.file,made.name);if(status)status.textContent=made.name+' saved, '+tools.size(made.file.length)+'.'}
  }catch(error){
   busy=false;if(status)status.textContent='The file could not be made. The whole font is on the Download page.';
  }
  label();
 };
 for(const kind of ['input','click','change'])document.addEventListener(kind,event=>{if(!busy&&!links.includes(event.target))requestAnimationFrame(label)});
 label();
}
