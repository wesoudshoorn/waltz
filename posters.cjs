// Rebuild from the current variable TTF, including the full shaping pass.
const {execFileSync}=require('child_process');
execFileSync(process.env.PYTHON||'python',['-B',__dirname+'/development-display/poster_press.py',...process.argv.slice(2)],{stdio:'inherit'});
