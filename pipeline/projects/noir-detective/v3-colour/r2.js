// render overlays for [A,B), reusing the last picture when nothing on the page changed
const { chromium } = require('playwright'); const path=require('path'),fs=require('fs');
const out=process.argv[2],A=+process.argv[3],B=+process.argv[4];for(const d of ['ov','at'])fs.mkdirSync(path.join(out,d),{recursive:true});
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1800},deviceScaleFactor:2});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.join(__dirname,'noir.html'));await p.evaluate(()=>window.ready);const last={ov:null,at:null};let shots=0;
for(let i=A;i<B;i++){const n=String(i).padStart(5,'0');
 const k=await p.evaluate(t=>{window.renderAt(t);return [document.querySelector('#ov').outerHTML,document.querySelector('#panel').outerHTML+document.querySelector('#papers').outerHTML]},i/30);
 for(const [d,key,clip] of [['ov',k[0],{x:0,y:0,width:1920,height:1080}],['at',k[1],{x:0,y:1080,width:1900,height:700}]]){const f=path.join(out,d,n+'.png');
  if(last[d]&&last[d].key===key){fs.rmSync(f,{force:true});fs.symlinkSync(last[d].n+'.png',f)}else{fs.rmSync(f,{force:true});await p.screenshot({path:f,clip,omitBackground:true});last[d]={key,n};shots++}}}
await b.close();console.log('done',A,B,'shots',shots)})();
