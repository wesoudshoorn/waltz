const fs=require('fs'),vm=require('vm'),path=require('path');
const context=vm.createContext({ClipperLib:require('./clipper.js'),console});
for(const filename of ['geometry.js','accents.js','punctuation.js']) if(fs.existsSync(path.join(__dirname,filename))) vm.runInContext(fs.readFileSync(path.join(__dirname,filename),'utf8'),context,{filename});
const result=vm.runInContext(`(()=>{
 let weights=[100,200,300,400,500,600,700,800,900,1000], all=new Set([...WaltzGeometry.chars, ...'[]']);
 if(typeof accentChars!=='undefined')for(let c of accentChars)all.add(c);
 if(typeof punctuationInventory!=='undefined')for(let c of punctuationInventory)all.add(c);
 if(typeof punctuationSequenceInventory!=='undefined')for(let c of punctuationSequenceInventory)all.add(c);
 all.delete(' ');all.delete('\\n');
 let alternates={A:[0,2],Y:[1,2],M:[1,2],W:[1,2,3],V:[1,2],N:[1],P:[1]};
 let inventory=[];
 for(let c of all) {
   let alt=WaltzGeometry.defaultAlt(c);
   inventory.push({c,alt,isDefault:true});
   if(alternates[c]) for(let a of alternates[c]) inventory.push({c,alt:a,isDefault:false});
 }
 let axes=[{name:'Weight',tag:'wght',min:100,default:400,max:1000},{name:'Width',tag:'wdth',min:80,default:100,max:160},{name:'Cutter Radius',tag:'CUTR',min:0,default:3,max:12},{name:'Eccentricity',tag:'ECCN',min:-100,default:0,max:100}];
 let locations={};let defaults=Object.fromEntries(axes.map(a=>[a.name,a.default]));
 for(let weight of weights)locations[weight]={...defaults,Weight:weight};
 // Axis responses at weight ends & regular; cross-axis responses other than weight remain approximated.
 for(let weight of [100,400,1000])for(let a of axes.slice(1))for(let value of [a.min,a.max])locations[weight+'-'+a.tag+'-'+value]={...defaults,Weight:weight,[a.name]:value};
 let masters={};for(let [id,loc] of Object.entries(locations)) {
  let weight=loc.Weight;
  let b=WaltzGeometry.settings(weight,{drift:0,wear:0});
  let overrides={drift:0,wear:0,width:b.width*loc.Width/100,cutterRadius:loc['Cutter Radius'],eccentricity:loc.Eccentricity};
  let opts=WaltzGeometry.settings(weight,overrides);
  let glyphs={};for(let g of inventory){
   try{
     let data=null;
     if(typeof accentedGlyph==='function')data=accentedGlyph(g.c,opts,g.alt,1);
     if(!data&&typeof punctuationGlyph==='function')data=punctuationGlyph(g.c,opts,g.alt,1);
     if(!data)data=WaltzGeometry.render(g.c,weight,overrides,g.alt);
     if(data.path)glyphs[g.c+'|'+g.alt]={w:data.w,path:data.path,profile:data.profile||[]};
   }catch(e){console.log('FAIL',g.c,weight,e.message)}
  }
  masters[id]=glyphs;console.log('Master',id,Object.keys(glyphs).length);
 }
 let kern=[]; let m=masters[400],opts=WaltzGeometry.settings(400,{drift:0,wear:0});
 let eligible=inventory.filter(g=>g.c.length===1&&/\\p{L}/u.test(g.c));
 for(let a of eligible)for(let b of eligible){let p=m[a.c+'|'+a.alt],q=m[b.c+'|'+b.alt];if(!p||!q)continue;let k=WaltzGeometry.pair(p,q,opts); if(k>0.6)kern.push({a:a.c+'|'+a.alt,b:b.c+'|'+b.alt,k});}
 return {weights,axes,locations,inventory,masters,kern};})()`,context,{timeout:240000});
fs.writeFileSync(path.join(__dirname,'font-geometry-v07.json'),JSON.stringify(result));
console.log('Exported',result.inventory.length,'glyphs',Object.keys(result.locations).length,'masters',result.kern.length,'kerning pairs');
