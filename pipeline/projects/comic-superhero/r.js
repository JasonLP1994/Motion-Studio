const { chromium } = require('playwright'); const path=require('path'),fs=require('fs');
const [mode,out,...rest]=process.argv.slice(2);fs.mkdirSync(out+'/ov',{recursive:true});fs.mkdirSync(out+'/card',{recursive:true});
const url='file://'+path.join(__dirname,'hero.html');
async function worker(b,fr){const p=await b.newPage({viewport:{width:1920,height:1840},deviceScaleFactor:2});p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto(url);await p.evaluate(()=>window.ready);
 for(const [n,t] of fr){await p.evaluate(t=>window.renderAt(t),t);
  await p.screenshot({path:path.join(out,'ov',n+'.png'),clip:{x:0,y:0,width:1920,height:1080},omitBackground:true});
  await p.screenshot({path:path.join(out,'card',n+'.png'),clip:{x:0,y:1080,width:1100,height:760},omitBackground:true,scale:'css'});}}
(async()=>{const b=await chromium.launch();
 if(mode==='test') await worker(b,rest.map(t=>[String(Math.round(+t*30)).padStart(5,'0'),Math.round(+t*30)/30]));
 else{const A=+rest[0],B=+rest[1],W=+(rest[2]||4),J=Array.from({length:W},()=>[]);for(let i=A;i<B;i++)J[i%W].push([String(i).padStart(5,'0'),i/30]);await Promise.all(J.map(j=>worker(b,j)))}
 await b.close();console.log('done')})();
