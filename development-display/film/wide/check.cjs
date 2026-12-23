const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict'),run=require('node:child_process').execFileSync;
const directory=path.resolve(__dirname,'../../../dist/motion/film');
const src=p=>fs.readFileSync(path.resolve(directory,p),'utf8');
const html=src('index.html'),js=src('watch.js');
for(const m of html.matchAll(/(?:src|href)="([^"#]+)"/g))assert(fs.existsSync(path.resolve(directory,m[1].split('?')[0])),m[1]);
const paths=[...html.matchAll(/data-pos="([\d.]+)"/g)].map(m=>+m[1]);
for(const [name,num] of [['Waltz-Work-16x9',2688],['Waltz-Work-NP28',192],['Waltz-Work-Fold',288]]){
 const file=path.join(directory,name+'.mp4');
 const {streams,chapters}=JSON.parse(run('ffprobe',['-v','error','-show_streams','-show_chapters','-of','json',file]));
 let v=streams[0];assert.equal(+v.nb_frames,num);
 assert.equal(v.codec_name,'h264');assert.equal(v.width,1920);assert.equal(v.height,1080);assert.equal(v.r_frame_rate,'50/1');
 if(num===288)assert.equal(+streams[1].duration,+v.duration);
 if(num===2688){
  assert.equal(streams[1].codec_name,'aac');assert.equal(+streams[1].duration,+v.duration);assert.equal(chapters.length,14);
  for(const t of paths)assert(chapters.some(c=>+c.start_time===t));
 }
 assert(fs.statSync(file).size<25000000);
}
const common=src('../storyboard/demo-shots.js'), file=path.resolve(__dirname,'../demo/check.cjs');
const aperture=fs.readFileSync(file,'utf8').split('function movie(s)')[0];
vm.runInNewContext(aperture+";for(const key of ['wide-i','fox-wide','masthead','letterpick','all-forms','two-ws']) test(key);assert.equal(test('masthead').letters.M,1);assert.equal(test('classic-ws').letters.W,1);assert.equal(test('wide-i').letters.I,1);",{require,__dirname:path.dirname(file),URLSearchParams});
console.log('Verified all three 50 fps exports, 14 chapter boundaries, all player paths and new editor links.');
