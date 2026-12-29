// Bulletin with the 3D globe opening. Full-screen illustrated stories on a studio video wall; both hosts sit in front of it. Calm camera, nothing flashes.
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
  const T0=q('K2','noch')-.2,sw=Math.sin(t*1.7)*10,ps=.5-.5*Math.cos(t*1.7);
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
const palm=(x,y,s)=>at(x,y,()=>{PA(()=>{c.moveTo(-14,0);c.quadraticCurveTo(10,-150,-4,-290);c.lineTo(16,-290);c.quadraticCurveTo(34,-150,18,0)},'#8a6a48');for(const[a,b]of[[-150,-300],[-120,-370],[-30,-410],[70,-400],[150,-340],[150,-270],[-160,-240]])PA(()=>{c.moveTo(4,-292);c.quadraticCurveTo(a*.5,b-50,a,b+20);c.quadraticCurveTo(a*.45,b+6,4,-280)},'#4f8a55',4)},s);
// ---- globe clips (globus/render.mjs), frames are handed over by render.js ----
const GL={kuba:276,de:144},globAt=(n,t,t0)=>n+'/'+String(Math.max(0,Math.min(GL[n]-1,Math.round((t-t0)*60)))).padStart(4,'0');
const glob=(n,t0)=>{const f=t=>{const im=window.GLOB&&GLOB[f.need(t)];if(!im){if(window.CHECK)return;throw Error('globe frame missing '+f.need(t))}c.drawImage(im,0,0,W,WH)};f.need=t=>globAt(n,t,t0);return f};
// ---- 1 Havana: thousands protest ----
const demoBG=()=>{c.fillStyle=lg(0,0,0,900,'#2c5c9a','#8fb6d8','#f3cfa0');c.fillRect(0,0,W,WH);for(const[x,y,s]of[[230,330,1.4],[820,300,1.6]])cloud(x,y,s,.6,'255,246,236');
  const cs=['#d98a6a','#e3bd72','#7fb0a6','#c97f8d','#8aa6c9'];for(let i=0;i<5;i++){const x=-30+i*232,h=390+rnd(i+2)*110;B(x,860-h,232,h,cs[i],0,5);B(x-8,852-h,248,24,'#efe4cf',3,4);for(let r=0;r<3;r++)for(let k=0;k<3;k++){const a=x+26+k*66,b=900-h+r*112;B(a,b,44,74,'#3d566f',3,4);if(r<2)B(a-7,b+74,58,12,'#efe4cf',2,3)}}
  palm(40,960,1.2);palm(1020,965,1.25);c.fillStyle='#7b7f89';c.fillRect(0,860,W,WH);L([[0,860],[W,860]],INK,5)};
const demo=t=>{still('demo',demoBG);const T=['#b5493f','#3f6fa8','#e0b04c','#4f8a6a','#8a5a7c','#d7d9de','#44506a'],S=['#eab891','#b57a52','#8a5636','#d9a075'],H=['#2b211c','#3a2a20','#1d1715'];
  for(let r=0;r<4;r++){const s=.62+r*.2,y=930+r*78,n=9-r;for(let i=0;i<n;i++){const k=r*11+i,x=(i+.5+(r%2)*.4)*(W+80)/n-60+rnd(k+3)*24,u=Math.sin(t*2.1+k*1.9)*7,fl=(k*5)%7<2,up=k%3===0;
    if(fl)at(x+44*s,y-190*s+u*s,()=>{LI([[0,70],[0,-150]],'#c9a77c',7,6);flagCU(3,-150,150,96,t+k)},s);
    man(x,y+Math.abs(u)*.4,s,{id:k+1,top:T[k%7],pants:'#2f3a4d',skin:S[k%4],hair:H[k%3],bun:k%4===1,sad:1,oh:(t*1.4+k*.7)%2<.9&&k%2,aR:fl?[[54,-66],[44,-88+u]]:up?[[56,-112],[52,-150+u*1.6]]:[[46,-46],[40,-12]],aL:[[-46,-46],[-40,-12]]})}}};
// ---- UN security council ----
const unBG=()=>{c.fillStyle=lg(0,0,0,980,'#13294f','#2a4a7c');c.fillRect(0,0,W,WH);for(let i=0;i<10;i++)L([[i*120,230],[i*120,900]],'rgba(255,255,255,.07)',4);B(270,270,540,430,'#3f86c6',10,8);c.strokeStyle='#fff';c.lineWidth=6;const x=540,y=450;for(const r of[130,90,50]){c.beginPath();c.arc(x,y,r,0,TAU);c.stroke()}for(let i=0;i<4;i++){const a=i*Math.PI/4;L([[x-Math.cos(a)*130,y-Math.sin(a)*130],[x+Math.cos(a)*130,y+Math.sin(a)*130]],'#fff',5)}
  for(const d of[-1,1])for(let i=0;i<7;i++){const a=Math.PI/2+d*(.28+i*.27),lx=x+Math.cos(a)*166,ly=y+Math.sin(a)*166;c.save();c.translate(lx,ly);c.rotate(a+d*.7);O(0,0,24,'#fff',9);c.restore()}X('UN-Sicherheitsrat',540,663,42,'#fff',800,{a:'center'});
  c.fillStyle='#22304c';c.fillRect(0,900,W,WH);L([[0,900],[W,900]],INK,5)};
const un=t=>{still('un',unBG);[['CHINA',150,'#2b3342','#1d1715'],['RUSSLAND',410,'#4a5670','#8a6a48'],['KUBA',670,'#6b5344','#2b211c'],['USA',930,'#22345c','#9a948a']].forEach(([n,x,top,hair],i)=>{const sp=i===2,u=Math.sin(t*2.2+i)*8;man(x,1185,1.5,{id:i+2,top,hair,bun:i===3,skin:['#eab891','#f0c3a0','#b57a52','#eab891'][i],sad:1,oh:sp&&Math.sin(t*9)>.1,dir:[.6,.5,0,-.5][i],lean:sp?.02:0,aL:[[-54,-58],[-34,-30+(i===1?u*.5:0)]],aR:sp?[[60,-62],[84,-86+u]]:[[54,-58],[34,-30-(i===0?u*.4:0)]]})});
  PO([[-20,1062],[W+20,1062],[W+20,1100],[-20,1100]],'#a8794f');PO([[-20,1100],[W+20,1100],[W+20,WH],[-20,WH]],'#74492e');[['CHINA',150],['RUSSLAND',410],['KUBA',670],['USA',930]].forEach(([n,x])=>{B(x-104,1012,208,58,'#f4f6fa',6,4);X(n,x,1042,33,N,800,{a:'center'});LI([[x+116,1062],[x+104,1000]],'#5b6678',5,5);CI(x+102,992,9,'#2b3342',12,3)})};
// ---- 2b the cat ----
const cat=(x,y,s,t)=>at(x,y,()=>{const br=Math.sin(t*2.4)*1.5,G='#8d939c',D='#5e656f';c.lineCap='round';c.lineWidth=27;c.strokeStyle=INK;const tl=()=>{c.beginPath();c.moveTo(58,22);c.bezierCurveTo(104,34,104,76,76+Math.sin(t*1.6)*12,104);c.stroke()};tl();c.lineWidth=18;c.strokeStyle=G;tl();
  PA(()=>{c.moveTo(-62,-10);c.bezierCurveTo(-40,-44-br,60,-46-br,76,6);c.bezierCurveTo(82,44,-50,52,-66,26)},G);for(const d of[4,28,50])L([[d,-32+Math.abs(d-20)*.12],[d+6,-10]],D,6);
  at(-62,-38+br*.5,()=>{for(const q of[-1,1])PO([[q*8,-32],[q*34,-62],[q*38,-16]],G);for(const q of[-1,1])P([[q*17,-34],[q*31,-51],[q*33,-24]],'#e0aaa4');CI(0,0,42,G,36);for(const d of[-10,0,10])L([[d,-34],[d*.8,-20]],D,5);const bl=(t*.31)%1<.04;for(const q of[-1,1]){O(q*16,-3,9,'#f1d86a',bl?1.5:10);O(q*16,-3,3.2,INK,bl?1:9)}O(0,14,17,'#eceef1',12);P([[-5,7],[5,7],[0,13]],'#d88a86');L([[0,13],[0,18]],INK,3);for(const q of[-1,1])for(const e of[-3,4])L([[q*14,15],[q*46,14+e*2]],'rgba(255,255,255,.75)',2)},1,Math.sin(t*1.1)*.06)},s);
const resBG=()=>{levBG();c.fillStyle='rgba(8,14,32,.42)';c.fillRect(0,0,W,WH);const cs=['#8b8276','#6d665d','#a1968a'];for(let i=0;i<26;i++)rock(rnd(i+7)*W,1010+rnd(i+31)*170,26+rnd(i+3)*30,cs[i%3],i*4)};
const FF={top:'#1d2a44',pants:'#1d2a44',strip:'#d9e04a',glove:'#23262e'};
const res=t=>{still('res',resBG);lamp(120,1010,1);lamp(970,1010,-1);const u=Math.sin(t*1.5)*3;man(255,1110,1.35,{...FF,id:5,helm:'#f3efe2',dir:1,aL:[[-46,-46],[-40,-10]],aR:[[54,-60],[70,-40+u*2]]});man(560,1190,2.35,{...FF,id:2,helm:'#f0c53a',dir:-.5,aL:[[-62,-52],[-34,-30+u*.4]],aR:[[62,-50],[44,-22+u*.4]]});cat(572,870+u,1.55,t);
  for(const[a,b,x2]of[[-62,-52,-20],[62,-50,30]])at(560,955+u,()=>LI([[a,-52],[x2,-16]],'#1d2a44',19),2.35);for(const x of[-20,30])at(560,955+u,()=>CI(x,-16,13,'#23262e',13,4),2.35)};
// ---- 3 market ----
const pep=(x,y,s,col)=>at(x,y,()=>{PA(()=>{c.moveTo(0,-30);c.bezierCurveTo(-46,-46,-46,20,-22,34);c.quadraticCurveTo(-10,42,0,34);c.quadraticCurveTo(10,42,22,34);c.bezierCurveTo(46,20,46,-46,0,-30)},col,4);L([[-9,-22],[-11,24]],'rgba(0,0,0,.18)',4);L([[-24,-16],[-26,6]],'rgba(255,255,255,.5)',6);LI([[0,-30],[5,-48]],'#3f8a4a',8,5)},s);
const pot=(x,y,s,i)=>at(x,y,()=>{CI(0,0,34,'#c99b5f',25,4);for(const[a,b]of[[-14,-6],[8,6],[16,-8]])O(a,b,3,'#8a6236',2.4)},s,rnd(i)*.8-.4);
const marBG=()=>{c.fillStyle=lg(0,0,0,900,'#dcebf5','#f4ecdc');c.fillRect(0,0,W,WH);for(let i=0;i<9;i++)B(-20+i*124,262,124,96,i%2?'#fff':'#2f8f5b',[0,0,40,40],4);B(-20,232,W+40,34,'#256e47',0,4);c.fillStyle='#b9b2a6';c.fillRect(0,1040,W,WH);
  for(const[x,k]of[[60,0],[560,1]]){B(x,850,460,160,'#a87447',8);for(let i=0;i<4;i++)L([[x+6,882+i*34],[x+454,882+i*34]],'rgba(60,35,15,.45)',4);for(let r=0;r<3;r++)for(let i=0;i<6-r;i++){const a=x+56+r*36+i*70,b=846-r*42;k?pot(a,b,1.05,i+r*9):pep(a,b-6,.95,['#d8392f','#f0b52c','#3f9a4a'][(i+r)%3])}}
  for(const x of[60,560])B(x,1010,460,60,'#7d5230',4,4)};
const mar=t=>{still('mar',marBG);const p=pr(t,q('K3','21')-.05,.5);[['Paprika',290,'Paprika'],['Kartoffeln',790,'Kartoffeln']].forEach(([n,x])=>{at(x,560,()=>{LI([[0,90],[0,200]],'#c9a77c',10,6);sv(()=>{shadow(20,8);R(-205,-150,410,250,18,'#16243c')});B(-205,-150,410,250,'#16243c',18);X(n,0,-94,54,'#fff',800,{a:'center'});if(p>0)fade(p*2,()=>X('+21 %',0,20,118,'#ffd873',800,{a:'center'}));else X('?',0,20,118,'#9fb0c8',800,{a:'center'})},1)});const u=Math.sin(t*1.7)*5,sh=io(pr(t,q('K3','21'),.5))*(1-io(pr(t,q('R3','Kartoffeln?'),.8)));man(540,1200,1.45,{id:2,back:1,noface:1,top:'#c7683a',pants:'#33405a',hair:'#5a3a26',aL:[[-54,-54],[lerp(-52,-66,sh),lerp(-12,-116,sh)+u*.6]],aR:[[48,-46],[50,-8]]});at(540+50*1.45,1200-108*1.45,()=>{B(-30,10,60,64,'#e9dcc0',6,4);L([[-16,10],[0,-6],[16,10]],INK,5)},1.45);
  };
const fieldBG=()=>{c.fillStyle=lg(0,0,0,860,'#e79a4a','#f7d58c','#fbe9bd');c.fillRect(0,0,W,WH);glow(820,400,420,'rgba(255,240,190,.95)',.9);O(820,400,84,'#fff3c4');PO([[0,800],[220,750],[520,790],[820,740],[W,780],[W,900],[0,900]],'#b58a52',4);c.fillStyle=lg(0,840,0,WH,'#b07a45','#7a4d2a');c.fillRect(0,840,W,WH);L([[0,840],[W,840]],INK,5);for(let i=-8;i<=8;i++)L([[540+i*60,844],[540+i*210,WH]],'rgba(70,38,15,.35)',7);
  for(let i=0;i<26;i++){const x=rnd(i)*W,y=890+rnd(i+20)*200;let p=[[x,y]];for(let k=0;k<4;k++)p.push([p[k][0]+rnd(i*5+k)*60-24,p[k][1]+rnd(i*3+k)*26-6]);L(p,'rgba(55,28,10,.6)',4)}
  for(let i=0;i<7;i++){const x=70+i*160,y=910+(i%2)*90;for(const d of[-1,0,1])LI([[x,y],[x+d*20,y-34+Math.abs(d)*10]],'#9a8a4a',6,5)}};
const field=t=>{still('field',fieldBG);const u=Math.sin(t*1.6)*4;man(790,1130,2,{id:3,top:'#4f7a9c',pants:'#3a4a63',apron:'#5a6f55',hair:'#8a6a48',sad:1,dir:-1,lean:-.03,aL:[[-58,-58],[-66,-86+u]],aR:[[50,-46],[44,-8]]});at(790,606+Math.sin(t*1.9+6.3)*3,()=>{CI(0,0,96,'#e2c078',18,5);PA(()=>{c.moveTo(-54,0);c.quadraticCurveTo(-52,-62,0,-62);c.quadraticCurveTo(52,-62,54,0);c.quadraticCurveTo(0,14,-54,0)},'#e2c078');L([[-50,-8],[0,2],[50,-8]],'#a3212c',9)},1,-.03+Math.sin(t*.8+5.1)*.022);pot(652,742+u*2,.72,4);
  sv(()=>{shadow(24,8);R(66,290,520,290,20,'#fff')});R(66,290,14,290,5,'#a3212c');X('Kartoffeln',112,346,46,'#5b6678',700);X('Ernte rund ein',112,420,56,N,800);X('Viertel kleiner',112,488,56,N,800);X('nach Hitze und Dürre',112,546,36,'#a3212c',700);
  sv(()=>{shadow(20,8);R(66,610,430,120,16,'#fff')});X('Paprika',100,648,32,'#5b6678',700);X('Schädlinge in Spanien',100,696,34,N,700)};
// ---- 4 fortune tellers ----
const tentBG=()=>{c.fillStyle=lg(0,0,0,WH,'#2a1c4e','#4a2f72');c.fillRect(0,0,W,WH);for(let i=0;i<12;i++){c.fillStyle=lg(i*92,0,i*92+92,0,'rgba(255,255,255,.08)','rgba(0,0,0,.24)');c.fillRect(i*92,0,92,1000)}for(let i=0;i<22;i++)star(rnd(i)*W,240+rnd(i+40)*640,7+rnd(i+9)*9,'rgba(255,220,140,.55)');c.fillStyle='#2a1a3c';c.fillRect(0,1000,W,WH)};
const ball=(x,y,r,t)=>{PO([[x-r*.72,y+r*1.18],[x+r*.72,y+r*1.18],[x+r*.45,y+r*.8],[x-r*.45,y+r*.8]],'#c89a4a');glow(x,y,r*2,'rgba(170,200,255,.55)',.5+.08*Math.sin(t*1.3));CI(x,y,r,lg(x-r,y-r,x+r,y+r,'#dff0ff','#8fb4e6','#5a6fc0'))};
const shine=(x,y,r)=>{c.strokeStyle='rgba(255,255,255,.75)';c.lineWidth=r*.09;c.lineCap='round';c.beginPath();c.arc(x,y,r*.78,Math.PI*1.08,Math.PI*1.38);c.stroke()};
const tent=t=>{still('tent',tentBG);const u=Math.sin(t*1.3)*7;man(770,1190,1.95,{id:4,top:'#7a3b8f',hair:'#6a4a2c',pony:1,dir:-1,aL:[[-66,-60],[-104,-52+u*.7]],aR:[[44,-52],[-20,-40-u*.6]]});B(-20,1030,W+40,WH,'#8a2f46',0,5);L([[0,1060],[W,1060]],'#e6c987',8);ball(505,905,104,t);for(let i=0;i<3;i++)cloud(505+Math.sin(t*.7+i*2)*34,905+Math.cos(t*.6+i)*26,.5,.5,'255,255,255');shine(505,905,104);
  sv(()=>{shadow(26,10);R(66,270,560,400,22,'#fff')});R(66,270,560,84,22,'#1a5fc4');R(66,320,560,34,0,'#1a5fc4');X('Vorhersagen für 2026',346,313,44,'#fff',700,{a:'center'});const k=io(pr(t,q('R4','fast')-.3,1.1));X(Math.round(2968*k).toLocaleString('de-DE'),346,440,118,N,800,{a:'center'});X('geprüft',346,520,40,'#5b6678',700,{a:'center'});
  fade(pr(t,q('R4','2026')-.1,.4),()=>{X('448 trafen zu, davon waren',346,584,33,N,600,{a:'center'});X('430 ohnehin absehbar',346,628,33,N,700,{a:'center'})})};
const godz=t=>{const w=Math.sin(t*2)*.03;for(let i=0;i<6;i++){const h=90+rnd(i+5)*110;B(-300+i*104,230-h,96,h+80,'#3b4a72',0,4);for(let k=0;k<4;k++)B(-284+i*104+(k%2)*36,248-h+(k>>1)*40,20,22,'#ffd98a',2,2)}
  at(0,190,()=>{PA(()=>{c.moveTo(70,0);c.quadraticCurveTo(190,10,240,60);c.quadraticCurveTo(150,70,40,50)},'#4f8a5c');for(const[x,y]of[[78,-250],[104,-190],[112,-128],[104,-66]])PO([[x-24,y+26],[x+30,y-10],[x+6,y+46]],'#d9e6a8',4);
    PA(()=>{c.moveTo(-84,60);c.bezierCurveTo(-110,-60,-86,-160,-48,-230);c.bezierCurveTo(-120,-236,-134,-262,-118,-292);c.bezierCurveTo(-60,-350,40,-344,62,-290);c.bezierCurveTo(100,-200,120,-60,92,60)},'#5b9a68');PA(()=>{c.moveTo(-60,50);c.bezierCurveTo(-76,-60,-60,-140,-34,-190);c.quadraticCurveTo(26,-120,26,50)},'#cfe0a4',0);
    L([[-114,-262],[-40,-256]],INK,6);for(const x of[-104,-84,-64])P([[x-7,-261],[x+7,-261],[x,-246]],'#fff');CI(-34,-300,13,'#fff',14,4);O(-38,-299,5,INK);LI([[-20,-150],[-86,-140+Math.sin(t*3)*8]],'#5b9a68',24)},1,w)};
const kong=t=>{B(-120,20,240,300,'#6b7a98',0,5);PO([[-86,20],[86,20],[40,-70],[-40,-70]],'#7f8fae');LI([[0,-70],[0,-130]],'#c9d3e4',8);for(let k=0;k<9;k++)B(-90+(k%3)*68,56+Math.floor(k/3)*66,40,36,'#ffd98a',2,3);
  at(10,30,()=>{const D='#4a3a34',u=Math.sin(t*2.4)*10;for(const q of[-1,1])PA(()=>{c.moveTo(q*70,-190);c.bezierCurveTo(q*170,-190+u*q,q*170,-90,q*84,-92+u*q*.5);c.lineTo(q*60,-120)},D);PA(()=>{c.moveTo(-96,30);c.bezierCurveTo(-130,-120,-100,-230,0,-230);c.bezierCurveTo(100,-230,130,-120,96,30)},D);CI(0,-110,62,'#7d6860',54,4);
    CI(0,-250,66,D,68);PA(()=>{c.moveTo(-46,-262);c.bezierCurveTo(-40,-300,-6,-290,0,-276);c.bezierCurveTo(6,-290,40,-300,46,-262);c.bezierCurveTo(60,-190,-60,-190,-46,-262)},'#a08a7e',4);for(const q of[-1,1])O(q*18,-258,7,INK);O(-9,-236,4,INK);O(9,-236,4,INK);L([[-24,-214],[24,-214]],INK,5)})};
const orb=t=>{still('tent',tentBG);B(-20,1080,W+40,WH,'#8a2f46',0,5);const x=540,y=690,r=330,k=io(pr(t,q('R5','kein')-.1,.4));ball(x,y,r,t);sv(()=>{c.beginPath();c.arc(x,y,r-4,0,TAU);c.clip();c.fillStyle=lg(0,y-r,0,y+r,'#ffd9a0','#c98fb8');c.fillRect(x-r,y-r,r*2,r*2);if(k<1)at(x,y+90,()=>godz(t),1);if(k>0)fade(k,()=>{c.fillStyle=lg(0,y-r,0,y+r,'#a8d0f2','#e6d6b8');c.fillRect(x-r,y-r,r*2,r*2);at(x,y+110,()=>kong(t),1.02)})});shine(x,y,r);
  const s=pr(t,q('R5','Godzilla')+.2,.25);if(s>0)at(540,900,()=>{sv(()=>{shadow(18,8);R(-250,-52,500,104,12,'#fff')});c.strokeStyle='#b32a36';c.lineWidth=8;c.strokeRect(-238,-41,476,82);X('NICHT PASSIERT',0,2,50,'#b32a36',800,{a:'center'})},lerp(1.15,1,out(s)),-.05)};
// ---- question ----
const askBG=()=>{c.fillStyle=lg(0,0,0,WH,'#0a1238','#33285f');c.fillRect(0,0,W,WH);for(let i=0;i<110;i++)O(rnd(i)*W,rnd(i+60)*1150,1+rnd(i+9)*2.2,'rgba(255,255,255,.55)');for(const[x,y,z]of[[150,850,14],[930,870,16],[60,300,12],[1010,330,14],[880,1150,12],[180,1130,13]])star(x,y,z,'#ffe3a0')};
const ask=t=>{still('ask',askBG);const u=pr(t,q('R6')-.15,.4);
  const card=(x,who,ans,col,ls,p,hot)=>fade(p,()=>{const y=lerp(30,0,p);sv(()=>{shadow(24,8);R(x,410+y,435,380,24,'#fff')});R(x,410+y,435,84,24,'#22314f');R(x,460+y,435,34,0,'#22314f');X(who,x+217,453+y,44,'#fff',700,{a:'center'});R(x+42,518+y,351,120,20,col);X(ans,x+217,580+y,82,'#fff',800,{a:'center'});ls.forEach(([l,q0],i)=>fade(pr(t,q0-.1,.25),()=>X(l,x+217,690+y+i*56,42,N,700,{a:'center'})));if(hot>0){c.strokeStyle=`rgba(255,216,115,${hot})`;c.lineWidth=10;c.beginPath();c.roundRect(x-3,407+y,441,386,26);c.stroke()}});
  if(u<1)fade(1-cl(u*2),()=>{X('Hafermilch?',520,325,112,'#ffd873',800,{a:'center',sh:14});
    card(70,'Klaus','NEIN','#b32a36',[['In meinen Kaffee',q('K6','meinen')],['nur Kuhmilch!',q('K6','nur')]],io(pr(t,q('K6')-.05,.4)),pr(t,q('K7','Nein')-.1,.3));
    card(535,'Rafael','JA','#1d7d57',[['Schmeckt',q('R5','schmeckt')],['sowieso besser!',q('R5','sowieso')]],io(pr(t,q('R5')-.1,.35)),pr(t,q('K7','Ja')-.1,.3));
    fade(pr(t,q('K7')-.1,.3),()=>X('Und du?',520,855,76,'#fff',800,{a:'center',sh:12}))});
  if(u>.5)fade(u*2-1,()=>{X('Morgen wieder',540,420,92,'#fff',800,{a:'center',sh:14});X('11 Uhr und 18 Uhr',540,535,92,'#ffd873',800,{a:'center',sh:14,max:940});sv(()=>{shadow(22,8);R(190,650,700,104,52,'#fff')});X('Deine Antwort: JA oder NEIN?',540,703,44,N,700,{a:'center'})});
  ['Quellen: tagesschau, Spiegel, n-tv, ZDFheute, Deutschlandfunk.','Stand: 29.12.2026, 18:30 Uhr. Fotos: Archiv und Symbolbilder.','Stimmen KI-generiert.'].forEach((s,i)=>X(s,540,925+i*44,31,'#c9d6ea',500,{a:'center',max:920}))};
// ---- real photos on the video wall: slow move, credit always visible ----
// foto(name, start, seconds, [x,y,zoom] from, to, credit): x,y = focus point 0..1 in the picture
const foto=(n,t0,d,a,b,cr,over)=>t=>{const im=IMG[n],p=io(pr(t,t0,d))*.5+pr(t,t0,d)*.5,z=Math.max(W/im.width,WH/im.height)*lerp(a[2],b[2],p),w=im.width*z,h=im.height*z,x=Math.min(0,Math.max(W-w,W/2-lerp(a[0],b[0],p)*w)),y=Math.min(0,Math.max(WH-h,WH/2-lerp(a[1],b[1],p)*h));
  c.imageSmoothingQuality='high';c.drawImage(im,x,y,w,h);if(over)over(t);c.font=`600 25px ${F}`;const m=c.measureText(cr).width;R(50,1034,m+32,42,8,'rgba(6,12,28,.72)');X(cr,66,1056,25,'#fff',600)};
const karte=(t0,t1,y,h,f)=>t=>fade(Math.min(pr(t,t0,.3),1-pr(t,t1-.3,.25)),()=>{sv(()=>{shadow(26,10);R(60,y,860,h,22,'#fff')});R(60,y,14,h,7,'#1a5fc4');f(t)});
const tote=karte(q('K2','vier')-.1,q('K2','Ermittelt')-.1,742,250,()=>{X('Hauseinsturz in Leverkusen',110,794,42,'#5b6678',700);X('4 Tote',110,874,82,N,800);X('4 Vermisste',480,874,70,N,800);X('Stand: 18:30 Uhr',110,950,36,'#5b6678',600)});
const verd=karte(q('K2','Ob')-.15,q('R2')-.2,810,180,()=>{X('Ermittlungen gegen Bewohner (56)',110,866,46,N,800,{max:780});X('Es gilt die Unschuldsvermutung.',110,934,42,'#a3212c',700)});
const preis=t=>fade(pr(t,q('K3','17')-.1,.3),()=>{sv(()=>{shadow(26,10);R(60,282,590,330,22,'#16243c')});X('Tanken ab 1. Januar',355,338,44,'#fff',700,{a:'center'});X('+17 Cent',355,436,112,'#ffd873',800,{a:'center'});X('pro Liter, nur durch die Steuer',355,512,32,'#d6e0ee',600,{a:'center'});fade(pr(t,q('K3','30')-.15,.3),()=>X('Branche: bis zu +30 Cent',355,568,38,'#ff9d8a',800,{a:'center'}))});
const selten=t=>fade(Math.min(pr(t,q('R4','höchstens')-.15,.3),1-pr(t,q('K5')-.4,.25)),()=>{const k=io(pr(t,q('R4','höchstens')-.05,.9));sv(()=>{shadow(26,10);R(420,800,540,230,22,'#fff')});R(420,800,14,230,7,'#1a5fc4');X('In freier Natur höchstens',460,852,36,'#5b6678',700,{max:480});X(Math.round(1400*k).toLocaleString('de-DE')+' Tiere',460,940,84,N,800,{max:480})});
const cafe=karte(q('K5','kostet')-.1,q('R5')-.1,762,230,()=>{X('Café „au contraire“, Freiburg',110,818,42,'#5b6678',700);X('Kuhmilch: +30 Cent',110,904,78,N,800)});
const VG=(t,n,k)=>{const f=glob(k,t);return{t,n,f,need:f.need}},ph=(n,t0,t1,a,b,cr,over)=>({t:t0,f:foto(n,t0,t1-t0+.4,a,b,cr,over)});
const un0=q('K1','den')-.1,gu0=q('K1','Generalsekretär')-.2,ca0=q('R1')-.2,de0=q('K2')-.25,le0=de0+2,fw0=q('K2','Ermittelt')-.2,ta0=q('R2')-.2,ta1=q('K3')-.2,hi0=q('K4','Im')-.3,hi1=q('R4')-.15,ka0=q('K5')-.2,as0=q('R5')-.2;
const V=[VG(0,0,'kuba'),
 {n:0,...ph('un',un0,gu0,[.5,.5,1.02],[.5,.5,1.1],'Archivbild · Foto: MusikAnimal, CC BY-SA 4.0')},
 {n:0,...ph('guterres',gu0,ca0,[.72,.4,1.0],[.76,.34,1.1],'Archivbild · Foto: Xuthoria, CC BY-SA 4.0')},
 {n:0,...ph('capi',ca0,de0,[.5,.4,1.0],[.5,.4,1.12],'Archivbild · Foto: Prayitno / Flickr, CC BY 2.0')},
 VG(de0,1,'de'),
 {n:1,...ph('lev1',le0,fw0,[.3,.6,1.0],[.6,.6,1.1],'Archivbild Leverkusen · Foto: BAW, CC BY 2.0',tote)},
 {n:1,...ph('fw',fw0,ta0,[.62,.5,1.0],[.74,.5,1.08],'Symbolbild · Foto: Thomas Kohler, CC BY 2.0',verd)},
 {n:2,...ph('tank2',ta0,ta1,[.62,.5,1.0],[.58,.5,1.1],'Symbolbild · Foto: futureatlas.com, CC BY 2.0')},
 {n:2,...ph('tank1',ta1,hi0,[.36,.5,1.0],[.24,.55,1.08],'Symbolbild · Foto: Opposition 24, CC BY 2.0',preis)},
 {n:3,...ph('hirsch2',hi0,hi1,[.62,.5,1.0],[.73,.45,1.3],'Archivbild Prinz-Alfred-Hirsche · Foto: larsjuh, CC BY 2.0')},
 {n:3,...ph('hirsch1',hi1,ka0,[.55,.5,1.0],[.56,.5,1.04],'Archivbild · Foto: Tasshu Rikimara, CC BY 2.0',selten)},
 {n:4,...ph('kaffee2',ka0,as0,[.5,.5,1.12],[.54,.45,1.0],'Symbolbild · Foto: coffee_ruthi, CC BY-SA 2.0',cafe)},
 {t:as0,n:4,f:t=>ask(t)}];
window.globNeed=t=>{let i=V.length-1;while(i&&t<V[i].t)i--;return[V[i],...(i&&t<V[i].t+.45?[V[i-1]]:[])].filter(v=>v.need).map(v=>v.need(t))};
const LAB=[[q('K1')-.1,gu0-.02,'UN streiten über Angriff auf Kuba',RED],[gu0+.1,ca0-.02,'Guterres: Verstoß gegen Völkerrecht',RED],[ca0+.1,de0-.02,'18 US-Senatoren gegen Trump',GRY],
 [de0+.15,fw0-.02,'Leverkusen: Suche geht weiter',RED],[fw0+.1,ta0-.05,'Leverkusen: Polizei ermittelt',GRY],[ta0+.15,hi0-.05,'Tanken wird teurer',BLU],[hi0+.15,ka0-.05,'Seltenster Hirsch der Welt: Baby in Köln',BLU],[ka0+.15,as0-.02,'Kuhmilch teurer als Hafermilch',BLU]];
function labels(t){const l=LAB.find(l=>t>=l[0]&&t<l[1]);if(!l)return;const a=l[0]===0?1:Math.min(pr(t,l[0],.3),1-pr(t,l[1]-.2,.2));fade(a,()=>{c.font=`800 48px ${F}`;let w=c.measureText(l[2]).width,k=Math.min(1,880/w);w*=k;at(540,1130,()=>{sv(()=>{shadow(18,8,'rgba(0,0,0,.4)');R(-w/2-32,-46,w+64,92,10,l[3])});X(l[2],0,2,48*k,'#fff',800,{a:'center'})})})}
// ---- studio ----
const lay=document.createElement('canvas');lay.width=W;lay.height=WH;const main=document.getElementById('cv').getContext('2d');
const room=()=>{c.fillStyle=lg(0,WH-10,0,H,'#0d1524','#1a2942','#0b1220');c.fillRect(0,WH-10,W,H);c.fillStyle='#05080f';c.fillRect(0,WH-8,W,22);c.fillStyle=lg(0,0,W,0,'rgba(77,163,255,.25)','#7cc0ff','rgba(77,163,255,.25)');c.fillRect(0,WH+14,W,5);glow(540,WH+16,620,'rgba(70,140,230,.45)',.55);for(let i=1;i<6;i++){c.fillStyle='rgba(0,0,0,.35)';c.fillRect(i*180,WH+20,3,400)}};
const head=()=>{c.fillStyle=lg(0,0,0,330,'rgba(5,10,24,.78)','rgba(5,10,24,.5)','rgba(5,10,24,0)');c.fillRect(0,0,W,330);c.fillStyle=lg(0,1010,0,WH,'rgba(5,10,24,0)','rgba(5,10,24,.72)','rgba(5,10,24,.88)');c.fillRect(0,1010,W,WH-1010);};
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
const ACT={klaus:[[0,.25,.35,0,0,0],[q('K1')-.1,0,.3,.75,0,0],[q('K1','Das'),0,.5,.8,0,0],[q('R1'),0,.1,.7,0,.8],[q('K2')-.2,0,0,.95,0,0],[q('K2','Ob'),0,.4,.75,0,0],[q('R2')-.1,.1,.4,.3,0,.8],[q('K3')-.1,.05,.6,.4,0,0],[q('K3','30'),0,1,.4,.4,.2],[q('R3'),.4,.5,0,0,.8],[q('K4')-.1,.7,.6,0,0,0],[q('K4','Die'),.9,.6,0,0,0],[q('R4'),.7,.5,0,0,.8],[q('K5')-.1,.4,.9,0,.1,.3],[q('R5'),0,1,.5,.6,.8],[q('K6')-.05,.1,1,.6,.6,.8],[q('K6','In'),.6,.7,.2,0,.3],[q('K7')-.1,.5,.7,0,0,0],[q('K7','Ja'),.8,.6,0,0,0],[q('R6'),.7,.3,0,0,.7],[q('R6','um'),.9,.5,0,0,0]],
 rafael:[[0,.1,.2,.1,0,0],[q('K1')-.1,0,0,.8,0,-.7],[q('R1')-.2,0,.3,.8,0,0],[q('R1','keine'),0,.6,.6,0,0],[q('K2')-.1,0,0,.9,0,-.8],[q('R2')-.15,0,.5,.4,0,0],[q('K3'),0,.5,.4,0,-.8],[q('R3')-.1,0,1,.3,.8,-.6],[q('R3','Dann'),.5,.8,0,0,0],[q('K4'),.4,.6,0,0,-.8],[q('K4','Baby'),.8,.8,0,.2,-.8],[q('R4')-.1,1,.9,0,.3,0],[q('R4','höchstens'),.3,.8,.2,.1,0],[q('K5'),.4,.7,0,0,-.8],[q('R5')-.1,1,.7,0,0,-.2],[q('K6'),.6,.8,0,.1,-.8],[q('K7'),.6,.5,0,0,-.5],[q('R6')-.1,.85,.6,0,0,0],[q('R6','um'),1,.6,0,0,0]]};
for(const id in ACT)ACT[id]=ACT[id].filter(k=>k[0]<1e8).sort((a,b)=>a[0]-b[0]);
const act=(id,t)=>{const k=ACT[id];let i=k.length-1;while(i&&t<k[i][0])i--;const b=k[i],a=k[Math.max(0,i-1)],p=io(pr(t,b[0],.32));return b.map((v,j)=>lerp(a[j],v,p))};
// slow loudness -> nods and livelier brows on stressed words
const loud=(id,t)=>{const e=DATA.env[id],n=Math.floor(t*30);let s=0,g=0;for(let i=-5;i<=5;i++){const f=6-Math.abs(i-(t*30-n));if(f>0){s+=(e[n+i]||0)*f;g+=f}}return s/g};
function hosts(t){for(const[id,x]of[['klaus',285],['rafael',795]]){const[,smile,brow,frown,wide,turn]=act(id,t),l=loud(id,t),d=id==='klaus'?0:1.7,talk=DATA.lines.some(z=>z.who===id&&t>z.start-.1&&t<z.end+.1);
  host(id,x,1500,.72,t,{sway:t*.75,look:turn*.9,turn,tilt:turn*.035+Math.sin(t*1.15+d)*.018+(talk?Math.sin(t*2.3+d)*l*.05:0),nod:l*13+(talk?0:Math.max(0,Math.sin(t*1.9+d*2))**6*5),quirk:0,face:{smile,brow:brow+l*.35,frown,wide},arm:0})}}
const dots=(n)=>{for(let i=0;i<5;i++){const a=i===n;R(60+i*32+(i>n?30:0),212,a?46:16,10,5,i<=n?'#fff':'rgba(255,255,255,.4)')}};
// channel signature over the spinning globe: wordmark and date, both glide into the header
const brand=t=>{const p=io(pr(t,q('K1')-.1,.6)),k=lerp(2.2,1,p);if(p<1){c.fillStyle=lg(0,0,0,640,`rgba(7,14,34,${.7*(1-p)})`,`rgba(7,14,34,${.45*(1-p)})`,'rgba(7,14,34,0)');c.fillRect(0,0,W,640)}
  at(lerp(142,60,p),lerp(300,154,p),()=>{R(0,-26,12,52,3,'#4da3ff');X('News für dich',30,2,50,'#fff',800,p<1?{sh:10*(1-p)}:{})},k);
  const D=DATA.cfg.date,s=lerp(2.05,1,p);c.font=`${p<.5?800:600} 33px ${F}`;const w=c.measureText(D).width;at(lerp(540+w*2.05/2,960,p),lerp(432,156,p),()=>{if(p<1)R(-w-20,-29,w+40,58,8,`rgba(163,33,44,${1-p})`);X(D,0,0,33,p<.5?'#fff':'#d6e0ee',p<.5?800:600,{a:'right'})},s)};
function frame(t){c=main;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;still('room0',room);
  let i=V.length-1;while(i&&t<V[i].t)i--;const p=i?io(pr(t,V[i].t,.4)):1,run=(v,a)=>{c=lay.getContext('2d');c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.clearRect(0,0,W,WH);v.f(t);c=main;c.globalAlpha=a;c.drawImage(lay,0,0);c.globalAlpha=1};
  if(p<1)run(V[i-1],1);run(V[i],p);c.fillStyle='#05080f';c.fillRect(0,WH-6,W,6);
  still('head',head);brand(t);fade(pr(t,q('K1')+.3,.3),()=>dots(V[i].n));labels(t);captions(t);hosts(t);still('desk',desk)}
