// node shoot.mjs OUTDIR FPS PART PARTS [mode]  | mode "sheet" = 6 stills per scene
import {createRequire} from 'module';const {chromium}=createRequire(import.meta.url)('playwright');import fs from 'fs';
const[,,out,fps,part,parts,mode,only]=process.argv,B=60/99.756,order=['orbit','ui','frame','glass','doodle'];
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>['error','warning'].includes(m.type())&&!/GPU stall|swiftshader/i.test(m.text())&&console.log(m.text().slice(0,400)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8123/index.html');await p.waitForFunction('window.ready',null,{timeout:30000});
const job=[];if(mode=='sheet'){for(const s of(only?only.split(','):order))for(const q of[.35,1.25,2.2,3.3,4.4,5.6])job.push([s,q*B,`${s}_${q}.jpg`])}
else{const N=Math.round(30*B*fps);for(let i=0;i<N;i++){const t=i/fps,k=Math.min(4,Math.floor(t/(6*B)+1e-6));job.push([order[k],t-k*6*B,`f${String(i).padStart(5,'0')}.jpg`])}}
const L=Math.ceil(job.length/parts),mine=job.slice(part*L,(+part+1)*L),t0=Date.now();
for(const[s,t,f]of mine){if(fs.existsSync(out+'/'+f)&&mode!='sheet')continue;await p.evaluate(([s,t])=>window.go(s,t),[s,t]);await p.screenshot({path:out+'/'+f,type:'jpeg',quality:mode=='sheet'?80:96})}
console.log('part',part,mine.length,'frames',((Date.now()-t0)/mine.length).toFixed(0),'ms/frame');await b.close();
