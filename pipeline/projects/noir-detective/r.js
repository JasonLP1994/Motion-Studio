const { chromium } = require('playwright'); const path=require('path'),fs=require('fs');
const [mode,out,...rest]=process.argv.slice(2);for(const d of ['ov','at'])fs.mkdirSync(path.join(out,d),{recursive:true});
async function worker(b,fr){const p=await b.newPage({viewport:{width:1920,height:1800},deviceScaleFactor:2});p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+path.join(__dirname,'noir.html'));await p.evaluate(()=>window.ready);
 for(const [n,t,ht] of fr){if(fs.existsSync(path.join(out,'ov',n+'.png')))continue;
  if(ht!=null)await p.evaluate(([T,h])=>window.renderHold(T,h),[t,ht]);else await p.evaluate(t=>window.renderAt(t),t);
  await p.screenshot({path:path.join(out,'at',n+'.png'),clip:{x:0,y:1080,width:1900,height:700},omitBackground:true});
  await p.screenshot({path:path.join(out,'ov',n+'.png'),clip:{x:0,y:0,width:1920,height:1080},omitBackground:true});}}
(async()=>{const b=await chromium.launch();
 if(mode==='test') await worker(b,rest.map(t=>[String(Math.round(+t*30)).padStart(5,'0'),Math.round(+t*30)/30,null]));
 else if(mode==='hold'){const T=+rest[0],N=+rest[1];await worker(b,Array.from({length:N},(_,i)=>['h'+String(i).padStart(4,'0'),T,i/30]))}
 else{const A=+rest[0],B=+rest[1],W=+(rest[2]||3),J=Array.from({length:W},()=>[]);for(let i=A;i<B;i++)J[i%W].push([String(i).padStart(5,'0'),i/30,null]);await Promise.all(J.map(j=>worker(b,j)))}
 await b.close();console.log('done')})();
