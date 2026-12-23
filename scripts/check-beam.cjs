// Sample all transitions without requiring a headless browser.
const assert = require('node:assert/strict');
for (const name of ['profile','headline','sequence']) require('../dist/beam/'+name+'.js');
const spelling = beamHeadline.map(row => row.glyphs.map(g=>g[0]).join(''));
assert.deepEqual(spelling, ['BUILT','TOLAST']);
for (const [w,h] of [[320,391],[390,671],[812,262],[1024,622],[1440,696],[2520,900]]) {
  for (let n=0;n<=200;n++) {
    const t=n/200, s=beamSequence.frame(t,w,h);
    assert(!/NaN|undefined|Infinity/.test(s),[w,h,t].join(','));
    if(t>=.68)assert.equal(s.split(beamProfile.letterPath).length,2);
    if(t===0)assert(s.includes('rgb(255,91,33)'));
    if(t===.46)for (const key of ['119','280','NP 28','np28-hatch'])assert(s.includes(key));
    if(t===1)for (const row of beamHeadline)for(const [ch,,,path] of row.glyphs)
      if(ch!=='I')assert(s.includes(path));
  }
}
console.log('Beam checked at 201 scroll positions across six viewport shapes.');
