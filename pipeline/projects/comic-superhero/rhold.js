const { chromium } = require('playwright'); const path=require('path'),fs=require('fs');
const [out,...Ts]=process.argv.slice(2);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1840},deviceScaleFactor:2});p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+path.join(__dirname,'hero.html'));await p.evaluate(()=>window.ready);
 for(let q=0;q<Ts.length;q++){const d=path.join(out,'h'+(q+1));fs.mkdirSync(d+'/ov',{recursive:true});fs.mkdirSync(d+'/card',{recursive:true});
  for(let i=0;i<90;i++){await p.evaluate(([T,ht])=>window.renderHold(T,ht),[+Ts[q],i/30]);const n=String(i).padStart(5,'0');
   await p.screenshot({path:path.join(d,'ov',n+'.png'),clip:{x:0,y:0,width:1920,height:1080},omitBackground:true});
   await p.screenshot({path:path.join(d,'card',n+'.png'),clip:{x:0,y:1080,width:1100,height:760},omitBackground:true,scale:'css'});}}
 await b.close();console.log('done')})();
