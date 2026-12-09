// usage: node run2.js file.sb3 '<actions json>'
const VM=require('scratch-vm');const fs=require('fs');
const [file, acts]=[process.argv[2], JSON.parse(process.argv[3]||'[["flag"],["wait",2000]]')];
(async()=>{
 const vm=new VM(); vm.attachStorage(new (require('scratch-storage').ScratchStorage||require('scratch-storage'))());
 await vm.loadProject(fs.readFileSync(file));
 const answers=[]; const says=[];
 vm.runtime.on('QUESTION',q=>{ if(q!==null){ says.push('ASK:'+q); const a=answers.shift(); setTimeout(()=>vm.runtime.emit('ANSWER', a===undefined?'0':a),50);} });
 vm.runtime.on('SAY',(t,type,text)=>{ if(text) says.push(t.getName()+(t.isOriginal?'':'(clone)')+':'+text); });
 for(const op of Object.keys(vm.runtime._primitives)) if(/^(motion|looks)_/.test(op)){const f=vm.runtime._primitives[op]; vm.runtime._primitives[op]=(a,u)=>{vm.runtime.redrawRequested=true; return f(a,u)};} vm.start();
 const W=ms=>new Promise(r=>setTimeout(r,ms));
 const tgt=n=>vm.runtime.targets.find(t=>t.isOriginal&&t.getName()===n);
 for(const a of acts){
  if(a[0]==='flag') vm.greenFlag();
  else if(a[0]==='wait') await W(a[1]);
  else if(a[0]==='answer') answers.push(...a.slice(1));
  else if(a[0]==='click') vm.runtime.startHats('event_whenthisspriteclicked',null,tgt(a[1]));
  else if(a[0]==='stageclick') vm.runtime.startHats('event_whenstageclicked',null,vm.runtime.getTargetForStage());
  else if(a[0]==='key') vm.postIOData('keyboard',{key:a[1],isDown:a[2]});
  else if(a[0]==='mouse') vm.postIOData('mouse',{x:a[1]+240,y:180-a[2],canvasWidth:480,canvasHeight:360,isDown:a[3]});
  else if(a[0]==='set') { const t=tgt(a[1]); t.setXY(a[2],a[3]); }
 }
 const st=vm.runtime.getTargetForStage();
 const vars={}; for(const v of Object.values(st.variables)) vars[v.name]=v.value;
 for(const t of vm.runtime.targets) if(!t.isStage&&t.isOriginal) for(const v of Object.values(t.variables)) vars[t.getName()+'.'+v.name]=v.value;
 const sp=vm.runtime.targets.filter(t=>!t.isStage).map(t=>(t.isOriginal?'':'c:')+t.getName()+'@'+(t.x|0)+','+(t.y|0)+(t.visible?'':'(hid)')+'#'+t.currentCostume);
 console.log(JSON.stringify({vars,says:says.slice(-12),sprites:sp.slice(0,14),clones:vm.runtime.executableTargets.filter(t=>!t.isOriginal).length},null,0));
 process.exit(0);
})();
