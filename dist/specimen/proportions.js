// Proportion studies for the browser proof. The downloadable fonts are independent.
(() => {
  const G = WaltzGeometry;
  const nominal = {A:105,H:64,K:64.9,L:55,M:86,N:67,O:65,T:74,U:65,W:90};
  // Design widths in units per 100 cap height. Use one drawing on every photo.
  const width = {
    earlier:{},
    beam:{H:75,U:73,T:81,A:88,K:59,R:62,O:55,L:71,N:76,P:57,'2':56,'8':56},
    poster:{H:69,U:67,T:74,A:81,K:65,R:63,O:66,L:57,M:89,N:71,W:93}
  };
  const names = {earlier:'Earlier',beam:'Beam',poster:'Poster'};
  const root = c => ({'Ł':'L','Ø':'O','Đ':'D','Ħ':'H'})[c] || c.normalize('NFD')[0];
  const options = (w,wd) => ({...G.base,studyK:true,drift:0,displayWeight:w,weight:G.settings(w).weight,width:wd,space:11});
  function letter(c,cut,o,extended=false){
    const k=root(c), b=nominal[k]||61;
    let original=width[cut][k]??b, target=original;
    let s={...o};
    if(c===' ')return {g:{w:29*o.width/100,path:'',profile:[]},s};
    if(extended){
      // Wider alternate drawings use a greater distance between strokes. No scaling of contours.
      target=Math.min(b*1.80,Math.max(original*1.30,({M:124,N:108,H:105,W:130,A:110})[k]||0));
    }
    if (extended && 'MNHAW'.includes(k)){
      const floor = o.weight * ({M:4.9,W:4.9,N:3.05,H:1.15,A:3.3}[k]) + (k==='N'?8:0);
      target = Math.max(target, floor*1.14*100/o.width);
    }
    // The open bowl starts near the H width. Let its stems move apart
    // above Regular. Keep the beam's measured width until the two stems
    // would leave too little counter in compressed Black settings.
    if(k==='U' && cut!=='earlier'){
      const pressure=Math.max(0,Math.min(1,(o.weight-10)/13));
      target=Math.max(target+(cut==='poster'?4:0)*pressure,(2.5*o.weight+6.5)*100/o.width);
    }
    if(target!==b)s.glyphWidth=target/b*100;
    if(cut==='beam'){
      if(c==='L')s.beamReturns=true;
      if(k==='K')s.node=49;
      if(k==='O')s.bowl=31;
      if(k==='U')s.bowl=39;
      if(k==='A'){s.flat=49;s.bar=49}
    }
    if(cut==='poster'&&k==='A'){s.flat=30;s.bar=42}
    if(k==='A' && cut!=='earlier'){
      // Keep space between the inside slopes above the bar in compressed black weights.
      const black=Math.max(0,Math.min(1,(o.weight-15)/8));
      s.flat+=black*(cut==='beam'?2:12);
      s.bar-=black*(cut==='beam'?4:2);
      if(extended)s.flat+=12;
    }
    const g=G.get(c,s);
    return {g,s};
  }
  function line(text,cut,o,ext=new Set()){
    let x=0,prev=null,last='',marks=[],missing=new Set();
    const tokens=text.normalize('NFC').toUpperCase().match(/\[\d+(?:-\d*)?\]|O\/S|./gu)||[];
    for(let c of tokens){
      if(!(G.chars.includes(c)||accentChars.includes(c)||punctuationInventory.includes(c)||c==='O/S'||c===' '||c.startsWith('[')&&c.length>1)){
        missing.add(c); c=' ';
      }
      const k=root(c), wide=ext.has(k);
      const variant=wide && 'AEHIMNTVWY'.includes(k) && window.WWDisplay?.forms[k];
      const g=variant ? window.WWDisplay.glyph(c,o.displayWeight,o.width,cut,variant) : letter(c,cut,o,wide).g;
      x-=G.pair(prev,g,o)*(/[AVY]/.test(last+k)?.94:.60);
      if(prev?.bounds && g.bounds && (last==='Q'||/[ĘŁ]/.test(marks.at(-1)?.c)||c==='Ł'||g.bounds.xMin < -3))
        x=Math.max(x,marks.at(-1).x+prev.bounds.xMax-g.bounds.xMin+3);
      marks.push({g,c,x,wide});
      x+=g.w+o.space; prev=g; last=k;
    }
    return {marks,w:Math.max(1,x-o.space),missing};
  }
  window.WWProportions={names,letter,line,root,options};
})();
