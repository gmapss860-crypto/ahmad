// node shoot.mjs SCALE FPS PART PARTS SCENE [every]  -> work/v7/fx/<scene>_<height>/NNNNN.jpg|png (numbers = 10000 + scene frame)
import {createRequire} from 'module';const {chromium}=createRequire(import.meta.url)('playwright');import fs from 'fs';
const[,,sc,fps,part,parts,scene,every=1]=process.argv,S=+sc,R={orbit:[-1.4,3.2],glass:[0,2],ui:[0,1.2],dgoal:[0,1.2],dduel:[0,1.6]}[scene],ov=!['orbit','glass'].includes(scene),dir=`work/v7/fx/${scene}_${Math.round(1920*S)}`;fs.mkdirSync(dir,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:S});
p.on('console',m=>m.type()=='error'&&console.log(m.text().slice(0,400)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8123/index7.html');await p.waitForFunction('window.ready',null,{timeout:60000});if(ov)await p.addStyleTag({content:'html,body{background:transparent!important}'});
const J=[];for(let i=Math.round(R[0]*fps);i<Math.round(R[1]*fps);i+=+every)J.push(i);const L=Math.ceil(J.length/parts),t0=Date.now();let n=0;
for(const i of J.slice(part*L,(+part+1)*L)){const f=`${dir}/${10000+i}.${ov?'png':'jpg'}`;if(fs.existsSync(f))continue;await p.evaluate(([s,t])=>window.go(s,t),[scene,i/fps]);await p.screenshot(ov?{path:f,omitBackground:true}:{path:f,type:'jpeg',quality:97});n++}
console.log(scene,part,n,((Date.now()-t0)/Math.max(1,n)).toFixed(0),'ms/frame');await b.close();
