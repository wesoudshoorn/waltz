// Every font file the site ships, and every font the site makes in a browser, must carry
// its copyright, licence, licence URL and the permission to embed (fsType 0). A file
// without them still loads and looks right, so this is the only place it shows.
// A new way of making a font belongs here.
import {readFileSync,readdirSync} from 'node:fs';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {tables,names,licensed} from './font-records.mjs';
import * as fontName from '../dist/font-name.js';
const dist=new URL('../dist/',import.meta.url),{naming,notice}=fontName;
// The earlier family under its earlier name: it has all three notices, and its copyright
// rightly leaves out the reserved name "Waltz Works".
const OTHER=/^specimen\/assets\/HutaKrolewska-/;
// Until 0.90 the typeface was Waltz Work. Those files stay as they were published,
// reserved name included; they keep the old file stem, which is how they are told apart.
const EARLIER=/^(?:WaltzWork-|release\/0\.(?:88|89|90)\/)/,earlier={...notice,0:notice[0].replace('"Waltz Works"','"Waltz Work"')};
// 1. The files, whichever script wrote them.
let shipped=0;
for(const entry of readdirSync(dist,{recursive:true})){
 const path=String(entry).replaceAll('\\','/');
 if(path.startsWith('vendor/')||!/\.(ttf|otf|woff2?)$/.test(path))continue;
 licensed(path,tables(new Uint8Array(readFileSync(new URL(path,dist)))),OTHER.test(path)?null:EARLIER.test(path)?earlier:notice);
 shipped++;
}
assert(shipped>4,'the font files were not found');
// 2. The Studio's "Export static TTF" (dist/custom-export.js), which writes a new font.
// Built the way the page builds it, with the engine's own scripts.
const at=name=>fileURLToPath(new URL(name,dist)),studio={ClipperLib:createRequire(import.meta.url)(at('clipper.js'))};studio.window=studio;
for(const script of ['geometry.js','accents.js','punctuation.js','custom-export.js'])vm.runInNewContext(readFileSync(at(script),'utf8'),studio);
const state={weight:620,width:90,features:{kerning:false}};
assert.throws(()=>studio.WaltzCustomExport.build(state),'the Studio export made a font without its name and licence');
const made=studio.WaltzCustomExport.build(state,undefined,fontName),found=tables(made.bytes);
assert(licensed('Studio export',found,notice).get(1).startsWith(naming.family+' Custom '),'Studio export: the family name does not come from font-name.js');
// The same notices again in the Mac record, as build.py writes them.
assert.deepEqual([...names(found,1)],[0,13,14].map(id=>[id,notice[id]]),'Studio export: Mac records');
assert(made.glyphCount>200,'Studio export: glyphs');
// 3. Download page cuts, including the worker's WOFF2 encoding.
await import('./check-cut.mjs');
console.log(shipped,'shipped font files and the Studio export carry their copyright, licence and embedding records.');
