const { chromium } = require('playwright'); const path=require('path'),fs=require('fs');
const T=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];
(async()=>{const b=await chromium.launch();const jobs=[];
 for(const c of T){const d=path.join(out,c.k);fs.mkdirSync(d,{recursive:true});for(let i=c.a;i<c.b;i++)jobs.push([d,String(i).padStart(5,'0'),i/30,null,0]);for(let j=0;j<45;j++)jobs.push([d,'cta'+String(j).padStart(2,'0'),(c.b-1)/30,c.cta,j/30])}
 const W=3,J=Array.from({length:W},()=>[]);jobs.forEach((j,i)=>J[i%W].push(j));
 await Promise.all(J.map(async L=>{const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.join(__dirname,'tt.html'));await p.evaluate(()=>window.ready);
  for(const [d,n,t,cta,ct] of L){if(fs.existsSync(path.join(d,n+'.png')))continue;await p.evaluate(([t,c,ct])=>window.renderAt(t,c,ct),[t,cta,ct]);await p.screenshot({path:path.join(d,n+'.png'),omitBackground:true})}}));
 await b.close();console.log('done')})();
