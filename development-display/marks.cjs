// Match the original WW circular mill mark in the Studio. No substituted type.
const fs=require('fs'),vm=require('vm'),root=require('path').resolve(__dirname,'../dist');
const c={ClipperLib:require(root+'/clipper.js')}; c.window=c;
for(const f of ['geometry.js','accents.js','punctuation.js','specimen/proportions.js']) vm.runInNewContext(fs.readFileSync(root+'/'+f,'utf8'),c);
const G=c.WaltzGeometry, w=G.get('W',G.settings(900),G.defaultAlt('W'));
const factor=113/(2*w.w+5);
fs.writeFileSync(root+'/mill.svg','<svg xmlns="http://www.w3.org/2000/svg" viewBox="8 8 144 144" fill="#ff602a" fill-rule="evenodd"><circle cx="80" cy="80" r="69" fill="none" stroke="#ff602a" stroke-width="5"/><g transform="translate(23.5 '+(80-factor*50)+') scale('+factor+')"><path d="'+w.path+'"/><path transform="translate('+(w.w+5)+' 0)" d="'+w.path+'"/></g></svg>');
// The visible stroke centre-lines and the final outline are from the same drawing.
const a=c.WWProportions.letter('A','beam',c.WWProportions.options(610,100)).g;
const paths=a.skeleton.map(s=>'M'+s.points.map(p=>p.map(x=>x.toFixed(3)).join(' ')).join(' L'));
const html='<svg class="drawing" viewBox="-9 -5 106 110" role="img" aria-label="Construction of the Beam A, from stroke centres to the finished outline">'+
 '<defs><clipPath id="cap-limits"><rect x="-4" width="96" height="100"/></clipPath></defs>'+
 '<path class="scaffolding" d="M-8 0H96M-8 100H96M-8 51H96" />'+
 '<g clip-path="url(#cap-limits)"><path d="'+a.path+'" fill-rule="evenodd" class="finished"/>'+
 '<path class="cut" stroke-width="'+a.stroke+'" d="'+paths.join(' ')+'"/>'+
 '<path class="trace" d="'+paths.join(' ')+'"/>'+
 '<circle class="radius" cx="44" cy="51" r="'+(a.stroke/2)+'"/>'+
 '<circle class="axis-point" cx="44" cy="51" r=".85"/></g>'+
 '<path d="'+a.path+'" class="keyline"/></svg>';
fs.writeFileSync(__dirname+'/beam-a.svg',html);
