// v7 effect inserts on the 0.2 s music grid: orbit (opening and loop), glass, ui and doodle overlays (transparent).
import * as T from 'three';
import {TTFLoader} from 'three/examples/jsm/loaders/TTFLoader.js';
import {Font} from 'three/examples/jsm/loaders/FontLoader.js';
import {TextGeometry} from 'three/examples/jsm/geometries/TextGeometry.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const W=1080,H=1920,S=window.devicePixelRatio;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t;
const out=(x,p=4)=>1-Math.pow(1-cl(x),p),io=x=>{x=cl(x);return x*x*x*(x*(6*x-15)+10)};
const back=(x,s=1.5)=>{x=cl(x);return 1+(s+1)*Math.pow(x-1,3)+s*Math.pow(x-1,2)};
const hit=(t,b,d=.16)=>t<b?0:Math.exp(-(t-b)/d);
const r=new T.WebGLRenderer({canvas:document.getElementById('g'),antialias:true,alpha:true,preserveDrawingBuffer:true});
r.setPixelRatio(S);r.setSize(W,H,false);r.toneMapping=T.NoToneMapping;
const oc=document.getElementById('o');oc.width=W*S;oc.height=H*S;const c=oc.getContext('2d');
const tl=new T.TextureLoader(),tex={};
const load=async n=>{if(tex[n])return tex[n];const x=await tl.loadAsync('a/'+n);x.colorSpace=T.SRGBColorSpace;x.anisotropy=8;x.generateMipmaps=true;return tex[n]=x};
const J=async n=>(await fetch('a/'+n)).json();
// plane with a crop of the texture (fx,fy = centre, z = part of the height used)
function crop(g,tx,asp,fx=.5,fy=.5,z=1){const a=tx.image.width/tx.image.height;let h=z,w=h*asp/a;if(w>1){h/=w;w=1}
 const x=cl(fx-w/2,0,1-w),y=cl(1-fy-h/2,0,1-h),u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,x+u.getX(i)*w,y+u.getY(i)*h);return g}
const soft=(()=>{const k=document.createElement('canvas');k.width=k.height=256;const q=k.getContext('2d');q.filter='blur(18px)';q.fillStyle='#000';q.fillRect(44,44,168,168);return new T.CanvasTexture(k)})();
const shadow=(w,h,o=.5)=>new T.Mesh(new T.PlaneGeometry(w*1.52,h*1.52),new T.MeshBasicMaterial({map:soft,transparent:true,opacity:o,depthWrite:false}));
function photo(tx,w,h,o={}){const g=new T.Group(),b=o.border??.045;
 const s=shadow(w+b*2,h+b*2,o.sh??.5);s.position.set(.07,-.11,-.05);g.add(s);
 const f=new T.Mesh(new T.PlaneGeometry(w+b*2,h+b*2),new T.MeshBasicMaterial({color:o.col??0xfaf7f0,side:T.DoubleSide}));f.position.z=-.004;
 const p=new T.Mesh(crop(new T.PlaneGeometry(w,h),tx,w/h,o.fx,o.fy,o.z),new T.MeshBasicMaterial({map:tx}));g.add(f,p);return g}
const cam=(f=30)=>{const k=new T.PerspectiveCamera(f,W/H,.1,100);return k};
const viewH=(f,d)=>2*d*Math.tan(f*Math.PI/360);
const SC={};
SC.orbit=async()=>{const s=new T.Scene(),k=cam(30);const bg=await load('paint.jpg');
 const back_=new T.Mesh(crop(new T.PlaneGeometry(13,19),bg,13/19),new T.MeshBasicMaterial({map:bg}));back_.position.z=-6;s.add(back_);
 const walk=[];for(let i=0;i<49;i++)walk.push(await load('k/walk_'+String(i).padStart(2,'0')+'.jpg'));
 const N=[['france.jpg',1.25,1.55,.36,.42,.95],['k/wave.jpg',1.1,1.9556,.5,.5,1],['street2.jpg',1.2,1.45,.5,.45,.95],['look.jpg',1.7,1.15,.62,.45,.9],['k/walk_00.jpg',1.1,1.9556,.5,.5,1],['side.jpg',1.6,1.25,.5,.5,1],['palace.jpg',1.15,1.45,.5,.42,.95],['cream.jpg',1.5,1.35,.47,.45,1]];
 const ring=new T.Group();s.add(ring);const cs=[];for(const q of N){const g=photo(await load(q[0]),q[1]*.92,q[2]*.92,{fx:q[3],fy:q[4],z:q[5]});ring.add(g);cs.push(g)}
 const wm=cs[4].children[2].material;
 const ht=await load('trophy_cut.png'),hh=3.55,geo=new T.PlaneGeometry(hh*1170/1451,hh),hero=new T.Mesh(geo,new T.MeshBasicMaterial({map:ht,transparent:true,alphaTest:.02}));
 const hs=new T.Mesh(geo,new T.MeshBasicMaterial({map:ht,color:0,transparent:true,opacity:.34,depthWrite:false}));hs.position.set(.16,-.42,-.35);hero.position.y=-.35;s.add(hs,hero);
 // time runs from -1.4 (video 37.0) through 0 (loop point) to 3.2: one continuous move, so the loop has no seam
 const H=[-.6,0,.6,1.6,2,2.6],st=t=>H.reduce((a,h)=>a+.17*out((t-h)/.35,3),0);
 return t=>{const th=u=>u*.85+st(u),base=-Math.PI-.42-th(-.6),spin=th(t)+base;
  const pu=H.reduce((a,h)=>a+hit(t,h,.13),0),kz=9-.09*t-.16*pu,az=mix(-.2,.2,io((t+1.4)/4.6));
  const f1=io((t-2.5)/.7),f4=1-io((t+1.4)/.8),f=Math.max(f1,f4);
  k.position.set(Math.sin(az)*kz*(1-f),.25*(1-f),kz*mix(Math.cos(az),1,f));k.lookAt(0,0,0);k.updateMatrixWorld();
  wm.map=walk[Math.min(48,Math.max(0,Math.round((t+1.4)*60)))];
  cs.forEach((g,i)=>{const a=i/N.length*6.2832+spin,R=2.05;g.position.set(Math.sin(a)*R,-Math.cos(a)*R*.62+Math.sin(i*2.4)*.32-.1,Math.cos(a)*R*.95);g.rotation.set(-.10*Math.cos(a),Math.sin(a)*.62,Math.sin(i*1.9)*.10);g.scale.setScalar(1+.05*pu);
   const f=i==1?f1:i==4?f4:0;if(f>0){const d=5.2,h=viewH(30,d);g.position.lerp(new T.Vector3(0,0,kz-d),f);g.rotation.set(g.rotation.x*(1-f),g.rotation.y*(1-f),g.rotation.z*(1-f));g.scale.setScalar(mix(g.scale.x,h/(1.9556*.92)*1.004,f))}});
  hero.scale.setScalar(1+.03*pu);r.render(s,k)}};
SC.glass=async()=>{const s=new T.Scene(),k=cam(26),D=8;const pm=new T.PMREMGenerator(r);s.environment=pm.fromScene(new RoomEnvironment,.02).texture;
 const vh=viewH(26,D),vw=vh*W/H,font=new Font(await new TTFLoader().loadAsync('a/Anton-Regular.ttf'));
 const mat=new T.MeshPhysicalMaterial({color:0xffffff,transmission:1,roughness:.015,ior:1.5,thickness:1.5,dispersion:6,clearcoat:1,clearcoatRoughness:.02,envMapIntensity:1.5,specularIntensity:1,emissive:0xffffff,emissiveIntensity:.20});
 const mk=(str,size,depth,gap,fit)=>{const g=new T.Group();let x=0;const L=[];for(const ch of str){const q=new TextGeometry(ch,{font,size,depth,curveSegments:18,bevelEnabled:true,bevelThickness:size*.07,bevelSize:size*.035,bevelSegments:8});q.computeBoundingBox();const b=q.boundingBox,ww=b.max.x-b.min.x;q.translate(-b.min.x-ww/2,-(b.max.y+b.min.y)/2,-depth/2);const h=new T.Group();h.add(new T.Mesh(q,mat));h.position.x=x+ww/2;x+=ww+gap;g.add(h);L.push(h)}for(const m of L)m.position.x-=(x-gap)/2;g.scale.set(vw*fit/(x-gap),vw*fit/(x-gap),vw*fit/(x-gap));
  const cv=document.createElement('canvas');cv.width=1080;cv.height=900;const q=cv.getContext('2d');q.filter='blur(16px)';q.font=(str.length>2?430:760)+'px Anton';q.textAlign='center';q.textBaseline='middle';q.fillText(str,540,450);const sh=new T.Mesh(new T.PlaneGeometry(vw*1.12,vw*1.12*900/1080),new T.MeshBasicMaterial({map:new T.CanvasTexture(cv),transparent:true,opacity:.0}));s.add(g);return[g,L,sh]};
 const l=new T.DirectionalLight(0xffffff,3);s.add(l);
 const set=async(bg,fx,fy,z,cutn,ch,cx,cy,cxo)=>{const b=await load(bg),ct=await load(cutn),a=ct.image.width/ct.image.height,g=new T.Group();
  const pl=new T.Mesh(crop(new T.PlaneGeometry(vw*1.55,vh*1.55),b,W/H,fx,fy,z),new T.MeshBasicMaterial({map:b}));pl.position.z=-2.2;
  const cu=new T.Mesh(new T.PlaneGeometry(ch*a,ch),new T.MeshBasicMaterial({map:ct,transparent:true})),sh=new T.Mesh(cu.geometry,new T.MeshBasicMaterial({map:ct,color:0,transparent:true,opacity:.3,depthWrite:false}));
  cu.position.set(cxo,-vh/2+ch/2+cy,.75);sh.position.set(cxo+.12,-vh/2+ch/2+cy-.1,.55);sh.renderOrder=1;cu.renderOrder=2;g.add(pl,sh,cu);s.add(g);return[g,cu,sh,pl]};
 const A1=await set('wave_art.jpg',.5,.5,1,'cream_cut.png',2.62,0,-.06,.14);
 const[g1,L1]=mk('OLISE',1,.24,.07,.80);
 return t=>{const zz=1+.05*out(t/2,2)+.035*hit(t,.8)+.10*io((t-1.7)/.3)*io((t-1.7)/.3);k.position.set(mix(-.42,.42,io(t/2)),.05,D/zz);k.lookAt(0,0,-.2);
  const e=back((t+.05)/.42,1.1);for(const m of[A1[1],A1[2]]){m.position.y=(m.userData.y??=m.position.y)-(1-e)*1.2}
  l.position.set(Math.sin(t*2-1)*6,3,5);g1.position.set(0,.92,0);
  // letters land on 0.0 .. 0.4 (29.4 / 29.6 / 29.8), settle, one turn of light on 30.2
  L1.forEach((m,i)=>{const e=back((t+.12-.1*i)/.34,1.4);m.position.y=mix(2.6,0,e)+.09*hit(t-.04*i,.8,.14);m.rotation.set(mix(-1.1,0,e)+.06,mix(-1,0,e)+.32*Math.sin(t*2.1-1.6+i*.18),0)});
  r.render(s,k)}};
const OV=await J('../ov.json');
const line=(()=>{const rnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};return(P,e,seed,w=9,col='#fff',j=4)=>{if(e<=0)return;const n=Math.max(2,Math.ceil(P.length*cl(e)));c.strokeStyle=col;c.lineCap=c.lineJoin='round';const Q=P.slice(0,n).map((q,i)=>[q[0]+(rnd(seed*97+i*3.1)-.5)*2*j,q[1]+(rnd(seed*53+i*7.7)-.5)*2*j]);
 c.shadowColor='rgba(0,0,0,.35)';c.shadowBlur=6*S;for(let i=1;i<Q.length;i++){c.lineWidth=w*(.7+.6*rnd(seed+i*1.7));c.beginPath();const a=Q[i-1],b=Q[i],z=Q[i-2]||a;c.moveTo((z[0]+a[0])/2,(z[1]+a[1])/2);c.quadraticCurveTo(a[0],a[1],i==Q.length-1?b[0]:(a[0]+b[0])/2,i==Q.length-1?b[1]:(a[1]+b[1])/2);c.stroke()}c.shadowBlur=0}})();
const el=(x,y,a,b,turn=2.15,n=40)=>Array.from({length:n},(_,i)=>{const u=i/(n-1)*turn*Math.PI-2,s=1+.10*i/n;return[x+Math.cos(u)*a*s,y+Math.sin(u)*b*s]});
const seg=(x,y,X,Y,bend=0,n=12)=>Array.from({length:n},(_,i)=>{const u=i/(n-1);return[mix(x,X,u)-(Y-y)*bend*4*u*(1-u),mix(y,Y,u)+(X-x)*bend*4*u*(1-u)]});
const at=(P,t)=>{const x=cl(t*60,0,P.length-1),i=Math.floor(x),j=Math.min(P.length-1,i+1),u=x-i;return[mix(P[i][0],P[j][0],u),mix(P[i][1],P[j][1],u)]};
// ui: brackets close on 28.2-28.4, dial ticks, everything locks on 28.8, gone by 29.4
SC.ui=async()=>{const P=OV.ui;return t=>{r.setClearColor(0,0);r.clear();const[X,Y]=at(P,t),a=out(t/.3),q=1-io((t-1.02)/.16),h=hit(t,.6,.13),bw=800+34*h,bh=930+34*h,g=mix(110,0,a);if(q<=0)return;
 c.shadowColor='rgba(0,0,0,.35)';c.shadowBlur=10*S;c.globalAlpha=a*q;c.strokeStyle='#fff';c.lineWidth=5;c.beginPath();for(const[u,v]of[[0,0],[1,0],[0,1],[1,1]]){const x=X-bw/2-g+u*(bw+2*g),y=Y-bh/2-g+v*(bh+2*g),L=54;c.moveTo(x+(u?-L:L),y);c.lineTo(x,y);c.lineTo(x,y+(v?-L:L))}c.stroke();
 c.save();c.translate(X,Y);const R=640;for(let j=0;j<90;j++){const on=j%15==0,e=cl(t/.4*100-j);c.globalAlpha=e*q*(on?.95:.45);c.save();c.rotate(j/90*6.2832+t*.35);c.lineWidth=on?4:2.5;c.beginPath();c.moveTo(0,-R);c.lineTo(0,-R-(on?30:13)-(on?22*h:0));c.stroke();c.restore()}
 c.globalAlpha=q;c.strokeStyle='#ffd21f';c.lineWidth=7;c.beginPath();c.arc(0,0,R-20,-.9+t*.8,-.9+t*.8+1.5*a);c.stroke();c.restore();
 const e3=out((t-.18)/.26);c.save();c.globalAlpha=q;c.beginPath();c.rect(600,1270,480,170);c.clip();c.textAlign='right';c.textBaseline='top';c.font='138px Anton';c.fillStyle='#fff';c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=18*S;c.fillText('OLISE',1080-64,1280+mix(170,0,e3));c.restore()}};
// doodle on the goal: ring snaps round the ball just before the strike, burst on the strike (19.2), chalk trail follows the real ball
SC.dgoal=async()=>{const P=OV.dgoal;return t=>{r.setClearColor(0,0);r.clear();const sd=1+Math.floor(t*10+.01)%3,b=at(P,t),f=1-io((t-1.08)/.12);if(f<=0)return;c.globalAlpha=f;
 const r0=mix(124,112,cl((t-.6)/.2));line(el(b[0],b[1],r0,r0*.94),(t-.22)/.24,sd,10,'#ffd21f',3);
 const h=at(P,.6);if(t>.58)for(let i=0;i<6;i++){const a=-2.9+i*.52,u=(t-.58)/.10,o=cl(1-(t-.9)/.15);c.globalAlpha=f*o;line(seg(h[0]+Math.cos(a)*142,h[1]+Math.sin(a)*138,h[0]+Math.cos(a)*(214+(i%2)*34),h[1]+Math.sin(a)*(206+(i%2)*34),0,5),u,sd+20+i,11,'#fff',3)}
 c.globalAlpha=f;if(t>.72){const Q=[];for(let i=0;i<14;i++){const u=mix(.6,t,i/13),p=at(P,u);Q.push([p[0]-(i==13?96:0),p[1]])}for(const o of[-34,34])line(Q.map(q=>[q[0],q[1]+o]).filter(q=>q[0]<b[0]-104),1,sd+40+o,7,'#fff',3)}}};
// doodle on the duel: ring on the ball and three run marks behind the player on 32.6
SC.dduel=async()=>{const P=OV.dduel,Q=OV.dduelp;return t=>{r.setClearColor(0,0);r.clear();const sd=1+Math.floor(t*10+.01)%3,b=at(P,t),p=at(Q,t),f=1-io((t-1.3)/.15);if(f<=0)return;c.globalAlpha=f;
 line(el(b[0],b[1],130,122),(t-.4)/.2,sd,10,'#ffd21f',3);for(let i=0;i<3;i++)line(seg(p[0]+150+i*16,p[1]-120+i*120,p[0]+300-i*18,p[1]-150+i*120,.05),(t-.56-i*.04)/.14,sd+7+i,10,'#fff',4)}};

let cur,name;await document.fonts.load('40px Anton');
window.go=async(n,t)=>{if(n!==name){cur=await SC[n]();name=n}c.setTransform(S,0,0,S,0,0);c.globalAlpha=1;c.shadowBlur=0;c.clearRect(0,0,W,H);cur(t);return 1};window.ready=1;
