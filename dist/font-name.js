// What a font cut from the release is called, and the axes it can be cut along.
//
// `naming` is the one place that names a cut. A cut is a changed version of the font, and
// the licence reserves the name "Waltz Work" for the original. Whether a cut may keep that
// name is the author's decision. Until it is made, cuts keep the release's name.
// To change it, give another `family` and `file` here: the file name, the name inside
// the font (font-cut.js rewrites it) and the CSS the pages hand out all read these two.
export const naming={family:'Waltz Work',file:'WaltzWork',release:'Waltz Work'};
// What every font file made here carries, by name record: copyright, licence, licence URL.
// build.py writes the same three into the release. A cut keeps the release's own records.
// A font written from nothing (custom-export.js) takes them from here.
// scripts/check-fonts.mjs fails when these and the release differ.
export const notice={
 0:'Copyright (c) 2026 Wes Oudshoorn (https://github.com/wesoudshoorn), with Reserved Font Name "Waltz Work".',
 13:'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
 14:'https://openfontlicense.org'
};
// `start` is the font's own default. The pages show slant the way the Playground does,
// leaning right for a positive value, which is the reverse of the axis.
export const axes=[
 {tag:'wght',name:'Weight',min:100,max:1000,start:400,step:10,unit:'',short:'Wght'},
 {tag:'wdth',name:'Width',min:80,max:125,start:100,step:1,unit:'%',short:'Wdth'},
 {tag:'RNDS',name:'Roundness',min:0,max:60,start:50,step:1,unit:'%',short:'Rnds'},
 {tag:'HAND',name:'Hand setting',min:0,max:100,start:0,step:1,unit:'%',short:'Hand'},
 {tag:'XBAR',name:'Crossbar',min:-100,max:100,start:0,step:1,unit:'%',short:'Xbar'},
 {tag:'slnt',name:'Slant',min:-6,max:6,start:0,step:.1,unit:'°',short:'Slnt',reversed:true}
];
// WaltzWork-Wght, WaltzWork-750, WaltzWork-WghtWdth-Western, WaltzWork-4axes-Text.
// pick: {axes: {tag: value} for each fixed axis, scope: 'all'|'western'|'basic'|'typed'}.
export function title(pick){
 const fixed=pick.axes||{},left=axes.filter(a=>!(a.tag in fixed));
 const style=left.length===axes.length?'':!left.length?String(fixed.wght):left.length<4?left.map(a=>a.short).join(''):left.length+'axes';
 const scope={basic:'Latin',western:'Western',typed:'Text'}[pick.scope]||'';
 return naming.file+'-'+([style,scope].filter(Boolean).join('-')||'Display');
}
