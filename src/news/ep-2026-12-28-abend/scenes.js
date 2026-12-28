// Evening bulletin. Full-screen illustrated stories on a studio video wall; both hosts sit in front of it. Calm camera, nothing flashes.
Object.assign(HOST.klaus,{top:['#34425a','#1d2738'],dark:'#141c2a'});Object.assign(HOST.rafael,{top:['#41506b','#273349'],dark:'#1a2333'});
const F='Inter',N='#0e1b30',INK='#151d2c',WH=1320,BLU='#1a5fc4',RED='#a3212c',GRY='#2b3444';
const X=(s,x,y,size,col=N,w=600,o={})=>T(s,x,y,size,col,{f:F,w,sh:0,a:'left',...o});
const q=(l,p,o)=>DATA.lines.some(x=>x.id===l)?cue(l,p,o):1e9,fade=(p,f)=>{if(p<=0)return;c.save();c.globalAlpha*=cl(p);f();c.restore()};
const wrap=(s,size,w,max)=>{c.font=`${w} ${size}px ${F}`;const o=[];let l='';for(const x of s.split(' ')){if(l&&c.measureText(l+' '+x).width>max){o.push(l);l=x}else l=l?l+' '+x:x}o.push(l);return o};
// outlined shapes
const B=(x,y,w,h,f,r=0,lw=5)=>R(x,y,w,h,r,f,INK,lw),PO=(p,f,lw=5)=>P(p,f,INK,lw),LI=(p,col,w,o=9)=>{L(p,INK,w+o);L(p,col,w)};
const CI=(x,y,r,f,ry,lw=5)=>{O(x,y,r,f,ry);c.strokeStyle=INK;c.lineWidth=lw;c.stroke()};
const PA=(f,col,lw=5)=>{c.beginPath();f();c.closePath();c.fillStyle=col;c.fill();if(lw){c.strokeStyle=INK;c.lineWidth=lw;c.lineJoin='round';c.stroke()}};
// feet at y, ~270 tall
let TT=0; // scene clock for idle motion
const man=(x,y,s,o={})=>at(x,y,()=>{const id=o.id||1,bre=Math.sin(TT*1.9+id*2.1)*1.6,sway=Math.sin(TT*.8+id*1.7)*.022,blk=(TT*.29+id*.37)%1<.035,wk=o.walk,kn=o.kneel||0,kd=kn*56;const k=o.skin||'#eab891',top=o.top||'#3d5a80',pn=o.pants||'#2f3a4d',ln=(o.lean||0)+sway;
  if(o.habit){if(kn<.4)for(const q of[Math.PI,0]){const a=(wk||0)+q,fx=Math.sin(a)*15*(o.dir||1),up=Math.max(0,Math.cos(a))*4;B(fx-13,-13-up,28,14,'#1b212c',7,4)}const h=Math.sin((wk||0)*2)*3;PA(()=>{const m=46+kn*20;c.moveTo(-33,-112+kd);c.lineTo(33,-112+kd);c.quadraticCurveTo(40+kn*14,-60+kd*.5,m+h,-13+kn*10);c.quadraticCurveTo(0,-5+kn*10,-m+h,-13+kn*10);c.quadraticCurveTo(-40-kn*14,-60+kd*.5,-33,-112+kd)},top);for(const d of[-18,2,20])L([[d*.7,-92+kd],[d*(1+kn*.5)+h*.7,-18+kn*8]],'rgba(10,16,30,.35)',4)}
  else if(wk!=null){for(const q of[Math.PI,0]){const a=wk+q,fx=Math.sin(a)*19*(o.dir||1),up=Math.max(0,Math.cos(a))*9;LI([[0,-112],[fx*.55+(o.dir||1)*up*.7,-62-up*.5],[fx,-12-up]],pn,24);B(fx-13,-14-up,29,15,'#1b212c',7,4)}if(o.skirt)PO([[-32,-130],[32,-130],[40,-34],[-40,-34]],pn)}else if(o.skirt){LI([[-14,-60],[-14,-10]],k,14);LI([[14,-60],[14,-10]],k,14);PO([[-34,-130],[34,-130],[46,-50],[-46,-50]],pn)}else{LI([[-15,-112],[-19,-10]],pn,24);LI([[15,-112],[19,-10]],pn,24)}
  if(wk==null&&!o.habit){B(-36,-12,28,15,'#1b212c',7,4);B(9,-12,28,15,'#1b212c',7,4)}
  at(0,-100+kd+bre-(wk!=null?Math.abs(Math.cos(wk))*3:0),()=>{const arm=(a,b)=>{if(!a)return;LI([[b*32,-84],...a],o.sleeve||top,19);const h=a[a.length-1];CI(h[0],h[1],12,o.glove||k,12,4)};
    if(o.back)arm(o.aL,-1);
    if(o.habit)PA(()=>{c.moveTo(-38,-150);c.bezierCurveTo(-42,-200,42,-200,38,-150);c.quadraticCurveTo(44,-100,52,-52);c.quadraticCurveTo(0,-40,-52,-52);c.quadraticCurveTo(-44,-100,-38,-150)},o.veil);
    B(-36,-110,72,o.long?150:112,top,[24,24,8,8]);if(o.apron){B(-26,-70,52,112,o.apron,8,4)}if(o.strip){c.fillStyle=o.strip;c.fillRect(-33,-52,66,9);c.fillRect(-33,-26,66,9)}
    R(-10,-122,20,18,0,k);CI(0,-146,30,k,33);
    if(!o.noface){for(const q of[-1,1])O(q*10+(o.dir||0)*7,-148,3.6,INK,o.sleep||blk?1:4.4);if(o.sad)for(const q of[-1,1])L([[q*6+(o.dir||0)*7,-159],[q*15+(o.dir||0)*7,-156]],INK,3);c.strokeStyle=INK;c.lineWidth=3.5;c.beginPath();const dx=(o.dir||0)*7;if(o.oh){O(dx,-130,6,'#7a2b2b',8)}else{c.moveTo(-8+dx,-132);c.quadraticCurveTo(dx,o.helm||o.sad?-135:-127,8+dx,-132);c.stroke()}}
    if(o.helm){PA(()=>{c.moveTo(-42,-150);c.bezierCurveTo(-40,-196,40,-196,42,-150)},o.helm);B(-46,-155,92,10,o.helm,5,4)}
    else if(o.habit){PA(()=>{c.moveTo(-36,-140);c.bezierCurveTo(-44,-204,44,-204,36,-140);c.quadraticCurveTo(30,-172,0,-172);c.quadraticCurveTo(-30,-172,-36,-140)},o.veil);PA(()=>{c.moveTo(-31,-146);c.quadraticCurveTo(-28,-175,0,-175);c.quadraticCurveTo(28,-175,31,-146);c.quadraticCurveTo(22,-164,0,-164);c.quadraticCurveTo(-22,-164,-31,-146)},'#fff',3);PA(()=>{c.moveTo(-28,-117);c.quadraticCurveTo(0,-102,28,-117);c.quadraticCurveTo(26,-88,0,-84);c.quadraticCurveTo(-26,-88,-28,-117)},'#fff',3);L([[0,-72],[0,-34]],'#e6c987',5);L([[-9,-60],[9,-60]],'#e6c987',5);B(-37,-10,74,11,'#1f2940',4,4)}
    else if(o.bun){PA(()=>{c.moveTo(-33,-140);c.bezierCurveTo(-44,-196,44,-196,33,-140);c.quadraticCurveTo(20,-168,0,-168);c.quadraticCurveTo(-20,-168,-33,-140)},o.hair);CI(0,-192,15,o.hair,13)}
    else if(o.noface)CI(0,-150,31,o.hair||'#3a2a20',32);
    else PA(()=>{c.moveTo(-32,-142);c.bezierCurveTo(-42,-194,42,-194,32,-142);c.quadraticCurveTo(24,-164,4,-162);c.quadraticCurveTo(-22,-160,-32,-142)},o.hair||'#3a2a20');
    if(o.pony)PA(()=>{c.moveTo(-28,-160);c.quadraticCurveTo(-58,-150,-48,-104);c.quadraticCurveTo(-34,-130,-26,-140)},o.hair);
    if(!o.back)arm(o.aL,-1);arm(o.aR,1)},1,ln)},s,o.rot||0,Math.abs(s));
// ---- maps (NASA Blue Marble, public domain) ----
const BB={de:[46,-6,57,18],kuba:[15,-92,33,-68]};
function map(key,t,t0,d,a,b,pin,lb,o={}){const bb=BB[key],im=IMG[key],p=io(pr(t,t0,d)),h=a[2]*Math.pow(b[2]/a[2],p),la=lerp(a[0],b[0],p),lo=lerp(a[1],b[1],p),ky=WH/h,kx=ky*Math.cos(la*Math.PI/180),px=(x,y)=>[W/2+(x-lo)*kx,WH/2-(y-la)*ky];
  const[x0,y0]=px(bb[1],bb[2]),[x1,y1]=px(bb[3],bb[0]);c.fillStyle='#0b2c4a';c.fillRect(0,0,W,WH);c.imageSmoothingQuality='high';sv(()=>{c.filter='brightness(1.25) saturate(1.08)';c.drawImage(im,x0,y0,x1-x0,y1-y0)});
  const lines=(ls,col,w,close)=>{c.beginPath();for(const l of ls){l.forEach((z,i)=>{const[x,y]=px(z[0],z[1]);i?c.lineTo(x,y):c.moveTo(x,y)});if(close)c.closePath()}c.strokeStyle=col;c.lineWidth=w;c.lineJoin='round';c.stroke()};
  if(o.hi){sv(()=>{lines(GEO[o.hi],'rgba(255,255,255,0)',1,true);c.fillStyle=o.fill||'rgba(255,214,90,.20)';c.fill()})}
  lines(GEO[key],'rgba(255,255,255,.55)',2.5);if(o.hi)lines(GEO[o.hi],'#fff',5,true);
  (o.names||[]).forEach(([s,x,y,z])=>{const g=px(x,y);X(s,g[0],g[1],z||40,'rgba(255,255,255,.92)',700,{a:'center',sh:8})});
  const g=px(pin[1],pin[0]),k=pr(t,t0+.25,.3);if(k>0){const e=out(k),u=(t*.55)%1;c.strokeStyle=`rgba(255,255,255,${.6*(1-u)*e})`;c.lineWidth=5;c.beginPath();c.arc(g[0],g[1],20+u*46,0,TAU);c.stroke();O(g[0],g[1],19*e,'#fff');O(g[0],g[1],12*e,'#d8323f');
    fade(k,()=>{c.font=`800 54px ${F}`;const w=c.measureText(lb).width+60;sv(()=>{shadow(22,8);R(g[0]-w/2,g[1]-138,w,88,14,'#fff')});P([[g[0]-16,g[1]-51],[g[0]+16,g[1]-51],[g[0],g[1]-30]],'#fff');X(lb,g[0],g[1]-92,54,N,800,{a:'center'})})}}
const zoom=(t,t0,d,cx,cy,z,f)=>{TT=t;const k=1+(z-1)*io(pr(t,t0,d));at(cx,cy,()=>{c.translate(-cx,-cy);f()},k)};
// ---- 1 Leverkusen ----
const house=(x,y,w,h,col,roof,sd,lit,cut)=>{B(x,y-h,w,h,lg(0,y-h,0,y,col[0],col[1]));PO([[x-14,y-h],[x+34,y-h-70],[x+w-34,y-h-70],[x+w+14,y-h]],roof);const n=Math.floor((w-30)/92),st=(w-n*92)/2+14;
  for(let r=0;r<Math.floor((h-60)/138);r++)for(let i=0;i<n;i++){const a=x+st+i*92,b=y-h+38+r*138,l=rnd(sd+r*7+i*3)<lit;B(a,b,64,86,l?'#ffd98a':'#26344d',3);L([[a+32,b+2],[a+32,b+84]],INK,4);if(l){c.fillStyle='rgba(255,255,255,.18)';c.fillRect(a+3,b+3,28,80)}B(a-6,b+86,76,9,'#8d97a8',2,4)}};
const rock=(x,y,s,col,i)=>PO([0,1,2,3,4,5].map(k=>{const a=k/6*TAU+rnd(i+k)*.5,r=s*(.7+rnd(i*3+k)*.45);return[x+Math.cos(a)*r,y+Math.sin(a)*r*.72]}),col,4);
const lamp=(x,y,d)=>{LI([[x-34,y],[x,y-190]],'#5b6678',6,6);LI([[x+34,y],[x,y-190]],'#5b6678',6,6);LI([[x,y-250],[x,y-180]],'#5b6678',8,6);B(x-34,y-290,68,46,'#f6f0d2',6);sv(()=>{c.globalCompositeOperation='lighter';P([[x+d*20,y-288],[x+d*520,y-420],[x+d*560,y-40],[x+d*20,y-246]],lg(x,0,x+d*560,0,'rgba(255,240,195,.38)','rgba(255,240,195,0)'))})};
const blue=(x,y,t,ph)=>{B(x-26,y-16,52,20,'#5aa8ff',6,4);glow(x,y-6,150,'rgba(60,140,255,.8)',.42+.14*Math.sin(t*1.5+ph))};
const levBG=()=>{c.fillStyle=lg(0,0,0,900,'#0d1630','#2a3b62');c.fillRect(0,0,W,WH);for(let i=0;i<46;i++)O(rnd(i)*W,rnd(i+60)*420,1+rnd(i+9)*1.8,'rgba(255,255,255,.6)');
  house(-160,905,430,590,['#8e8478','#6f675f'],'#3a3f4c',3,.22);house(820,905,430,560,['#8a6f63','#6b544b'],'#3a3440',11,.28);
  // torn party walls
  PO([[270,300],[318,330],[300,420],[350,520],[322,640],[372,760],[360,905],[270,905]],'#5e564e');for(const y of[455,600,745])PO([[270,y],[372+(y%7)*6,y+6],[356,y+30],[270,y+26]],'#a39a8e');
  PO([[820,360],[782,420],[800,520],[748,640],[770,760],[720,905],[820,905]],'#57463f');for(const y of[500,640,780])PO([[820,y],[728,y+8],[742,y+32],[820,y+26]],'#a08d82');
  c.fillStyle='#39414f';c.fillRect(0,900,W,60);L([[0,900],[W,900]],INK,5);c.fillStyle=lg(0,955,0,WH,'#2b323f','#171c26');c.fillRect(0,955,W,WH);L([[0,957],[W,957]],'#8b95a5',7);
  const cs=['#9b9185','#7d756c','#b1a698','#8a5a4a','#6d675f'];PO([[285,905],[380,770],[470,720],[560,690],[660,745],[745,800],[805,905]],'#6a635b');
  for(let i=0;i<74;i++){const u=rnd(i+4),h=Math.sin(u*Math.PI)*205,x=290+u*515,y=898-rnd(i+44)*h;rock(x,y,18+rnd(i+80)*26,cs[i%5],i*5)}
  LI([[400,800],[520,640]],'#8b7355',12);LI([[640,720],[720,860]],'#7a6549',12);LI([[560,700],[600,600]],'#8a93a2',5,6);LI([[455,770],[430,660]],'#8a93a2',5,6)};
const lev=t=>{still('lev',levBG);for(let i=0;i<5;i++){const u=(t*.05+i/5)%1;cloud(540+Math.sin(i*2+t*.2)*30+u*70,690-u*520,1+u*1.7,.16*Math.sin(u*Math.PI),'170,175,190')}
  lamp(330,1000,1);lamp(760,1000,-1);
  const T0=q('K2')-.2;const FF={top:'#1d2a44',pants:'#1d2a44',strip:'#d9e04a',glove:'#23262e'},sw=Math.sin(t*1.7)*10,ps=.5-.5*Math.cos(t*1.7);
  man(470,880,.62,{...FF,id:1,helm:'#f3efe2',lean:.12+sw*.006,aR:[[62,-52],[88,-36+sw]],aL:[[-58,-50],[-40,-22]]});man(556,846,.62,{...FF,helm:'#f0c53a',aL:[[-58,-46],[-78,-30+sw]],aR:[[58,-46],[78,-34-sw]]});man(640,874,.62,{...FF,id:2,helm:'#f3efe2',lean:-.08-sw*.005,aL:[[-58,-52],[-80,-40-sw]],aR:[[52,-50],[40,-24]]});rock(lerp(520,594,ps),812-Math.sin(ps*Math.PI)*8,13,'#b1a698',7);
  // THW lorry, fire engine
  at(150,1075,()=>{B(-150,-190,250,150,'#1f4fae',8);X('THW',-120,-118,58,'#fff',800);B(100,-160,120,120,'#2459bd',[8,26,6,6]);B(124,-146,74,56,'#a9cdec',6);R(-150,-62,370,14,0,'#e8edf4');B(-160,-46,390,20,'#2b3342',4);for(const x of[-90,-20,160]){CI(x,-16,32,'#1a1f29');O(x,-16,14,'#8f99a8')}blue(150,-164,t,0)});
  at(965,1085,()=>{B(-100,-215,320,172,'#c4242f',8);B(-210,-180,114,136,'#cf2c37',[28,8,6,6]);B(-194,-162,72,60,'#a9cdec',6);R(-100,-104,320,18,0,'#f4f4ee');X('FEUERWEHR',-84,-160,29,'#fff',800);B(-216,-50,440,20,'#2b3342',4);for(const x of[-150,60,130]){CI(x,-16,33,'#1a1f29');O(x,-16,14,'#8f99a8')}blue(-150,-184,t,2)});
  man(450,1100,.8,{...FF,helm:'#f0c53a',dir:1,aR:[[56,-60],[86,-96+sw]],aL:[[-46,-46],[-42,-10]]});const wx=lerp(765,630,io(pr(t,T0,3.6)));man(wx,1112,.8,{id:4,walk:Math.min(0,t-T0-3.5)*3.6+Math.PI/2,top:'#1f4fae',pants:'#1f4fae',strip:'#e8edf4',helm:'#f3efe2',dir:-1,aL:[[-56,-56],[-70,-22]],aR:[[46,-46],[42,-10]]})};
// ---- flags ----
const FP=(x,y,w,h,t)=>(u,v)=>[x+u*w,y+v*h+Math.sin(u*5.2-t*1.7)*16*u];
const strip=(p,u0,u1,v0,v1,col,lw=0)=>{const a=[];for(let i=0;i<=16;i++)a.push(p(lerp(u0,u1,i/16),v0));for(let i=16;i>=0;i--)a.push(p(lerp(u0,u1,i/16),v1));P(a,col,lw?INK:undefined,lw)};
const star=(x,y,r,col)=>P([...Array(10)].map((_,i)=>{const a=i*Math.PI/5-Math.PI/2,k=i%2?r*.42:r;return[x+Math.cos(a)*k,y+Math.sin(a)*k]}),col);
const flagCU=(x,y,w,h,t)=>{const p=FP(x,y,w,h,t);for(let i=0;i<5;i++)strip(p,0,1,i/5,(i+1)/5,i%2?'#f7f8fb':'#1f4aa0');P([p(0,0),p(.42,.5),p(0,1)],'#c9252f');const s=p(.14,.5);star(s[0],s[1],h*.14,'#fff');strip(p,0,1,0,1,'rgba(0,0,0,0)',5)};
const flagUS=(x,y,w,h,t)=>{const p=FP(x,y,w,h,t);for(let i=0;i<13;i++)strip(p,0,1,i/13,(i+1)/13,i%2?'#f7f8fb':'#b8303a');strip(p,0,.42,0,7/13,'#27407c');for(let r=0;r<5;r++)for(let k=0;k<6-(r%2);k++){const s=p(.035+(r%2)*.035+k*.07,.055+r*.105);star(s[0],s[1],h*.026,'#fff')}strip(p,0,1,0,1,'rgba(0,0,0,0)',5)};
const pole=(x,y0,y1)=>{LI([[x,y0],[x,y1]],'#d6dce6',12);CI(x,y0-6,13,'#e2b64a')};
// ---- 1 embassy in Havana: the US flag comes down ----
const palm=(x,y,s)=>at(x,y,()=>{PA(()=>{c.moveTo(-14,0);c.quadraticCurveTo(10,-150,-4,-290);c.lineTo(16,-290);c.quadraticCurveTo(34,-150,18,0)},'#8a6a48');for(const[a,b]of[[-150,-300],[-120,-370],[-30,-410],[70,-400],[150,-340],[150,-270],[-160,-240]])PA(()=>{c.moveTo(4,-292);c.quadraticCurveTo(a*.5,b-50,a,b+20);c.quadraticCurveTo(a*.45,b+6,4,-280)},'#4f8a55',4)},s);
const embBG=()=>{c.fillStyle=lg(0,0,0,900,'#2a4677','#7d93b4','#eab98f');c.fillRect(0,0,W,WH);for(const[x,y,s]of[[220,330,1.5],[840,420,1.7],[520,560,1.2]])cloud(x,y,s,.35,'255,240,230');
  palm(60,980,1.15);palm(1030,985,1.2);
  B(170,560,740,420,lg(0,560,0,980,'#f0ebdf','#d5cbb8'));B(140,520,800,50,'#e2dac8',4);for(let r=0;r<2;r++)for(let i=0;i<7;i++){const a=212+i*98;if(r===1&&i===3)continue;B(a,610+r*180,58,104,'#5d7d9c',3,4);c.fillStyle='rgba(255,255,255,.22)';c.fillRect(a+4,614+r*180,22,96);B(a-6,714+r*180,70,10,'#c3b8a2',2,3)}
  B(490,770,100,210,'#5a4030',4);B(478,752,124,20,'#c3b8a2',3);B(400,712,280,50,'#2d4a78',4,4);X('US-BOTSCHAFT',540,738,32,'#fff',700,{a:'center'});
  c.fillStyle='#8c8f98';c.fillRect(0,980,W,WH);L([[0,980],[W,980]],INK,5);c.fillStyle=lg(0,1040,0,WH,'#4a4f5b','#23262e');c.fillRect(0,1040,W,WH);L([[0,1040],[W,1040]],'#c9ccd3',6);
  for(let i=0;i<11;i++){const x=20+i*46;if(x>430)break;LI([[x,985],[x,900]],'#2c3340',6,4)}for(let i=0;i<10;i++)LI([[650+i*46,985],[650+i*46,900]],'#2c3340',6,4);LI([[0,905],[430,905]],'#2c3340',7,5);LI([[650,905],[W,905]],'#2c3340',7,5)};
const emb=t=>{still('emb',embBG);pole(90,270,985);flagCU(98,285,330,200,t);pole(700,270,985);flagUS(708,285+io(pr(t,q('K1','USA')-.3,6.5))*190,300,190,t+1);
  [[560,.84,'#39465c','#2b211c'],[690,.8,'#6b5344','#6a4a2c'],[420,.82,'#5a6470','#3a2a20']].forEach(([x0,sc,top,hair],i)=>{const x=x0+t*31,w=t*3.4+i*1.3,s=Math.sin(w)*9;man(x,1072,sc,{id:i+1,top,pants:'#262f40',hair,sad:1,dir:1,walk:w,aL:[[-42,-48],[-34+s*2,-14]],aR:[[42,-48],[46-s,-12]]});at(x+(46-s)*sc,1072-104*sc,()=>{B(-32,8,64,52,'#8a5a34',8,4);L([[-12,8],[-12,-3],[12,-3],[12,8]],INK,5)},sc)})};
// ---- 2 lectern with quote ----
const podBG=()=>{c.fillStyle=lg(0,0,0,WH,'#16305c','#0d1c38');c.fillRect(0,0,W,WH);for(let i=0;i<14;i++){c.fillStyle=lg(i*80,0,i*80+80,0,'rgba(255,255,255,.07)','rgba(0,0,0,.20)');c.fillRect(i*80,0,80,1010)}c.fillStyle='#3a2c26';c.fillRect(0,1010,W,WH);L([[0,1010],[W,1010]],INK,5);
  PO([[400,800],[680,800],[650,1080],[430,1080]],'#6b4630');B(376,770,328,40,'#825638',6);CI(540,925,62,'#e2b64a');CI(540,925,46,'#2d4a78');star(540,925,30,'#fff');for(const d of[-1,1]){LI([[540+d*34,770],[540+d*20,706]],'#8c99ad',6,5);B(540+d*20-14,668,28,44,'#5b6678',12,4)}};
const pod=t=>{still('pod',podBG);for(const x of[70,830]){pole(x,610,1010);const p=FP(x+8,625,170,250,t*.6);flagUS(x+8,630,175,125,t*.7)}
  {const n=Math.sin(t*5)*5*(.5+.5*Math.sin(t*.9)),h=Math.sin(t*1.2)*7;man(215,1215,1.5,{id:3,back:1,noface:1,top:'#55657d',hair:'#6a4a2c',aL:[[-52,-52],[-30,-22]],aR:[[54,-60],[66,-118+h]]});at(314,888+h*1.5,()=>{LI([[0,34],[0,-8]],'#2b3342',11,5);CI(0,-24,17,'#59667a',21,4)});
  man(860,1225,1.5,{id:5,back:1,noface:1,top:'#7a4a52',hair:'#2b211c',aL:[[-54,-52],[-74,-66]],aR:[[50,-54],[34,-24]]});at(734,955,()=>{B(-46,-36,76,62,'#fff',5,4);for(let i=0;i<3;i++)L([[-36,-22+i*15],[-36+52*cl((t*.35+3-i)%4/1.2),-22+i*15]],'#7d889a',4);LI([[-6+n,6+n*.4],[22+n,34]],'#d9a12b',6,4)})}
  const a=io(pr(t,q('R1')+.1,.5));sv(()=>{shadow(30,10);R(90,265,850,310,22,'#fff')});R(90,265,14,310,7,'#a3212c');X('Trump warnt Kuba',140,330,42,'#5b6678',700);
  fade(io(pr(t,q('R1')+.1,.5)),()=>X('„Gewalt, wie es sie',140,418,68,N,800));fade(a,()=>X('noch nie gesehen hat“',140,503,68,N,800))};
// ---- 3 petrol station ----
const carBody=(x,y)=>at(x,y,()=>{PA(()=>{c.moveTo(-20,-60);c.quadraticCurveTo(-24,-120,40,-128);c.lineTo(110,-136);c.quadraticCurveTo(160,-214,240,-216);c.lineTo(400,-216);c.lineTo(400,-40);c.lineTo(-16,-40);c.closePath()},'#2f6fc0');PO([[136,-136],[178,-190],[246,-194],[246,-136]],'#b7d6ee',4);PO([[262,-136],[262,-194],[400,-194],[400,-136]],'#b7d6ee',4);L([[254,-136],[254,-44]],INK,4);B(268,-112,34,9,'#1b3f73',4,3);O(2,-92,14,'#ffe9a8',11);CI(80,-36,46,'#1a1f29');O(80,-36,22,'#aab4c4');CI(340,-36,46,'#1a1f29');O(340,-36,22,'#aab4c4')});
const tankBG=()=>{c.fillStyle=lg(0,0,0,900,'#86b4de','#d6e7f4');c.fillRect(0,0,W,WH);for(const[x,y,s]of[[640,330,1.3],[930,420,1.1]])cloud(x,y,s,.8,'255,255,255');PO([[0,860],[160,790],[360,840],[560,780],[800,835],[W,790],[W,960],[0,960]],'#8fb088',4);c.fillStyle='#9aa1ab';c.fillRect(0,940,W,WH);L([[0,940],[W,940]],INK,5);
  B(690,560,34,390,'#d8dee8',4);B(960,560,34,390,'#d8dee8',4);B(500,480,620,84,'#1a5fc4',8);R(500,532,620,14,0,'#ffd873');X('TANKSTELLE',540,512,42,'#fff',800);
  B(545,960,170,30,'#c7cdd8',6);B(560,680,140,284,'#f2f4f8',12);B(576,700,108,84,'#26344d',6,4);X('E10',630,728,30,'#ffd873',800,{a:'center'});for(let i=0;i<3;i++)B(580+i*36,806,28,34,['#2f9a5c','#2b3342','#d9a12b'][i],5,3);
  LI([[120,960],[120,770]],'#7c8797',18);LI([[330,960],[330,770]],'#7c8797',18)};
const tank=t=>{still('tank',tankBG);carBody(760,1070);X(((t-q('R2')+.3)*1.7+4).toFixed(1).replace('.',',')+' l',630,762,26,'#fff',600,{a:'center'});const w=Math.sin(t*1.3)*6;c.lineCap='round';c.lineWidth=14;c.strokeStyle=INK;c.beginPath();c.moveTo(700,860);c.bezierCurveTo(735,1000,690,1010,712,930+w);c.stroke();
  man(655,1090,1.02,{id:2,lean:.03+Math.sin(t*.9)*.025,top:'#c7683a',pants:'#33405a',hair:'#3a2a20',dir:1,aL:[[-50,-50],[-44,-12]],aR:[[62,-62],[92,-84+w]]});LI([[748,902+w],[784,892+w]],'#2b3342',12,6);
  // price board
  const off=io(pr(t,q('R2','fallen')-.1,.5));sv(()=>{shadow(24,8);R(60,262,400,520,22,'#16243c')});B(60,262,400,520,'#16243c',22);X('Tankrabatt',260,326,52,'#fff',800,{a:'center'});
  const k=1;fade(k,()=>{X('17 Cent',260,440,92,off>.5?'#9fb0c8':'#ffd873',800,{a:'center'});X('pro Liter',260,515,40,'#cfdcf0',600,{a:'center'});if(off>0)L([[90,446],[90+340*off,434]],'#e0525c',12)});
  B(90,570,340,180,'#fff',14,4);R(92,572,336,48,12,'#a3212c');X(t<q('R2','fallen')?'Nur noch bis':'Ab 1. Januar',260,597,32,'#fff',700,{a:'center'});X(t<q('R2','fallen')?'31. Dezember':'weg',260,682,t<q('R2','fallen')?46:74,N,800,{a:'center'})};
// ---- 4 the papal puppy ----
const puff=(x,y,rx,ry,n,col,ph=0,lw=5)=>PA(()=>{for(let i=0;i<=n;i++){const a=i/n*TAU+ph,b=(i-.5)/n*TAU+ph,px=x+Math.cos(a)*rx,py=y+Math.sin(a)*ry;if(!i)c.moveTo(px,py);else c.quadraticCurveTo(x+Math.cos(b)*rx*1.2,y+Math.sin(b)*ry*1.2,px,py)}},col,lw);
const chow=(x,y,s,t)=>at(x,y,()=>{const br=Math.sin(t*2)*2,wag=Math.sin(t*4.2)*.16;O(0,4,170,'rgba(40,20,10,.25)',20);
  at(118,-130,()=>{puff(34,-34,56,50,9,'#fbf6ea');puff(28,-28,28,24,7,'#efe5cf',.3,0)},1,wag);
  puff(0,-108,140,104+br,15,'#fbf6ea');for(const q of[-1,1])PA(()=>{c.moveTo(q*18,-96);c.lineTo(q*20,-14);c.quadraticCurveTo(q*22,6,q*50,4);c.quadraticCurveTo(q*82,4,q*76,-20);c.lineTo(q*82,-100)},'#fbf6ea');c.fillStyle='#fbf6ea';c.beginPath();c.ellipse(0,-112,104,52,0,0,TAU);c.fill();for(const q of[-1,1])for(const d of[38,56])L([[q*d,-8],[q*d,2]],'#b9ab8e',4);
  at(0,-250+br,()=>{for(const q of[-1,1]){PA(()=>{c.moveTo(q*48,-92);c.quadraticCurveTo(q*66,-150,q*98,-128);c.quadraticCurveTo(q*116,-104,q*96,-64)},'#f3ead6');PA(()=>{c.moveTo(q*64,-94);c.quadraticCurveTo(q*74,-124,q*90,-114);c.quadraticCurveTo(q*98,-100,q*88,-78)},'#e9b9a2',0)}
    puff(0,0,132,112,16,'#fdf9ef');puff(0,14,86,74,11,'#f6ecd8',.2,0);
    const bl=(t*.27)%1<.03?.15:1;for(const q of[-1,1]){O(q*38,-8,13,'#1c1512',14*bl);if(bl>.5)O(q*38+4,-13,4.5,'#fff');L([[q*26,-36],[q*50,-34]],'#cdbf9f',6)}
    O(0,34,44,'#fffaf0',30);PA(()=>{c.moveTo(-20,12);c.quadraticCurveTo(0,4,20,12);c.quadraticCurveTo(14,32,0,32);c.quadraticCurveTo(-14,32,-20,12)},'#1c1512',0);
    PA(()=>{c.moveTo(-13,48);c.lineTo(13,48);c.quadraticCurveTo(17,80+br*2,0,82+br*2);c.quadraticCurveTo(-17,80+br*2,-13,48)},'#5a6796',4);c.strokeStyle=INK;c.lineWidth=5;c.beginPath();c.moveTo(-34,40);c.quadraticCurveTo(-18,58,0,46);c.quadraticCurveTo(18,58,34,40);c.moveTo(0,32);c.lineTo(0,46);c.stroke()},1,Math.sin(t*1.1)*.05)},s);
const popeBG=()=>{c.fillStyle=lg(0,0,0,960,'#efe2c6','#e2cfa8');c.fillRect(0,0,W,WH);
  sv(()=>{c.beginPath();c.moveTo(330,930);c.lineTo(330,470);c.arc(540,470,210,Math.PI,0);c.lineTo(750,930);c.closePath();c.clip();c.fillStyle=lg(0,260,0,900,'#8fc0ea','#e6f1f8');c.fillRect(320,250,440,660);cloud(430,420,1,.8,'255,255,255');cloud(690,370,.9,.8,'255,255,255');
    c.translate(66,-120);B(380,760,320,300,'#e8dcc4',0,4);for(let i=0;i<8;i++)B(392+i*40,780,14,130,'#f7f0e0',2,3);PA(()=>{c.moveTo(440,740);c.bezierCurveTo(440,590,640,590,640,740)},'#8aa6b8',4);for(let i=-2;i<=2;i++)L([[540+i*32,736],[540+i*13,630]],'rgba(20,30,50,.35)',4);B(430,736,220,28,'#f3ead6',3,4);B(522,590,36,42,'#f3ead6',4,4);L([[540,590],[540,548]],INK,6);L([[526,562],[554,562]],INK,6)});
  c.strokeStyle='#b8995e';c.lineWidth=26;c.beginPath();c.moveTo(330,930);c.lineTo(330,470);c.arc(540,470,210,Math.PI,0);c.lineTo(750,930);c.stroke();c.strokeStyle=INK;c.lineWidth=4;for(const d of[-13,13]){c.beginPath();c.moveTo(330-d,930);c.lineTo(330-d,470);c.arc(540,470,210+d,Math.PI,0);c.lineTo(750+d,930);c.stroke()}
  for(const x of[60,860]){B(x,330,130,570,lg(x,0,x+130,0,'#fbf5e8','#fffdf6','#d9caa8'),4);for(let i=1;i<4;i++)L([[x+i*32,350],[x+i*32,880]],'rgba(120,95,50,.28)',5);B(x-22,280,174,56,'#d8b766',8);B(x-22,890,174,44,'#d8b766',6)}
  c.fillStyle=lg(0,930,0,WH,'#c9a77c','#8a6a49');c.fillRect(0,930,W,WH);L([[0,930],[W,930]],INK,5);for(let i=-7;i<=7;i++)L([[540+i*90,932],[540+i*230,WH]],'rgba(80,50,25,.22)',4);CI(470,1085,420,'#a33a40',66);c.strokeStyle='#e6c987';c.lineWidth=7;c.beginPath();c.ellipse(470,1085,384,52,0,0,TAU);c.stroke()};
const pope=t=>{still('pope',popeBG);const w=Math.sin(t*3)*15,pet=pr(t,q('R5')+.05,1.8);
  chow(400,1078,.62,t);
  if(pet>0)fade(1,()=>{const x=lerp(1270,665,1-(1-pet)**1.6),y=1080;man(x,y,2.1,{id:2,kneel:io(pr(t,q('R5')+1.5,.55)),lean:-.05-w*.0015,walk:Math.min(0,t-q('R5')-1.85)*8+Math.PI/2,habit:1,top:'#3a4a6c',veil:'#28344f',skin:'#efc3a0',dir:-1,aL:(()=>{const g=io(pr(t,q('R5')+1.6,.5));return[[lerp(-46,-66,g),lerp(-46,-60,g)],[lerp(-40,-86,g)-w*.12*g,lerp(-12,-36,g)+w*.45*g]]})(),aR:[[46,-46],[30,-20]]});});
};
// ---- 5 fireworks on sale ----
const rocket=(x,y,h,col,c2)=>{LI([[x,y],[x,y-h-60]],'#c9a77c',9,6);B(x-27,y-h-190,54,140,col,6);R(x-24,y-h-150,48,16,0,c2);R(x-24,y-h-108,48,16,0,c2);PO([[x-36,y-h-188],[x+36,y-h-188],[x,y-h-262]],c2);star(x,y-h-76,13,'#fff')};
const bolBG=()=>{c.fillStyle=lg(0,0,0,900,'#1b2c55','#34508a');c.fillRect(0,0,W,WH);B(-20,300,W+40,22,'#8b6a44',0,4);B(-20,560,W+40,22,'#8b6a44',0,4);for(let i=0;i<9;i++){const x=20+i*122;B(x,470-(i%3)*16,84,90+(i%3)*16,['#c4393f','#e2b64a','#3f7fc8','#5b9a6a'][i%4],6,4);star(x+42,516,18,'rgba(255,255,255,.85)')}
  c.fillStyle=lg(0,960,0,WH,'#8a5d3a','#4c3120');c.fillRect(0,960,W,WH);B(-20,930,W+40,40,'#a87447',0)};
const bol=t=>{still('bol',bolBG);rocket(180,935,40,'#c4393f','#ffd873');rocket(290,935,78,'#3f7fc8','#fff');rocket(400,935,24,'#5b9a6a','#ffd873');
  B(500,760,210,172,'#7a3b8f',8);X('BATTERIE',605,812,34,'#fff',800,{a:'center'});star(605,872,34,'#ffd873');for(let i=0;i<5;i++)B(512+i*39,738,30,26,'#5a2a6c',4,3);
  {const d=io(pr(t,q('K4')+.3,1.3)),y=lerp(-150,-86,d);man(900,1075,1.35,{id:3,top:'#2f7d5b',apron:'#e9e2d2',hair:'#6a4a2c',bun:1,dir:-1,aL:[[-58,-66],[-92,y]],aR:[[48,-44],[34,-8]]});at(900-92*1.35,940+y*1.35+111,()=>rocket(0,0,24,'#c4393f','#ffd873'),.85);c.fillStyle=lg(0,960,0,WH,'#8a5d3a','#4c3120');c.fillRect(0,960,W,WH);B(-20,930,W+40,40,'#a87447',0)}
  for(let i=0;i<2;i++)at(62+i*46,932,()=>{B(-19,-110,38,108,'#c4393f',6,4);R(-17,-72,34,26,0,'#f4e3b8');L([[0,-110],[8,-134]],'#d9cba8',5)});
  sv(()=>{shadow(26,10);R(560,262,380,300,20,'#fff')});R(560,262,380,84,20,'#a3212c');R(560,310,380,36,0,'#a3212c');X('Verkauf ab',750,306,44,'#fff',700,{a:'center'});X('29. Dez.',750,452,78,N,800,{a:'center'})};
// ---- question ----
const askBG=()=>{c.fillStyle=lg(0,0,0,WH,'#0a1430','#23376a');c.fillRect(0,0,W,WH);for(let i=0;i<60;i++)O(rnd(i)*W,rnd(i+60)*760,1+rnd(i+9)*2,'rgba(255,255,255,.5)');for(let i=0;i<13;i++){const h=110+rnd(i+3)*170,x=i*88-20;c.fillStyle='#0c1530';c.fillRect(x,1120-h,92,h+220);for(let k=0;k<6;k++)if(rnd(i*7+k)<.5){c.fillStyle='rgba(255,214,130,.16)';c.fillRect(x+16+(k%2)*36,1140-h+Math.floor(k/2)*46,16,22)}}};
const bloom=(x,y,r,col,u)=>{const a=Math.sin(Math.PI*cl(u));for(let i=0;i<18;i++){const g=i/18*TAU,d=r*out(cl(u*1.2));c.strokeStyle=`rgba(${col},${.5*a})`;c.lineWidth=6;c.lineCap='round';c.beginPath();c.moveTo(x+Math.cos(g)*d*.55,y+Math.sin(g)*d*.55+u*u*40);c.lineTo(x+Math.cos(g)*d,y+Math.sin(g)*d+u*u*60);c.stroke()}};
const ask=t=>{still('ask',askBG);[[200,420,150,'255,206,110'],[850,380,170,'130,190,255'],[540,330,140,'255,150,150']].forEach(([x,y,r,col],i)=>bloom(x,y,r,col,((t+i*1.6)/4.8)%1));c.fillStyle='rgba(8,14,34,.45)';c.fillRect(0,0,W,WH);const u=pr(t,q('R6')-.15,.4);
  const card=(x,who,ans,col,ls,p,hot)=>fade(p,()=>{const y=lerp(30,0,p);sv(()=>{shadow(24,8);R(x,410+y,435,380,24,'#fff')});R(x,410+y,435,84,24,'#22314f');R(x,460+y,435,34,0,'#22314f');X(who,x+217,453+y,44,'#fff',700,{a:'center'});R(x+42,518+y,351,120,20,col);X(ans,x+217,580+y,82,'#fff',800,{a:'center'});ls.forEach(([l,q0],i)=>fade(pr(t,q0-.1,.25),()=>X(l,x+217,690+y+i*56,42,N,700,{a:'center'})));if(hot>0){c.strokeStyle=`rgba(255,216,115,${hot})`;c.lineWidth=10;c.beginPath();c.roundRect(x-3,407+y,441,386,26);c.stroke()}});
  if(u<1)fade(1-cl(u*2),()=>{X('Böllerverbot?',520,325,106,'#ffd873',800,{a:'center',sh:14});
    card(70,'Klaus','JA','#1d7d57',[['Verletzte',q('KA','Verletzten')],['Tiere leiden',q('KA','Tiere')]],io(pr(t,q('KA')-.15,.4)),pr(t,q('K6','Ja')-.1,.3));
    card(535,'Rafael','NEIN','#b32a36',[['Einmal im Jahr',q('RA','Einmal')],['darf es knallen',q('RA',"darf's")]],io(pr(t,q('RA'),.4)),pr(t,q('K6','Nein')-.1,.3));
    fade(pr(t,q('K6','entscheidet')-.1,.3),()=>X('Und du?',520,855,76,'#fff',800,{a:'center',sh:12}))});
  if(u>.5)fade(u*2-1,()=>{X('Morgen wieder',540,420,92,'#fff',800,{a:'center',sh:14});X('11 Uhr und 18 Uhr',540,535,92,'#ffd873',800,{a:'center',sh:14,max:940});sv(()=>{shadow(22,8);R(190,650,700,104,52,'#fff')});X('Deine Antwort: JA oder NEIN?',540,703,44,N,700,{a:'center'})});
  ['Quellen: ZDFheute, WDR, n-tv, tagesschau, Spiegel.','Karte: NASA. Stand: 28.12.2026, 16:56 Uhr','Szenen gezeichnet, Stimmen KI-generiert.'].forEach((s,i)=>X(s,540,925+i*44,31,'#c9d6ea',500,{a:'center',max:920}))};
// ---- running order ----
const V=[
 {t:0,n:0,f:t=>zoom(t,0,8,420,560,1.10,()=>emb(t))},
 {t:q('R1')-.2,n:0,f:t=>zoom(t,q('R1'),10,540,500,1.06,()=>pod(t))},
 {t:q('K2')-.2,n:1,f:t=>zoom(t,q('K2'),7,540,820,1.10,()=>lev(t))},
 {t:q('R2')-.2,n:2,f:t=>zoom(t,q('R2'),10,420,640,1.05,()=>tank(t))},
 {t:q('R4')-.2,n:3,f:t=>{const k=lerp(1.8,1,io(pr(t,q('R5')-.3,1.4)))+.05*pr(t,q('R4'),4.5);TT=t;at(240,1090,()=>{c.translate(-240,-1090);pope(t)},k)}},
 {t:q('K4')-.2,n:4,f:t=>zoom(t,q('K4'),5,560,760,1.06,()=>bol(t))},
 {t:q('K4','In')-.2,n:4,f:t=>map('de',t,q('K4','In')-.2,1.8,[51.6,7.5,8.5],[52.15,5.3,3.9],[52.15,5.5],'Niederlande',{hi:'NLD',fill:'rgba(255,170,60,.26)'})},
 {t:q('RA')-.2,n:4,f:ask}];
const LAB=[[0,q('K1','Das')-.1,'Kuba bricht mit den USA',RED],[q('K1','Das')-.1,q('R1')-.25,'Antwort auf den US-Angriff',GRY],
 [q('R1','Schlägt')-.1,q('R1','Gleichzeitig')-.1,'Trump droht mit Vergeltung',RED],[q('R1','Gleichzeitig')-.1,q('K2')-.25,'Kurz zu Gesprächen bereit',GRY],
 [q('K2')+.1,q('K2','Die')-.1,'Leverkusen: zwei Tote',RED],[q('K2','Die')-.1,q('K2','Ursache')-.15,'Suche nach Vermissten',GRY],[q('K2','Ursache')-.15,q('R2')-.25,'Ursache noch unklar',GRY],
 [q('R2','An')-.05,q('R4')-.25,'Tankrabatt endet an Silvester',BLU],
 [q('K4')+.1,q('K4','In')-.25,'Feuerwerk ab morgen im Verkauf',BLU],[q('K4','jetzt')-.1,q('RA')-.25,'Niederlande: Böllerverbot',RED],
 [q('R4','Max')-.1,q('R5')-.1,'Max wohnt jetzt im Vatikan',BLU],[q('R5','Er')-.1,q('K4')-.25,'Er gehört den Ordensschwestern',GRY]];
function labels(t){const l=LAB.find(l=>t>=l[0]&&t<l[1]);if(!l)return;const a=l[0]===0?1:Math.min(pr(t,l[0],.3),1-pr(t,l[1]-.2,.2));fade(a,()=>{c.font=`800 48px ${F}`;let w=c.measureText(l[2]).width,k=Math.min(1,880/w);w*=k;at(540,1130,()=>{sv(()=>{shadow(18,8,'rgba(0,0,0,.4)');R(-w/2-32,-46,w+64,92,10,l[3])});X(l[2],0,2,48*k,'#fff',800,{a:'center'})})})}
// ---- studio ----
const lay=document.createElement('canvas');lay.width=W;lay.height=WH;const main=document.getElementById('cv').getContext('2d');
const room=()=>{c.fillStyle=lg(0,WH-10,0,H,'#0d1524','#1a2942','#0b1220');c.fillRect(0,WH-10,W,H);c.fillStyle='#05080f';c.fillRect(0,WH-8,W,22);c.fillStyle=lg(0,0,W,0,'rgba(77,163,255,.25)','#7cc0ff','rgba(77,163,255,.25)');c.fillRect(0,WH+14,W,5);glow(540,WH+16,620,'rgba(70,140,230,.45)',.55);for(let i=1;i<6;i++){c.fillStyle='rgba(0,0,0,.35)';c.fillRect(i*180,WH+20,3,400)}};
const head=()=>{c.fillStyle=lg(0,0,0,330,'rgba(5,10,24,.78)','rgba(5,10,24,.5)','rgba(5,10,24,0)');c.fillRect(0,0,W,330);c.fillStyle=lg(0,1010,0,WH,'rgba(5,10,24,0)','rgba(5,10,24,.72)','rgba(5,10,24,.88)');c.fillRect(0,1010,W,WH-1010);X(DATA.cfg.date,960,156,33,'#d6e0ee',600,{a:'right'})};
const desk=()=>{sv(()=>{shadow(40,-12,'rgba(0,0,0,.5)');c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.lineTo(W+40,H);c.lineTo(-40,H);c.closePath();c.fillStyle=lg(0,1630,0,H,'#24344f','#121c2e');c.fill()});
  c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.lineTo(W+40,1702);c.quadraticCurveTo(540,1650,-40,1702);c.closePath();c.fillStyle=lg(0,0,W,0,'#8a5f3e','#c08d60','#8a5f3e');c.fill();c.strokeStyle='rgba(255,235,210,.55)';c.lineWidth=3;c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.stroke();
  c.strokeStyle='#5fb0ff';c.lineWidth=5;c.beginPath();c.moveTo(-40,1712);c.quadraticCurveTo(540,1660,W+40,1712);c.stroke();
  for(const[x,y,r]of[[285,1650,-.03],[795,1650,.03]])at(x,y,()=>{c.transform(1,0,-.25,.42,0,0);R(-86,-38,172,62,4,'#f4f6f9');for(let i=0;i<3;i++)R(-68,-24+i*15,110+(i%2)*22,5,2,'#aeb9c8')},1,r);
  // mugs with the channel logo: white for Klaus, blue for Rafael
  for(const[x,y,a1,a2,tx,bar]of[[126,1656,'#f4f6fa','#bcc7d5','#12305f','#1a6fe0'],[634,1648,'#2f7fd6','#1b4f92','#fff','#9fd0ff']])at(x,y,()=>{c.strokeStyle=a2;c.lineWidth=8;c.beginPath();c.arc(-33,-23,15,Math.PI-1.4,Math.PI+1.4);c.stroke();R(-33,-54,66,62,[3,3,13,13],lg(-33,0,33,0,a1,a2));O(0,-54,33,a2,8);O(0,-54,27,'#4a2d1c',5.5);R(-26,-35,3.5,31,1.5,bar);X('News',-19.5,-27,16.5,tx,800);X('für dich',-19.5,-11,11.2,tx,800)},1.45);
  X('Klaus',285,1752,40,'#fff',700,{a:'center'});X('Rafael',795,1752,40,'#fff',700,{a:'center'});R(534,1732,12,40,3,'#4da3ff')};
const CAP=DATA.lines.filter(l=>l.id!=='K0').flatMap(l=>{const o=[];let g=[];l.words.forEach((w,i)=>{g.push(w);const n=l.words[i+1],len=g.map(x=>x[0]).join(' ').length;if(!n||(/[.?!]$/.test(w[0])&&!(/^\d+\.$/.test(w[0])&&n&&!/^[A-ZÄÖÜ]/.test(n[0])))||(/,$/.test(w[0])&&len>22)||len+n[0].length>60){o.push({a:g[0][1],s:g.map(x=>x[0]).join(' ')});g=[]}});o.forEach((x,i)=>x.b=o[i+1]?o[i+1].a:l.end+.12);return o});
function captions(t){const k=CAP.find(x=>t>=x.a-.04&&t<x.b-.04);if(!k)return;let ls=wrap(k.s,46,700,900);if(ls.length===2)for(let m=880;m>380;m-=20){const z=wrap(k.s,46,700,m);if(z.length>2)break;ls=z}const y=1246-(ls.length-1)*27;ls.forEach((l,i)=>X(l,540,y+i*54,46,'#fff',700,{a:'center',sh:10}))}
// acting: [time, smile, brow, frown, wide, turn(-1 left..1 right)], blended between keys
const ACT={klaus:[[0,.25,.35,0,0,0],[q('K1')-.1,0,.2,.8,0,0],[q('R1'),0,.1,.7,0,.8],[q('K2')-.2,0,0,.95,0,0],[q('K2','Die'),0,.3,.8,0,0],[q('R2')-.1,.3,.4,0,0,.8],[q('R2','fallen'),.1,.9,.2,.2,.8],[q('K3')-.1,.6,.9,0,.1,.7],[q('R3'),.9,.4,0,0,.7],[q('K4')-.2,.7,.5,0,0,0],[q('K4','In'),.35,.8,0,.1,0],[q('K4','verboten'),.3,1,0,.4,0],[q('R4'),.4,.5,0,0,.8],[q('R4','Chow'),.7,.9,0,.4,.8],[q('K5')-.1,.8,1,0,.9,.8],[q('R5','Er'),.6,.4,0,0,.8],[q('R5','Haushalt'),1,.6,0,0,.8],[q('RA'),0,.9,.2,.2,.8],[q('KA')-.1,0,.3,.75,0,.8],[q('KA','Ich'),0,.8,.6,.15,.5],[q('RB'),.1,1,.1,.3,.8],[q('K6')-.1,.45,.7,0,0,0],[q('K6','Ja'),.8,.6,0,0,0],[q('R6'),.7,.3,0,0,.7],[q('R6','um'),.9,.5,0,0,0]],
 rafael:[[0,.1,.2,.1,0,0],[q('K1')-.1,0,0,.8,0,-.7],[q('R1')-.2,0,.2,.9,0,0],[q('R1','antworten'),0,.7,.7,.15,0],[q('R1','Gleichzeitig'),0,.6,.3,0,0],[q('K2'),0,0,.9,0,-.8],[q('R2')-.2,.5,.9,0,.2,0],[q('R2','Rund'),.2,.7,.1,.1,0],[q('K3'),.5,.7,0,0,-.8],[q('R3')-.1,1,.6,0,0,-.7],[q('K4'),.5,.3,0,0,-.8],[q('K4','verboten'),.2,1,0,.6,-.8],[q('R4')-.2,.75,.6,0,0,0],[q('R4','Max'),1,.8,0,.2,0],[q('K5'),.9,.4,0,0,-.8],[q('R5')-.1,.8,.7,0,0,-.5],[q('R5','Er'),.6,.5,0,0,0],[q('R5','Haushalt'),1,.6,0,0,0],[q('RA')-.1,.1,.4,.7,.1,-.7],[q('RA','Einmal'),.6,1,0,.2,-.4],[q('KA'),.2,.9,.2,.1,-.8],[q('KA','Ich'),0,1,.2,.5,-.8],[q('RB')-.1,.7,.5,.5,0,-.8],[q('K6'),.5,.5,0,0,-.5],[q('R6')-.1,.85,.6,0,0,0],[q('R6','um'),1,.6,0,0,0]]};
for(const id in ACT)ACT[id]=ACT[id].filter(k=>k[0]<1e8).sort((a,b)=>a[0]-b[0]);
const act=(id,t)=>{const k=ACT[id];let i=k.length-1;while(i&&t<k[i][0])i--;const b=k[i],a=k[Math.max(0,i-1)],p=io(pr(t,b[0],.32));return b.map((v,j)=>lerp(a[j],v,p))};
// slow loudness -> nods and livelier brows on stressed words
const loud=(id,t)=>{const e=DATA.env[id],n=Math.floor(t*30);let s=0,g=0;for(let i=-5;i<=5;i++){const f=6-Math.abs(i-(t*30-n));if(f>0){s+=(e[n+i]||0)*f;g+=f}}return s/g};
function hosts(t){for(const[id,x]of[['klaus',285],['rafael',795]]){const[,smile,brow,frown,wide,turn]=act(id,t),l=loud(id,t),d=id==='klaus'?0:1.7,talk=DATA.lines.some(z=>z.who===id&&t>z.start-.1&&t<z.end+.1);
  host(id,x,1500,.72,t,{sway:t*.75,look:turn*.9,turn,tilt:turn*.035+Math.sin(t*1.15+d)*.018+(talk?Math.sin(t*2.3+d)*l*.05:0),nod:l*13+(talk?0:Math.max(0,Math.sin(t*1.9+d*2))**6*5),quirk:0,face:{smile,brow:brow+l*.35,frown,wide},arm:0})}}
const dots=(n)=>{for(let i=0;i<5;i++){const a=i===n;R(60+i*32+(i>n?30:0),212,a?46:16,10,5,i<=n?'#fff':'rgba(255,255,255,.4)')}};
// channel signature: big over the first scene while Klaus says it, then glides into the header
const brand=t=>{const p=io(pr(t,q('K1')-.32,.55)),k=lerp(2.2,1,p);if(p<1){c.fillStyle=`rgba(7,14,34,${.62*(1-p)})`;c.fillRect(0,0,W,WH)}at(lerp(98,60,p),lerp(600,154,p),()=>{R(0,-26,12,52,3,'#4da3ff');X('News für dich',30,2,50,'#fff',800,p<1?{sh:10*(1-p)}:{})},k)};
function frame(t){c=main;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;still('room0',room);
  let i=V.length-1;while(i&&t<V[i].t)i--;const p=i?io(pr(t,V[i].t,.4)):1,run=(v,a)=>{c=lay.getContext('2d');c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.clearRect(0,0,W,WH);v.f(t);c=main;c.globalAlpha=a;c.drawImage(lay,0,0);c.globalAlpha=1};
  if(p<1)run(V[i-1],1);run(V[i],p);c.fillStyle='#05080f';c.fillRect(0,WH-6,W,6);
  still('head',head);brand(t);dots(V[i].n);labels(t);captions(t);hosts(t);still('desk',desk)}
