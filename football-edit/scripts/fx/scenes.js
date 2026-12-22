// Effect style test: Orbit, UI World, Frame Break, Glass Type, Doodle Boil. Everything is a function of time.
import * as T from 'three';
import {TTFLoader} from 'three/examples/jsm/loaders/TTFLoader.js';
import {Font} from 'three/examples/jsm/loaders/FontLoader.js';
import {TextGeometry} from 'three/examples/jsm/geometries/TextGeometry.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const B=60/99.756,W=1080,H=1920,S=window.devicePixelRatio;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t;
const out=(x,p=4)=>1-Math.pow(1-cl(x),p),io=x=>{x=cl(x);return x*x*x*(x*(6*x-15)+10)};
const back=(x,s=1.5)=>{x=cl(x);return 1+(s+1)*Math.pow(x-1,3)+s*Math.pow(x-1,2)};
const hit=(t,b,d=.16)=>t<b*B?0:Math.exp(-(t-b*B)/d);
const r=new T.WebGLRenderer({canvas:document.getElementById('g'),antialias:true,preserveDrawingBuffer:true});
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
const label=(n,s,t)=>{c.save();c.globalAlpha=.95*out(t/.3);c.font='34px Anton';c.textAlign='left';c.textBaseline='middle';const w=c.measureText(s).width+c.measureText(n).width+74;c.fillStyle='#111';c.fillRect(54,1800,w,64);c.fillStyle='#ffd21f';c.fillText(n,74,1834);c.fillStyle='#fff';c.fillText(s,74+c.measureText(n).width+18,1834);c.restore()};
const flash=a=>{if(a>.01){c.fillStyle=`rgba(255,255,255,${a})`;c.fillRect(0,0,W,H)}};
const SC={};

SC.orbit=async()=>{const s=new T.Scene(),k=cam(30),D=9;const bg=await load('paint.jpg');
 const back_=new T.Mesh(crop(new T.PlaneGeometry(13,19),bg,13/19),new T.MeshBasicMaterial({map:bg}));back_.position.z=-6;s.add(back_);
 const N=[['france.jpg',1.25,1.55,.36,.42,.95],['c1_000.jpg',1.1,1.9556,.55,.5,1],['street2.jpg',1.2,1.45,.5,.45,.95],['look.jpg',1.7,1.15,.62,.45,.9],['down.jpg',1.25,1.5,.5,.5,1],['side.jpg',1.6,1.25,.5,.5,1],['palace.jpg',1.15,1.45,.5,.42,.95],['cream.jpg',1.5,1.35,.47,.45,1]];
 const ring=new T.Group();s.add(ring);const cs=[];
 for(let i=0;i<N.length;i++){const q=N[i],g=photo(await load(q[0]),q[1]*.92,q[2]*.92,{fx:q[3],fy:q[4],z:q[5]});ring.add(g);cs.push(g)}
 const ht=await load('trophy_cut.png'),hh=3.55,hero=new T.Mesh(new T.PlaneGeometry(hh*1170/1451,hh),new T.MeshBasicMaterial({map:ht,transparent:true,alphaTest:.02}));
 const hs=new T.Mesh(new T.PlaneGeometry(hh*1170/1451*1.02,hh*1.02),new T.MeshBasicMaterial({map:ht,color:0,transparent:true,opacity:.34,depthWrite:false}));hs.position.set(.16,-.42,-.35);
 hero.position.y=-.35;s.add(hs,hero);
 return t=>{const p=t/B,spin=.55*p+.5*io((p-1.6)/1.2)+.35*io((p-3.6)/1);
  cs.forEach((g,i)=>{const a=i/N.length*6.2832+spin*1.05,R=2.05,e=back((t-.05*i)/.5,1.1),x=Math.sin(a)*R,z=Math.cos(a)*R;
   g.position.set(x*e,(-z*.62+Math.sin(i*2.4)*.32-.1)*e-(1-e)*1.5,z*.95);g.rotation.set(-.10*Math.cos(a),Math.sin(a)*.62,Math.sin(i*1.9)*.10);g.scale.setScalar((.5+.5*e)*(1+.05*hit(t,2)))});
  // last beat: the wave photo flies to the lens and becomes the next shot
  const f=io((p-4.7)/1.28),g=cs[1],kz=mix(9.6,8.5,out(t/3.4,2))-.25*hit(t,2)-.12*hit(t,4);const az=mix(-.22,.2,io(p/6));
  k.position.set(Math.sin(az)*kz*(1-f),.25*(1-f),kz*mix(Math.cos(az),1,f));k.lookAt(0,0,0);k.updateMatrixWorld();
  if(f>0){const d=5.2,h=viewH(30,d);const to=new T.Vector3(0,0,kz-d);g.position.lerp(to,f);g.rotation.set(g.rotation.x*(1-f),g.rotation.y*(1-f),g.rotation.z*(1-f));g.scale.setScalar(mix(g.scale.x,h/(1.9556*.92)*1.004,f))}
  hero.scale.setScalar(1+.035*hit(t,2)+.02*hit(t,4));r.render(s,k);label('1','ORBIT',t)}};

const footage=async(n,C)=>{const o=[];for(let i=0;i<C[n].n;i++)o.push('a/'+n+'_'+String(i).padStart(3,'0')+'.jpg');return Promise.all(o.map(async u=>{const i=new Image;i.src=u;await i.decode();return i}))};
SC.ui=async()=>{const C=await J('clips.json'),F={c1:await footage('c1',C),c4:await footage('c4',C)},song=await J('wave.json');
 const bracket=(x,y,w,h,l)=>{c.beginPath();for(const[a,b]of[[0,0],[1,0],[0,1],[1,1]]){const X=x+a*w,Y=y+b*h,u=a?-l:l,v=b?-l:l;c.moveTo(X+u,Y);c.lineTo(X,Y);c.lineTo(X,Y+v)}c.stroke()};
 return t=>{const p=t/B,A=p<3,n=A?'c1':'c4',lt=A?t:t-3*B,i=Math.min(C[n].n-1,Math.floor(lt*60*(A?1:.8))),im=F[n][i],tr=C[n].track[i];
  const z=(A?1:1.0)*(1+.035*out(lt/1.7,2)+.07*hit(t,A?0:3,.12)*(A?0:1)),sw=607.5/z,sh=1080/z,cx=A?mix(1056,1010,out(lt/1.2,2)):770,x0=cl(cx-sw/2,0,1920-sw),y0=(1080-sh)*.35,q=W/sw;
  r.setClearColor(0,1);r.clear();c.filter='contrast(1.14) saturate(1.12)';c.drawImage(im,x0,y0,sw,sh,0,0,W,H);c.filter='none';
  const X=(tr[0]-x0)*q,Y=(tr[1]-y0)*q+(A?0:20),bw=A?C[n].bw*q*1.12:690,bh=A?C[n].bh*q*1.12:860,a=out(lt/.32),bl=cl(1-lt/.25);
  c.strokeStyle='#fff';c.lineWidth=5;const g=mix(90,0,a);c.globalAlpha=a;bracket(X-bw/2-g,Y-bh/2-g,bw+2*g,bh+2*g,48);
  // ring dial, one tick per beat of the bar moves
  const R=bw*.5+150;c.lineWidth=2.5;c.save();c.beginPath();c.rect(0,0,W,H);c.rect(X-bw/2-26,Y-bh/2-26,bw+52,bh+52);c.clip('evenodd');c.translate(X,Y);c.rotate(p*.26);
  if(A)for(let j=0;j<72;j++){const on=j%6==0,e=cl(a*90-j);c.globalAlpha=e*(on?.95:.5);c.save();c.rotate(j/72*6.2832);c.beginPath();c.moveTo(0,-R);c.lineTo(0,-R-(on?30:13)-(on?16*hit(p%1*B,0,.12):0));c.stroke();c.restore()}
  c.rotate(-p*.7);c.globalAlpha=a;c.strokeStyle='#ffd21f';c.lineWidth=6;c.beginPath();c.arc(0,0,R-20,0,1.1*a);if(A)c.stroke();c.restore();
  // leader line + name
  const ly=A?Math.min(Y+bh/2+250,1320):1450,lx=A?70:W-70,dir=A?1:-1,e2=out((lt-.18)/.35);c.globalAlpha=1;c.strokeStyle='#fff';c.lineWidth=3;c.beginPath();const sx=A?X-bw/2:X+bw/2,sy=Y+bh/2;c.moveTo(sx,sy);c.lineTo(mix(sx,lx+dir*60,e2),mix(sy,ly-20,e2));if(e2>.98)c.lineTo(lx,ly-20);c.stroke();
  const e3=out((lt-.36)/.3);c.save();c.beginPath();c.rect(A?0:W/2-200,ly-10,(A?700:W/2+200),190);c.clip();c.textAlign=A?'left':'right';c.textBaseline='top';c.fillStyle='#fff';c.shadowColor='rgba(0,0,0,.45)';c.shadowBlur=18;c.font='112px Anton';c.fillText('OLISE',lx,ly+mix(150,8,e3));c.fillStyle='#ffd21f';const wv=c.measureText('OLISE').width;if(A)c.fillText('17',lx+dir*(wv+26),ly+mix(190,8,e3));c.restore();
  // real waveform of the song with a playhead
  c.shadowBlur=0;const y=1700,M=96,bx=(W-140)/M;for(let j=0;j<M;j++){const f=j/M,v=song[j]*62+4;c.fillStyle=f<p/6?'#ffd21f':'rgba(255,255,255,.75)';c.fillRect(70+j*bx,y-v/2,bx*.45,v)}
  if(!A)flash(.55*bl*bl);label('2','UI WORLD',t)}};

SC.frame=async()=>{const s=new T.Scene(),k=cam(28);
 const mk=async(n,o)=>{const g=new T.Group(),bg=await load(n+'_bg.jpg'),ct=await load(n+'_cut.png'),a=ct.image.width/ct.image.height,h=o.h,w=h*a,fw=o.fw,fh=o.fh;
  const wc=document.createElement('canvas');wc.width=1600;wc.height=2400;const wq=wc.getContext('2d');wq.fillStyle=o.wall;wq.fillRect(0,0,1600,2400);wq.fillStyle=o.tone;wq.font='560px Anton';wq.textAlign='center';wq.textBaseline='middle';for(let i=0;i<5;i++)wq.fillText('OLISE',i%2?920:680,i*520+170);
  const wt=new T.CanvasTexture(wc);wt.colorSpace=T.SRGBColorSpace;const wall=new T.Mesh(new T.PlaneGeometry(4.4,6.6),new T.MeshBasicMaterial({map:wt}));wall.position.z=-1.4;
  const sh=shadow(fw,fh,.55);sh.position.set(.22,-.3,-.5);const br=.075;
  const M=k=>new T.MeshBasicMaterial({color:new T.Color(o.frame).multiplyScalar(k)}),ms=[M(.72),M(.8),M(.9),M(.6),M(1),M(.5)];
  const bar=(x,y,ww,hh,d)=>{const m=new T.Mesh(new T.BoxGeometry(ww,hh,d),ms);m.position.set(x,y,d/2-.12);return m};
  const plate=new T.Mesh(crop(new T.PlaneGeometry(fw*1.3,fh*1.3),bg,fw/fh,o.fx,o.fy,o.pz),null);
  const clip=(m,rel)=>{m.onBeforeCompile=q=>{q.uniforms.box=m.userData.box={value:new T.Vector4(-fw/2,fw/2,-fh/2,fh/2)};q.uniforms.rel=m.userData.rel={value:0};
    q.vertexShader='uniform mat4 fm;varying vec3 vL;\n'.replace('uniform mat4 fm;','')+q.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvL=(vec4(transformed,1.)).xyz;');
    q.uniforms.os=m.userData.os={value:new T.Vector3(0,0,1)};
    q.fragmentShader='uniform vec4 box;uniform float rel;uniform vec3 os;varying vec3 vL;\n'+q.fragmentShader.replace('#include <map_fragment>','vec2 L=vL.xy*os.z+os.xy;if(L.y<box.z)discard;if(rel<.5&&(L.x<box.x||L.x>box.y||L.y>box.w))discard;\n#include <map_fragment>')};return m};
  plate.material=clip(new T.MeshBasicMaterial({map:bg}));plate.position.z=-.13;
  const geo=new T.PlaneGeometry(w,h),sub=new T.Mesh(geo,clip(new T.MeshBasicMaterial({map:ct,transparent:true})));
  const ss=new T.Mesh(geo,clip(new T.MeshBasicMaterial({map:ct,color:0,transparent:true,opacity:.35,depthWrite:false})));
  g.add(sh,plate,bar(-fw/2,0,br,fh+br,.3),bar(fw/2,0,br,fh+br,.3),bar(0,fh/2,fw+br,br,.3),ss,sub,bar(0,-fh/2,fw+br,br*1.3,.44));
  ss.renderOrder=1;sub.renderOrder=2;const root=new T.Group();root.add(wall,g);s.add(root);
  return(t,rel,vis)=>{root.visible=vis;if(!vis)return;const R=t>=rel*B?1:0,u=R?back((t-rel*B)/.34,2.2):0,z=mix(o.s0??.9,1,u)*(1+.05*(o.h2?hit(t,o.h2):0));const y=-fh/2+h*z/2-mix(.16,.03,u),x=o.x*z;
   for(const[m,dx,dy,zz]of[[sub,0,0,.25],[ss,.13,-.10,-.08]]){m.position.set(x+dx,y+dy,zz);m.scale.setScalar(z);const d=m.material.userData;if(d.os){d.os.value.set(x+dx,y+dy,z);d.rel.value=m===sub?R:0}}
   const d=plate.material.userData;if(d.os)d.os.value.set(0,0,1);
   const e=back(t/.45,1.2);g.position.x=o.gx||0;g.scale.setScalar(o.sc*mix(.72,1,e)*(1+.03*hit(t,rel)));g.rotation.set(mix(.10,-.03,t/2),mix(o.ry,-o.ry*.75,io(t/1.9)),mix(o.rz,0,e))}};
 const a=await mk('cream',{h:2.62,fw:2.12,fh:2.1,wall:'#b8152c',tone:'#a30f24',frame:0xfaf7f0,fx:.42,fy:.45,pz:.8,x:-.05,gx:.09,sc:.84,ry:.42,rz:-.12});
 const b=await mk('trophy',{h:3.05,fw:2.12,fh:2.45,wall:'#efe8da',tone:'#e4dac7',frame:0xb8152c,fx:.5,fy:.36,pz:.72,x:-.03,gx:0,sc:.95,ry:-.40,rz:.10,h2:2});
 let first=1;return t=>{const p=t/B,A=p<3,lt=A?t:t-3*B;k.position.set(0,0,8.4-.45*out(lt/1.8,2));k.lookAt(0,0,0);
  a(lt,1,A);b(lt,1,!A);r.render(s,k);if(first){first=0;a(lt,1,A);b(lt,1,!A);r.render(s,k)}flash(A?0:.5*hit(lt,0,.045));label('3','FRAME BREAK',t)}};

SC.glass=async()=>{const s=new T.Scene(),k=cam(26),D=8;const pm=new T.PMREMGenerator(r);s.environment=pm.fromScene(new RoomEnvironment,.02).texture;
 const vh=viewH(26,D),vw=vh*W/H,font=new Font(await new TTFLoader().loadAsync('a/Anton-Regular.ttf'));
 const mat=new T.MeshPhysicalMaterial({color:0xffffff,transmission:1,roughness:.015,ior:1.5,thickness:1.5,dispersion:6,clearcoat:1,clearcoatRoughness:.02,envMapIntensity:1.5,specularIntensity:1,emissive:0xffffff,emissiveIntensity:.03});
 const mk=(str,size,depth,gap,fit)=>{const g=new T.Group();let x=0;const L=[];for(const ch of str){const q=new TextGeometry(ch,{font,size,depth,curveSegments:18,bevelEnabled:true,bevelThickness:size*.07,bevelSize:size*.035,bevelSegments:8});q.computeBoundingBox();const b=q.boundingBox,ww=b.max.x-b.min.x;q.translate(-b.min.x-ww/2,-(b.max.y+b.min.y)/2,-depth/2);const h=new T.Group();h.add(new T.Mesh(q,mat));h.position.x=x+ww/2;x+=ww+gap;g.add(h);L.push(h)}for(const m of L)m.position.x-=(x-gap)/2;g.scale.set(vw*fit/(x-gap),vw*fit/(x-gap),vw*fit/(x-gap));
  const cv=document.createElement('canvas');cv.width=1080;cv.height=900;const q=cv.getContext('2d');q.filter='blur(16px)';q.font=(str.length>2?430:760)+'px Anton';q.textAlign='center';q.textBaseline='middle';q.fillText(str,540,450);const sh=new T.Mesh(new T.PlaneGeometry(vw*1.12,vw*1.12*900/1080),new T.MeshBasicMaterial({map:new T.CanvasTexture(cv),transparent:true,opacity:.0}));s.add(g);return[g,L,sh]};
 const l=new T.DirectionalLight(0xffffff,3);s.add(l);
 const set=async(bg,fx,fy,z,cutn,ch,cx,cy,cxo)=>{const b=await load(bg),ct=await load(cutn),a=ct.image.width/ct.image.height,g=new T.Group();
  const pl=new T.Mesh(crop(new T.PlaneGeometry(vw*1.55,vh*1.55),b,W/H,fx,fy,z),new T.MeshBasicMaterial({map:b}));pl.position.z=-2.2;
  const cu=new T.Mesh(new T.PlaneGeometry(ch*a,ch),new T.MeshBasicMaterial({map:ct,transparent:true})),sh=new T.Mesh(cu.geometry,new T.MeshBasicMaterial({map:ct,color:0,transparent:true,opacity:.3,depthWrite:false}));
  cu.position.set(cxo,-vh/2+ch/2+cy,.75);sh.position.set(cxo+.12,-vh/2+ch/2+cy-.1,.55);sh.renderOrder=1;cu.renderOrder=2;g.add(pl,sh,cu);s.add(g);return[g,cu,sh,pl]};
 const A1=await set('wave_art.jpg',.5,.5,1,'cream_cut.png',2.62,0,-.06,.14),B1=await set('trophy_bg.jpg',.5,.26,.5,'trophy_cut.png',2.86,0,-.1,0);
 const[g1,L1]=mk('OLISE',1,.24,.07,.80),[g2,L2]=mk('17',2.1,.5,.12,.60);
 return t=>{const p=t/B,A=p<3,lt=A?t:t-3*B;A1[0].visible=g1.visible=A;B1[0].visible=g2.visible=!A;const Q=A?A1:B1;
  const zz=1+.05*out(lt/1.8,2)+.03*hit(t,2);k.position.set(mix(-.42,.42,io(p%3/3)),.05,D/zz);k.lookAt(0,0,-.2);
  const e=back(lt/.5,1.1),y0=-vh/2;for(const m of[Q[1],Q[2]]){m.position.y=(m.userData.y??=m.position.y)-(1-e)*1.2}
  l.position.set(Math.sin(p*1.3-1)*6,3,5);
  if(A){g1.position.set(0,.92,0);L1.forEach((m,i)=>{const e=back((t-.055*i)/.5,1.4);m.position.y=mix(2.6,0,e)+.10*hit(t-.03*i,2,.14);m.rotation.set(mix(-1.1,0,e)+.06,mix(-1,0,e)+.30*Math.sin(p*1.3-1.6+i*.18),0)})}
  else{g2.position.set(0,.86,-.25);L2.forEach((m,i)=>{const e=back((lt-.08*i)/.5,1.3);m.position.y=mix(2.4,0,e);m.rotation.set(mix(-.9,0,e),mix(.9,0,e)+.32*Math.sin(p*1.2-5+i*.25),0)})}
  r.render(s,k);flash(A?0:.35*hit(lt,0,.05));label('4','GLASS TYPE',t)}};

SC.doodle=async()=>{const O=await J('outline.json');const im=async n=>{const i=new Image;i.src='a/'+n;await i.decode();return i},A1=await im('action.jpg'),A2=await im('side.jpg');
 const rnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
 // boil: three hand-drawn versions of every line, swapped 10 times a second
 const line=(P,e,seed,w=9,col='#fff',j=5)=>{if(e<=0)return;const n=Math.max(2,Math.ceil(P.length*cl(e)));c.strokeStyle=col;c.lineCap=c.lineJoin='round';const Q=P.slice(0,n).map((q,i)=>[q[0]+(rnd(seed*97+i*3.1)-.5)*2*j,q[1]+(rnd(seed*53+i*7.7)-.5)*2*j]);
  c.shadowColor='rgba(0,0,0,.35)';c.shadowBlur=6;for(let i=1;i<Q.length;i++){c.lineWidth=w*(.7+.6*rnd(seed+i*1.7));c.beginPath();const a=Q[i-1],b=Q[i],z=Q[i-2]||a;c.moveTo((z[0]+a[0])/2,(z[1]+a[1])/2);c.quadraticCurveTo(a[0],a[1],i==Q.length-1?b[0]:(a[0]+b[0])/2,i==Q.length-1?b[1]:(a[1]+b[1])/2);c.stroke()}c.shadowBlur=0};
 const el=(x,y,a,b,turn=2.15,rot=0,n=44)=>Array.from({length:n},(_,i)=>{const u=i/(n-1)*turn*Math.PI-2,s=1+.10*i/n;return[x+Math.cos(u+rot)*a*s,y+Math.sin(u+rot)*b*s]});
 const seg=(x,y,X,Y,bend=0,n=12)=>Array.from({length:n},(_,i)=>{const u=i/(n-1);return[mix(x,X,u)-(Y-y)*bend*4*u*(1-u),mix(y,Y,u)+(X-x)*bend*4*u*(1-u)]});
 return t=>{const p=t/B,A=p<3,lt=A?t:t-3*B,sd=1+Math.floor(t*10)%3;const z=(A?1.12:1.0)*(1+.05*out(lt/2,2)+.05*hit(lt,0,.12)),sw=607.5/z,sh=1080/z;
  const fx=A?775:1010,fy=A?590:520,x0=cl(fx-sw/2,0,1920-sw),y0=cl(fy-sh/2,0,1080-sh),q=W/sw,M=(x,y)=>[(x-x0)*q,(y-y0)*q];r.setClearColor(0,1);r.clear();c.drawImage(A?A1:A2,x0,y0,sw,sh,0,0,W,H);
  if(A){const o=O.map(v=>M(...v));const b=M(968,868);line(o.concat(o.slice(0,2)),(lt-.08)/.55,sd,10,'#fff',4);
   line(el(b[0],b[1],98,92),(lt-B)/.28,sd+5,11,'#ffd21f',4);
   for(let i=0;i<4;i++){const a=M(660-i*34,470+i*78),d=M(520-i*30,480+i*80);line(seg(...a,d[0],d[1],.03),(lt-B*1.5-i*.05)/.16,sd+9+i,9,'#fff',4)}
   for(let i=0;i<5;i++){const a=-2.5+i*.62,u=(lt-B*2-i*.03)/.12;line(seg(b[0]+Math.cos(a)*128,b[1]+Math.sin(a)*122,b[0]+Math.cos(a)*(196+(i%2)*26),b[1]+Math.sin(a)*(190+(i%2)*26),0,5),u,sd+20+i,11,'#ffd21f',3)}}
  else{const y=1560;c.save();c.font='230px Anton';c.textAlign='center';c.textBaseline='middle';c.lineWidth=7;c.lineJoin='round';const e=out((lt-B)/.2);c.globalAlpha=e;c.translate(W/2,y);c.rotate(-.05+(sd-2)*.006);c.scale(mix(1.3,1,e),mix(1.3,1,e));c.strokeStyle='#fff';c.shadowColor='rgba(0,0,0,.4)';c.shadowBlur=14;c.strokeText('SHHH',(sd-2)*3,(sd%2)*3);c.restore();
   line(seg(270,1700,820,1684,.02,18),(lt-B*1.4)/.2,sd+40,14,'#ffd21f',5);line(seg(800,1720,330,1736,.02,18),(lt-B*1.65)/.2,sd+41,12,'#ffd21f',5)}
  flash(A?0:.4*hit(lt,0,.05));label('5','DOODLE BOIL',t)}};

let cur,name;await document.fonts.load('40px Anton');await document.fonts.load('40px Play');
window.go=async(n,t)=>{if(n!==name){cur=await SC[n]();name=n}c.setTransform(S,0,0,S,0,0);c.globalAlpha=1;c.shadowBlur=0;c.clearRect(0,0,W,H);cur(t);return 1};
window.ready=1;
