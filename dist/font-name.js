// What a font file made on this site is called, and the notices it carries.
//
// Keep the reserved name on original releases only. The Studio and the subsetter
// share this stem. The release font's family records include the Display suffix.
export const naming={family:'Steel Cut',file:'SteelCut',release:'Waltz Works'};
// What every font file made here carries, by name record: copyright, licence, licence URL.
// build.py writes the same three into the release. A font written from nothing
// (custom-export.js) takes them from here.
// scripts/check-fonts.mjs fails when these and the release differ.
export const notice={
 0:'Copyright (c) 2026 Wes Oudshoorn (https://github.com/wesoudshoorn), with Reserved Font Name "Waltz Works".',
 13:'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
 14:'https://openfontlicense.org'
};
// `scale` marks an axis that is not a percentage: its value reads "18 / 60", as in the Playground.
// `start` is the font's own default. The pages show slant the way the Playground does,
// leaning right for a positive value, which is the reverse of the axis.
export const axes=[
 {tag:'wght',name:'Weight',min:100,max:1000,start:400,step:10,unit:'',short:'Wght'},
 {tag:'wdth',name:'Width',min:80,max:125,start:100,step:1,unit:'%',short:'Wdth'},
 {tag:'RNDS',name:'Roundness',min:0,max:60,start:50,step:1,unit:'',short:'Rnds',scale:true},
 {tag:'HAND',name:'Hand setting',min:0,max:100,start:0,step:1,unit:'%',short:'Hand'},
 {tag:'XBAR',name:'Crossbar',min:-100,max:100,start:0,step:1,unit:'%',short:'Xbar'},
 {tag:'slnt',name:'Slant',min:-6,max:6,start:0,step:.1,unit:'°',short:'Slnt',reversed:true}
];
// SteelCut-Wght, SteelCut-750, SteelCut-WghtWdth-Western, SteelCut-4axes-Text.
// pick: {axes: {tag: value} for each fixed axis, scope: 'all'|'western'|'basic'|'typed'}.
export function title(pick){
 const fixed=pick.axes||{},left=axes.filter(a=>!(a.tag in fixed));
 const style=left.length===axes.length?'':!left.length?String(fixed.wght):left.length<4?left.map(a=>a.short).join(''):left.length+'axes';
 const scope={basic:'Latin',western:'Western',typed:'Text'}[pick.scope]||'';
 return naming.file+'-'+([style,scope].filter(Boolean).join('-')||'Display');
}
