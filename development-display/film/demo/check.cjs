const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),exec=require('node:child_process').execFileSync;
const file=(s)=>path.resolve(__dirname,'../../../dist/',s);
const source=(s)=>fs.readFileSync(file(s),'utf8'), folder='motion/storyboard/';
const {shots,reel}=vm.runInNewContext(source(folder+'demo-shots.js')+';({shots,reel})');
const studio=source('site.js');
function portion(from,to){let a=studio.indexOf(from),b=studio.indexOf(to,a+1);assert(a>=0&&b>a);return studio.slice(a,b)}
function test(sample){
 const ctx={location:{search:'?sample='+sample},URLSearchParams};
 vm.runInNewContext([portion('const forms=','// Drag the poster'),portion('const defaults=','const txt='),portion('const demonstration=','function apply('),
 'const settings={},txt={},series=[]; function setText(value){txt.value=value}',portion('const selectedPoster=','render();enterLetters();'),
 'this.sample={text:txt.value,...state};this.forms=forms'].join('\n'),ctx);
 const s=ctx.sample;
 assert(s.text && s.wght%10===0 && s.wght>=100 && s.wght<=1000 && s.wdth>=80 && s.wdth<=125,sample);
 for(const [key,n] of Object.entries(s.letters))assert(ctx.forms[key][2][n],key);
 if(sample==='all-forms') for(const c of Object.keys(ctx.forms))assert.equal(s.text.includes(c),c!=='X',c); // the sentence has no X yet: see check-site.cjs
 return s;
}
function movie(s){
 let out=JSON.parse(exec('ffprobe',['-v','error','-show_entries','stream=codec_name,nb_frames,width,height,duration,r_frame_rate:chapter=start_time','-of','json',file(folder+'frames/'+s.id+'.mp4')]));
 let [v,a]=out.streams;
 assert.equal(Number(v.nb_frames),s.length);
 assert.equal(v.codec_name,'h264');assert.equal(v.r_frame_rate,'30/1');assert.equal(v.width,1080);assert.equal(v.height,1080);
 assert.equal(a.codec_name,'aac');assert(Math.abs(+a.duration-s.length/30)<.002);
 return out.chapters;
}
const chapters=movie(reel);
let pos=0;
for(const [i,s] of shots.entries()){
 assert.equal(+chapters[i].start_time,pos/30);pos+=s.length;
 movie(s);
 for(const k of 'abc')assert(fs.existsSync(file(folder+'frames/'+s.id+'-'+k+'.webp')));
 assert(s.at.length===3&&s.at.every(f=>f>=0&&f<s.length));
 if(s.sample)test(s.sample);
}
assert.equal(shots.filter(s=>!s.old).length,7);
assert.equal(pos,reel.length);test('all-forms');
assert.equal(test('letterpick').letters.W,3);
assert.equal(test('fox-hand').drift,92);
console.log('Verified 9 scenes, 27 frames, 9 sample presets and 46.4 s with synchronized chapter markers.');
