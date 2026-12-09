const parser=require('scratch-parser');const fs=require('fs');const path=require('path');
const dir=process.argv[2];
for(const f of fs.readdirSync(dir)){ const buf=fs.readFileSync(path.join(dir,f));
 parser(buf,false,(err,res)=>{ if(err){console.log('NG',f,JSON.stringify(err).slice(0,400));} else {const p=res[0]; console.log('OK',f,p.targets.map(t=>t.name+':'+Object.keys(t.blocks).length).join(' '));}});}
