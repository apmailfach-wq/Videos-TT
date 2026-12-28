// Full-screen illustrated stories on a studio video wall; both hosts sit in front of it. Calm camera, nothing flashes.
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
const man=(x,y,s,o={})=>at(x,y,()=>{const k=o.skin||'#eab891',top=o.top||'#3d5a80',pn=o.pants||'#2f3a4d',ln=o.lean||0;
  if(o.skirt){LI([[-14,-60],[-14,-10]],k,14);LI([[14,-60],[14,-10]],k,14);PO([[-34,-130],[34,-130],[46,-50],[-46,-50]],pn)}else{LI([[-15,-112],[-19,-10]],pn,24);LI([[15,-112],[19,-10]],pn,24)}
  B(-36,-12,28,15,'#1b212c',7,4);B(9,-12,28,15,'#1b212c',7,4);
  at(0,-100,()=>{const arm=(a,b)=>{if(!a)return;LI([[b*32,-84],...a],o.sleeve||top,19);const h=a[a.length-1];CI(h[0],h[1],12,o.glove||k,12,4)};
    if(o.back)arm(o.aL,-1);
    B(-36,-110,72,o.long?150:112,top,[24,24,8,8]);if(o.apron){B(-26,-70,52,112,o.apron,8,4)}if(o.strip){c.fillStyle=o.strip;c.fillRect(-33,-52,66,9);c.fillRect(-33,-26,66,9)}
    R(-10,-122,20,18,0,k);CI(0,-146,30,k,33);
    if(!o.noface){for(const q of[-1,1])O(q*10+(o.dir||0)*7,-148,3.6,INK,o.sleep?1.4:4.4);c.strokeStyle=INK;c.lineWidth=3.5;c.beginPath();const dx=(o.dir||0)*7;if(o.oh){O(dx,-130,6,'#7a2b2b',8)}else{c.moveTo(-8+dx,-132);c.quadraticCurveTo(dx,o.helm?-134:-127,8+dx,-132);c.stroke()}}
    if(o.helm){PA(()=>{c.moveTo(-42,-150);c.bezierCurveTo(-40,-196,40,-196,42,-150)},o.helm);B(-46,-155,92,10,o.helm,5,4)}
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
const zoom=(t,t0,d,cx,cy,z,f)=>{const k=1+(z-1)*io(pr(t,t0,d));at(cx,cy,()=>{c.translate(-cx,-cy);f()},k)};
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
  const T0=q('K1');const FF={top:'#1d2a44',pants:'#1d2a44',strip:'#d9e04a',glove:'#23262e'},sw=Math.sin(t*1.1)*5;
  man(470,880,.62,{...FF,helm:'#f3efe2',lean:.12,aR:[[62,-52],[88,-36+sw]],aL:[[-58,-50],[-40,-22]]});man(556,846,.62,{...FF,helm:'#f0c53a',aL:[[-58,-46],[-78,-30+sw]],aR:[[58,-46],[78,-34-sw]]});man(640,874,.62,{...FF,helm:'#f3efe2',lean:-.08,aL:[[-58,-52],[-80,-40-sw]],aR:[[52,-50],[40,-24]]});rock(520,842+sw*.5,15,'#b1a698',7);
  // THW lorry, fire engine
  at(150,1075,()=>{B(-150,-190,250,150,'#1f4fae',8);X('THW',-120,-118,58,'#fff',800);B(100,-160,120,120,'#2459bd',[8,26,6,6]);B(124,-146,74,56,'#a9cdec',6);R(-150,-62,370,14,0,'#e8edf4');B(-160,-46,390,20,'#2b3342',4);for(const x of[-90,-20,160]){CI(x,-16,32,'#1a1f29');O(x,-16,14,'#8f99a8')}blue(150,-164,t,0)});
  at(965,1085,()=>{B(-100,-215,320,172,'#c4242f',8);B(-210,-180,114,136,'#cf2c37',[28,8,6,6]);B(-194,-162,72,60,'#a9cdec',6);R(-100,-104,320,18,0,'#f4f4ee');X('FEUERWEHR',-84,-160,29,'#fff',800);B(-216,-50,440,20,'#2b3342',4);for(const x of[-150,60,130]){CI(x,-16,33,'#1a1f29');O(x,-16,14,'#8f99a8')}blue(-150,-184,t,2)});
  man(450,1100,.8,{...FF,helm:'#f0c53a',dir:1,aR:[[56,-60],[86,-96+sw]],aL:[[-46,-46],[-42,-10]]});man(640,1112,.8,{top:'#1f4fae',pants:'#1f4fae',strip:'#e8edf4',helm:'#f3efe2',dir:-1,aL:[[-56,-56],[-70,-22]],aR:[[46,-46],[42,-10]]})};
// ---- 2 Havanna ----
const havBG=()=>{c.fillStyle=lg(0,0,0,760,'#26406f','#6f86a8','#e0b48c');c.fillRect(0,0,W,WH);for(const[x,y,s]of[[200,300,1.4],[820,250,1.7],[560,420,1.2]])cloud(x,y,s,.28);
  c.fillStyle='#4d5d78';c.beginPath();c.moveTo(0,700);c.quadraticCurveTo(300,620,620,690);c.quadraticCurveTo(850,640,W,690);c.lineTo(W,800);c.lineTo(0,800);c.fill();
  const cs=['#d8b98f','#c98f77','#b9c4b0','#d9cbb0','#a9b6c6'];for(let i=0;i<13;i++){const x=-20+i*62,h=95+rnd(i+3)*95;B(x,775-h,60,h,cs[i%5],2,4);for(let a=0;a<2;a++)for(let b=0;b<Math.floor(h/44);b++)R(x+12+a*24,775-h+14+b*42,13,24,2,'#3c4a60')}
  B(352,600,136,60,'#e8dfcb',2);for(let i=0;i<6;i++)L([[364+i*22,606],[364+i*22,656]],'#a79e8b',6);PA(()=>{c.moveTo(368,600);c.bezierCurveTo(370,500,470,500,472,600)},'#cdbf9f');B(408,496,24,30,'#e8dfcb',2,4);LI([[420,496],[420,470]],'#cdbf9f',4,5);
  c.fillStyle=lg(0,770,0,WH,'#2f5f80','#14304a');c.fillRect(0,772,W,WH);L([[0,773],[W,773]],INK,5);
  // quay + shipyard
  PO([[560,850],[W+20,850],[W+20,1010],[520,1010]],'#7c8492');PO([[520,1010],[W+20,1010],[W+20,1075],[540,1075]],'#565e6c');
  B(760,640,340,212,'#9aa6b5',4);PO([[745,640],[930,560],[1115,640]],'#6f7b8c');B(800,712,110,140,'#4a5566',4);for(let i=0;i<5;i++)L([[803,730+i*24],[907,730+i*24]],'#38424f',4);B(950,712,56,48,'#26344d',3);B(1030,712,56,48,'#26344d',3);
  LI([[640,850],[640,520]],'#c9a23a',14);LI([[700,850],[700,520]],'#c9a23a',14);for(let i=0;i<5;i++)L([[642,840-i*66],[698,780-i*66]],INK,5);LI([[470,520],[790,520]],'#c9a23a',16);LI([[670,440],[670,520]],'#c9a23a',12);LI([[670,446],[490,516]],'#c9a23a',4,5);LI([[670,446],[780,516]],'#c9a23a',4,5);LI([[520,528],[520,650]],'#3b4452',2,3)};
const hav=t=>{still('hav',havBG);for(let i=0;i<9;i++){const u=(t*.045+i/9)%1;cloud(955+Math.sin(i*2.3+t*.15)*24-u*170,590-u*520,.8+u*2.1,.42*Math.sin(Math.min(1,u*1.25)*Math.PI),'62,66,78')}
  at(270,960+Math.sin(t*.9)*5,()=>{PO([[-250,-60],[230,-60],[190,30],[-215,30]],'#8895a6');B(-110,-140,190,80,'#a9b5c4',4);B(-60,-196,96,56,'#b9c4d1',4);LI([[-10,-196],[-10,-290]],'#6d7889',6,6);LI([[-44,-262],[24,-262]],'#6d7889',4,5);for(let i=0;i<5;i++)O(-85+i*34,-104,9,'#26344d');LI([[110,-78],[180,-96]],'#6d7889',9,6);B(92,-88,44,28,'#8895a6',5)});
  for(let i=0;i<16;i++){const x=(rnd(i)*1200+t*10*(.5+rnd(i+5)))%1180-50,y=1030+rnd(i+30)*230;c.strokeStyle='rgba(210,230,245,.28)';c.lineWidth=5;c.lineCap='round';c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x+28,y-9,x+58,y);c.stroke()}
  // Cuban flag
  LI([[70,1010],[70,300]],'#d7dbe2',9);const w=x=>Math.sin(t*1.8+x*.018)*7*(x/210);const strip=(y0,y1,col)=>{c.beginPath();for(let x=0;x<=210;x+=15)c.lineTo(76+x,y0+w(x));for(let x=210;x>=0;x-=15)c.lineTo(76+x,y1+w(x));c.closePath();c.fillStyle=col;c.fill()};
  for(let i=0;i<5;i++)strip(310+i*26,337+i*26,i%2?'#fff':'#1b4a9c');P([[76,310],[178,375+w(100)],[76,440]],'#c4242f');at(108,375,()=>P([...Array(10)].map((_,i)=>{const a=-Math.PI/2+i*Math.PI/5,r=i%2?8:20;return[Math.cos(a)*r,Math.sin(a)*r]}),'#fff'));c.strokeStyle=INK;c.lineWidth=4;c.beginPath();c.moveTo(76,310);for(let x=0;x<=210;x+=15)c.lineTo(76+x,310+w(x));for(let x=210;x>=0;x-=15)c.lineTo(76+x,440+w(x));c.closePath();c.stroke()};
// ---- 3 Café ----
const cafeBG=()=>{c.fillStyle=lg(0,0,0,900,'#e9d6b8','#d8bd97');c.fillRect(0,0,W,WH);c.fillStyle='#4f6d63';c.fillRect(0,690,W,250);L([[0,690],[W,690]],INK,5);for(let i=0;i<12;i++)L([[i*96+20,696],[i*96+20,936]],'rgba(20,30,40,.25)',4);
  c.fillStyle=lg(0,935,0,WH,'#a9774c','#6e4a2e');c.fillRect(0,935,W,WH);L([[0,937],[W,937]],INK,5);for(let i=0;i<8;i++)L([[540+(i-3.5)*130,940],[540+(i-3.5)*340,WH]],'rgba(40,20,10,.22)',4);
  for(const x of[540]){L([[x,0],[x,150]],INK,5);PA(()=>{c.moveTo(x-52,205);c.quadraticCurveTo(x-46,150,x,148);c.quadraticCurveTo(x+46,150,x+52,205)},'#c4693a');O(x,208,22,'#fff3c4',11);glow(x,220,220,'rgba(255,220,140,.5)',.55)}
  // counter
  B(690,700,470,240,'#7a4f31',6);B(670,676,500,34,'#c79a6b',6);for(let i=0;i<4;i++)B(712+i*100,734,76,170,'#8b5c3a',5,4);
  B(780,520,210,156,'#b9c2cd',12);B(800,540,170,36,'#3b4452',6);for(const x of[830,885,940]){CI(x,604,13,'#8a95a4',13,4)}B(812,640,40,34,'#fff',[2,2,12,12],4);B(886,640,40,34,'#fff',[2,2,12,12],4);
  // table
  CI(170,1010,150,'#c79a6b',34);LI([[170,1040],[170,1180]],'#4b3a2c',14);LI([[110,1190],[230,1190]],'#4b3a2c',12);B(130,966,46,40,'#fff',[2,2,14,14],4);c.strokeStyle=INK;c.lineWidth=5;c.beginPath();c.arc(182,984,11,-1.4,1.4);c.stroke()};
const board=(t,a,o,n,sub,pp)=>{sv(()=>{shadow(24,10);B(150,262,780,338,'#8b5c3a',14)});R(172,284,736,294,6,'#23332e');X(a,540,338,50,'#e8efe6',700,{a:'center'});X(o,316,450,68,'#9fb0a7',600,{a:'center'});const w=150;L([[316-w/1.25,452],[316-w/1.25+w*1.6,452]],'#d8645f',7);L([[462,452],[520,452]],'#e8efe6',7);L([[502,434],[520,452],[502,470]],'#e8efe6',7);
  fade(pp,()=>X(n,712,450,96,'#ffd873',800,{a:'center',max:340}));X(sub,540,540,36,'#c3d0c8',500,{a:'center'})};
const cafe=t=>{still('cafe',cafeBG);const m=pr(t,q('R2')-.1,.5);if(m<1)fade(1-m*2,()=>board(t,'Mindestlohn','13,90 €','14,60 €','brutto pro Stunde, ab 1. Januar',pr(t,q('K2','Mindestlohn'),.4)));if(m>.5)fade(m*2-1,()=>board(t,'Minijob-Grenze','603 €','633 €','pro Monat, ab 1. Januar',pr(t,q('K3','633')-.15,.4)));
  const s=Math.sin(t*1.3)*4;man(500,1140,1.42,{top:'#f4f1ea',apron:'#2f5d50',pants:'#2b3342',hair:'#6b3d24',pony:1,dir:-.4,aR:[[66,-58],[84,-112+s*.5]],aL:[[-54,-48],[-46,-8]]});at(500+84*1.42,1140-100*1.42-124*1.42+s*.7,()=>{B(-86,-8,172,14,'#8895a6',7);B(-54,-46,38,36,'#fff',[2,2,12,12],4);B(16,-66,34,56,'#d99a3b',5,4);R(18,-64,30,14,4,'#fff')});
  man(170,1150,1.2,{top:'#a34b3c',pants:'#33415a',hair:'#8a8f99',dir:.8,aR:[[50,-46],[30,-14]]});LI([[170,1040],[170,1190]],'#4b3a2c',14);LI([[110,1200],[230,1200]],'#4b3a2c',12);CI(170,1010,150,'#c79a6b',34);B(210,966,46,40,'#fff',[2,2,14,14],4)};
// ---- 4 Darts ----
const NUM=[20,1,18,4,13,6,10,15,2,17,3,19,7,16,8,11,14,9,12,5],DX=540,DY=690,DR=258;
const dartBG=()=>{c.fillStyle=lg(0,0,0,WH,'#1a1440','#3a1f5c','#140f2c');c.fillRect(0,0,W,WH);for(const[x,a]of[[120,.22],[400,.06],[680,-.06],[960,-.22]])at(x,60,()=>{B(-26,-30,52,46,'#2a3144',8);P([[-20,16],[20,16],[150,1200],[-150,1200]],lg(0,16,0,1100,'rgba(190,190,255,.26)','rgba(190,190,255,0)'))},1,a);
  O(DX,DY,DR*1.42,'#0c0f18');c.strokeStyle='#c4242f';c.lineWidth=16;c.beginPath();c.arc(DX,DY,DR*1.38,0,TAU);c.stroke();O(DX,DY,DR*1.22,'#11151f');
  const seg=(r0,r1,cs)=>{for(let i=0;i<20;i++){const a=(i-.5)*TAU/20-Math.PI/2;c.beginPath();c.arc(DX,DY,r1,a,a+TAU/20);c.arc(DX,DY,r0,a+TAU/20,a,true);c.closePath();c.fillStyle=cs[i%2];c.fill();c.strokeStyle='#aeb6c2';c.lineWidth=2;c.stroke()}};
  seg(0,DR,['#181b22','#efe3c6']);seg(DR*.95,DR*1,['#c4242f','#1f8a55']);seg(DR*.585,DR*.635,['#c4242f','#1f8a55']);O(DX,DY,28,'#1f8a55');O(DX,DY,12,'#c4242f');NUM.forEach((n,i)=>{const a=i*TAU/20-Math.PI/2;X(''+n,DX+Math.cos(a)*DR*1.11,DY+Math.sin(a)*DR*1.11+2,38,'#fff',700,{a:'center'})})};
const dpos=(n,r,j=0)=>{const a=NUM.indexOf(n)*TAU/20-Math.PI/2+j;return[DX+Math.cos(a)*DR*r,DY+Math.sin(a)*DR*r]};
const dart=(x,y,p)=>{if(p<=0)return;const k=out(p),d=1-k;at(x+d*60,y+d*620,()=>{L([[0,0],[14,34]],'#dfe5ed',5);LI([[14,34],[36,86]],'#c9a23a',10,6);LI([[36,86],[50,120]],'#20283a',5,5);PO([[46,108],[74,130],[84,172],[60,152]],'#f0c53a',4);PO([[46,108],[36,142],[56,180],[62,150]],'#c4242f',4)},1+d*.9)};
const darts=t=>{still('dart',dartBG);const D=[[dpos(20,.61,.03),q('R3','wirft')],[dpos(19,.61),q('R3','Darts-WM')],[dpos(12,.975),q('R3','Neun-Darter')]];D.forEach(([p,a])=>dart(p[0],p[1],pr(t,a-.1,.4)));
  let r=141;[[81,0],[24,1],[0,2]].forEach(([v,i])=>{if(t>D[i][1]+.35)r=v});sv(()=>{shadow(20,8);B(60,262,230,126,'#0c1322',12)});X('Rest',175,294,32,'#9fb2cc',600,{a:'center'});X(''+r,175,348,64,r?'#fff':'#5fe0a0',800,{a:'center'});
  fade(pr(t,D[2][1]+.55,.5),()=>{sv(()=>{shadow(20,8);B(790,262,230,126,'#0c1322',12)});X('Darts',905,294,32,'#9fb2cc',600,{a:'center'});X('9 von 9',905,348,52,'#ffd873',800,{a:'center'})});
  const jy=t>D[2][1]+.4?out(pr(t,D[2][1]+.4,.6)):0;for(let i=0;i<15;i++){const x=-10+i*80,y=1330-rnd(i)*36-(i%3===1?jy*(26+Math.sin(t*2+i)*8):0);man(x,y+60,1,{top:'#1b1535',pants:'#1b1535',skin:'#2a2150',hair:'#17112e',noface:1,aL:i%3===1?[[-58,-90],[-52,-90-jy*70]]:null,aR:i%3===1?[[58,-90],[52,-90-jy*70]]:null})}};
// ---- 5 Sofa ----
const roomBG=()=>{c.fillStyle='#cdd6c4';c.fillRect(0,0,W,WH);for(let i=0;i<14;i++){c.fillStyle='rgba(120,140,110,.16)';c.fillRect(i*86,0,40,900)}B(-10,850,W+20,34,'#f1ece0',0);c.fillStyle=lg(0,884,0,WH,'#b0805a','#74503a');c.fillRect(0,884,W,WH);L([[0,884],[W,884]],INK,5);
  B(70,280,330,390,'#f3efe4',6);B(92,302,286,346,lg(0,300,0,650,'#9fcbea','#f6e6c8'),3);PO([[92,648],[92,570],[180,520],[270,585],[378,540],[378,648]],'#8fae8a',4);L([[235,302],[235,648]],INK,7);L([[92,470],[378,470]],INK,7);PA(()=>{c.moveTo(40,262);c.lineTo(150,262);c.quadraticCurveTo(140,480,60,690);c.lineTo(40,690)},'#c78f7b');PA(()=>{c.moveTo(430,262);c.lineTo(320,262);c.quadraticCurveTo(330,480,410,690);c.lineTo(430,690)},'#c78f7b');LI([[26,262],[444,262]],'#8b6a44',9);
  B(520,330,150,190,'#8b6a44',4);B(540,350,110,150,'#efe6d2',2,4);CI(595,410,22,'#d8a684',25,4);PO([[560,500],[568,450],[622,450],[630,500]],'#4f6d8a',4);CI(790,400,66,'#f6f1e4');L([[790,400],[752,400]],INK,8);L([[790,400],[790,350]],INK,6);for(let i=0;i<12;i++){const a=i*TAU/12;L([[790+Math.cos(a)*52,400+Math.sin(a)*52],[790+Math.cos(a)*58,400+Math.sin(a)*58]],INK,4)}
  CI(470,1120,470,'#a8564b',72);c.strokeStyle='#e6cfa8';c.lineWidth=7;c.beginPath();c.ellipse(470,1120,430,58,0,0,TAU);c.stroke();
  LI([[56,1060],[56,640]],'#5a4632',9);PO([[0,640],[112,640],[88,540],[24,540]],'#f0d9a0')};
// Lies on his side facing us: an upright front view of head and hoodie turned by 90 degrees, so neck and shoulders line up.
const sleeper=br=>{const SK='#eab58d',SD='#cf9068',HR='#4b2f20',TO='#e2733a',TD='#b95526';
  // pillow
  PA(()=>{c.moveTo(150,826);c.quadraticCurveTo(196,792,262,806);c.quadraticCurveTo(322,800,344,834);c.quadraticCurveTo(330,884,344,938);c.quadraticCurveTo(250,962,160,940);c.quadraticCurveTo(172,884,150,826)},'#f5ecd8');L([[330,852],[306,862]],'#cdbf9f',5);L([[334,918],[308,908]],'#cdbf9f',5);
  // feet in socks on the armrest
  for(const[x,y,r]of[[760,846,.22],[738,858,-.05]])at(x,y,()=>{PA(()=>{c.moveTo(-22,34);c.lineTo(-20,-24);c.quadraticCurveTo(-16,-50,6,-48);c.quadraticCurveTo(26,-44,22,-18);c.lineTo(18,34)},'#f4f6fa');c.strokeStyle='#4a86d8';c.lineWidth=7;c.beginPath();c.moveTo(-18,4);c.lineTo(17,4);c.moveTo(-19,18);c.lineTo(16,18);c.stroke()},1,r);
  // head, neck, hoodie
  at(330,874,()=>{
    PA(()=>{c.moveTo(-58,10);c.bezierCurveTo(-66,-38,66,-38,58,10);c.quadraticCurveTo(0,40,-58,10)},TD);
    PA(()=>{c.moveTo(-19,-30);c.lineTo(19,-30);c.lineTo(23,16);c.quadraticCurveTo(0,34,-23,16)},SD);
    PA(()=>{c.moveTo(-24,8);c.quadraticCurveTo(0,40,24,8);c.quadraticCurveTo(62,10,72+br*.5,50);c.lineTo(70+br,220);c.lineTo(-66,220);c.lineTo(-68,50);c.quadraticCurveTo(-60,10,-24,8)},TO);
    c.lineCap='round';L([[-11,27],[-13,66]],'#fff2e6',5);L([[11,27],[14,60]],'#fff2e6',5);
    at(0,-57,()=>{
      for(const q of[-1,1])CI(q*43,4,10,SD,13,4);
      PA(()=>{c.moveTo(-43,-14);c.bezierCurveTo(-46,26,-28,50,0,50);c.bezierCurveTo(28,50,46,26,43,-14);c.bezierCurveTo(40,-52,-40,-52,-43,-14)},SK);
      O(-25,20,9,'rgba(226,96,80,.30)',6);O(25,20,9,'rgba(226,96,80,.30)',6);
      PA(()=>{c.moveTo(-46,0);c.bezierCurveTo(-60,-46,-34,-74,4,-70);c.bezierCurveTo(42,-72,58,-40,46,0);c.quadraticCurveTo(42,-18,32,-28);c.quadraticCurveTo(14,-20,2,-32);c.quadraticCurveTo(-12,-16,-32,-22);c.quadraticCurveTo(-42,-14,-46,0)},HR);
      PA(()=>{c.moveTo(-6,-68);c.quadraticCurveTo(-4,-88,14,-86);c.quadraticCurveTo(8,-78,16,-68)},HR,4);
      c.strokeStyle='rgba(255,220,190,.22)';c.lineWidth=5;c.beginPath();c.moveTo(-28,-46);c.quadraticCurveTo(-10,-60,12,-56);c.stroke();
      c.strokeStyle=INK;c.lineWidth=4.5;for(const q of[-1,1]){c.beginPath();c.arc(q*18,2,9,.25,Math.PI-.25);c.stroke();L([[q*27,-11],[q*11,-13]],HR,5)}
      c.strokeStyle=SD;c.lineWidth=5;c.beginPath();c.moveTo(0,8);c.quadraticCurveTo(8,18,-1,19);c.stroke();
      O(0,33,7,'#7a2b2b',4.5+br*.5)})},1,-Math.PI/2+.10);
  // blanket with a folded edge, hanging over the seat
  PA(()=>{c.moveTo(432,812-br);c.bezierCurveTo(500,796-br,560,816-br*.6,610,802);c.bezierCurveTo(668,790,716,836,744,872);c.quadraticCurveTo(752,930,742,1002);c.quadraticCurveTo(700,1016,660,1000);c.quadraticCurveTo(616,1018,572,1002);c.quadraticCurveTo(530,1018,490,1002);c.quadraticCurveTo(456,1012,428,1000);c.quadraticCurveTo(446,900,432,812-br)},'#3f6fb5');
  c.strokeStyle='rgba(16,34,74,.38)';c.lineWidth=6;for(const[x,y,u,v,e,f]of[[540,850,556,900,540,985],[626,836,640,900,622,980],[694,866,704,920,694,985]]){c.beginPath();c.moveTo(x,y-br*.4);c.quadraticCurveTo(u,v,e,f);c.stroke()}
  PA(()=>{c.moveTo(432,812-br);c.quadraticCurveTo(452,804-br,476,806-br);c.quadraticCurveTo(492,900,472,1005);c.quadraticCurveTo(448,1010,428,1000);c.quadraticCurveTo(446,900,432,812-br)},'#dfe9f7');
  // arm hanging down from the sofa
  c.lineJoin='round';LI([[376,926],[384,985],[378,1034]],TO,34);LI([[367,1036],[389,1036]],TD,10,8);PA(()=>{c.moveTo(366,1042);c.lineTo(391,1042);c.quadraticCurveTo(398,1066,388,1084);c.quadraticCurveTo(376,1092,368,1080);c.quadraticCurveTo(358,1064,366,1042)},SK);L([[377,1068],[377,1082]],SD,4)};
const sofa=t=>{still('room',roomBG);B(110,770,680,190,'#4c7a78',34);B(80,860,90,200,'#5b8d8a',26);B(730,860,90,200,'#5b8d8a',26);B(160,930,580,120,'#5b8d8a',16);for(const x of[110,770])B(x,1056,26,38,'#4b3a2c',4,4);
  const br=Math.sin(t*1.5)*4;sleeper(br);
  LI([[590,1066],[600,1088]],'#d9dee6',22);B(566,1078,64,24,'#e8edf4',10,4);B(640,1086,64,22,'#e8edf4',10,4);
  for(let i=0;i<3;i++){const u=(t*.22+i/3)%1;fade(Math.sin(u*Math.PI),()=>X('Z',340+u*90+Math.sin(u*6)*10,820-u*190,44+u*40,'#25406a',800,{a:'center'}))}
  const w=Math.sin(t*1.2)*3;man(890,1120,1.36,{top:'#b48ac0',pants:'#8f6a9c',skirt:1,hair:'#e6e6ea',bun:1,skin:'#f0c6a6',dir:-1,oh:1,aL:[[-56,-62],[-26,-108+w*.5]],aR:[[56,-60],[30,-106-w*.5]]});at(890-10,1120-246*1.36,()=>{for(const x of[-13,13]){c.strokeStyle='#5d4a78';c.lineWidth=4;c.beginPath();c.arc(x-1,0,12,0,TAU);c.stroke()}})};
const nightBG=()=>{c.fillStyle=lg(0,0,0,1000,'#0f1938','#3a4c7c');c.fillRect(0,0,W,WH);for(let i=0;i<60;i++)O(rnd(i)*W,rnd(i+60)*560,1+rnd(i+9)*2,'rgba(255,255,255,.65)');O(880,330,62,'#f4ecd0');O(906,316,54,'#1d294e');
  for(let i=0;i<5;i++)B(700+i*110,800-rnd(i+2)*120,112,320,'#26345a',2,4);
  B(110,330,600,700,lg(0,330,0,1030,'#a99a80','#857861'),4);PO([[86,330],[180,240],[640,240],[734,330]],'#454153');
  for(const y of[400,860])for(const x of[165,340,560])if(!(y===860&&x===340)){B(x,y,92,112,'#26344d',3);L([[x+46,y],[x+46,y+112]],INK,5)}B(338,850,96,180,'#5b3d2c',4);O(418,945,6,'#e8c86a');
  B(300,608,250,176,'#1d2a44',3);L([[425,608],[425,784]],INK,6);
  c.fillStyle=lg(0,1025,0,WH,'#38435a','#1a2130');c.fillRect(0,1028,W,WH);L([[0,1028],[W,1028]],INK,5);PA(()=>{c.moveTo(560,1030);c.bezierCurveTo(570,950,660,940,690,980);c.bezierCurveTo(740,960,780,1000,770,1030)},'#2f5b46');
  LI([[930,1130],[930,640]],'#4b5568',12);B(898,590,64,58,'#ffe7a6',8);glow(930,630,330,'rgba(255,220,140,.55)',.7)};
const climb=t=>{still('night',nightBG);const u=io(pr(t,q('K6','Rein',-.2),2.0)),x=lerp(642,560,u),y=lerp(1030,815,u),w=Math.sin(t*5)*8*(1-pr(t,q('K6','Balkon'),.2))*(u>0&&u<1?1:0);
  const g=()=>{const s=Math.sin(t*1.6)*.05;if(t<q('K6','Rein',-.2)){const k=io(pr(t,q('K6','Der')-.2,3.4)),X0=lerp(1010,650,k);man(X0,1120-k*70,1,{top:'#c4693a',pants:'#33415a',hair:'#4a2f1e',dir:-1,rot:s*(1-k*.4),aL:[[-52,-60],[-74,-44+Math.sin(t*4)*8]],aR:[[48,-46],[56,-14]]})}else man(x,y+20*(1-u),1,{top:'#c4693a',pants:'#33415a',hair:'#4a2f1e',noface:1,rot:-.1*(1-u),aL:[[-48,-112],[-46,-150-w]],aR:[[48,-112],[50,-146+w]]})};
  if(u<.98)g();else g();B(250,790,350,26,'#8d97a8',4);for(let i=0;i<12;i++)LI([[262+i*29.6,712],[262+i*29.6,790]],'#59657a',4,5);LI([[250,708],[600,708]],'#59657a',9,7);};
const ask=t=>{sv(()=>{c.filter='blur(9px)';still('cafe',cafeBG)});c.fillStyle='rgba(8,16,36,.72)';c.fillRect(0,0,W,WH);const u=pr(t,q('K7')-.15,.4);
  const btn=(x,s,col,p)=>fade(p,()=>{sv(()=>{shadow(22,8);R(x-150,640,300,130,24,col)});X(s,x,708,72,'#fff',800,{a:'center'})});
  if(u<1)fade(1-u*2,()=>{X('Reichen 14,60 €',540,400,98,'#ffd873',800,{a:'center',sh:14});X('zum Leben?',540,515,98,'#fff',800,{a:'center',sh:14});btn(360,'JA','#1d7d57',pr(t,q('R5','Ja')-.1,.3));btn(720,'NEIN','#b32a36',pr(t,q('R5','Nein')-.1,.3))});
  if(u>.5)fade(u*2-1,()=>{X('Morgen wieder',540,420,92,'#fff',800,{a:'center',sh:14});X('11 Uhr und 18 Uhr',540,535,92,'#ffd873',800,{a:'center',sh:14,max:940});sv(()=>{shadow(22,8);R(190,650,700,104,52,'#fff')});X('Deine Antwort: JA oder NEIN?',540,703,44,N,700,{a:'center'})});
  ['Quellen: WDR, n-tv, ZDFheute, Minijob-Zentrale, Sportschau,','Polizeidirektion Zwickau. Karten: NASA. Stand: 28.12.2026, 10:40 Uhr','Szenen gezeichnet, Stimmen KI-generiert.'].forEach((s,i)=>X(s,540,925+i*44,31,'#c9d6ea',500,{a:'center',max:920}))};
// ---- running order ----
const V=[
 {t:0,n:0,f:t=>zoom(t,0,9,540,820,1.12,()=>lev(t))},
 {t:q('R1')-.2,n:1,f:t=>map('kuba',t,q('R1')-.2,3,[25.4,-80,15],[23.2,-81.3,6.4],[23.13,-82.37],'Havanna',{hi:'CUB',names:[['USA',-81.6,27.6,58],['Kuba',-79.1,21.95,52]]})},
 {t:q('R1','Im')-.2,n:1,f:t=>zoom(t,q('R1','Im'),10,820,760,1.09,()=>hav(t))},
 {t:q('K2')-.25,n:2,f:t=>zoom(t,q('K2'),12,540,520,1.06,()=>cafe(t))},
 {t:q('R3')-.2,n:3,f:t=>map('de',t,q('R3')-.2,1.8,[51.5,1.6,9],[51.5,0,4.4],[51.51,-.12],'London')},
 {t:q('R3','Martin')-.2,n:3,f:t=>zoom(t,q('R3','Martin'),8,DX,DY,1.07,()=>darts(t))},
 {t:q('K5')-.2,n:4,f:t=>zoom(t,q('K5','Du'),7,760,900,1.09,()=>sofa(t))},
 {t:q('K6','In')-.25,n:4,f:t=>map('de',t,q('K6','In')-.25,1.7,[51.2,10.6,9.6],[50.9,12.4,4.4],[50.62,12.3],'Reichenbach',{hi:'DEU',fill:'rgba(255,255,255,.10)',names:[['Sachsen',13.35,51.45,46]]})},
 {t:q('K6','Der')-.15,n:4,f:t=>zoom(t,q('K6','Der'),6,440,760,1.08,()=>climb(t))},
 {t:q('R5')-.25,n:4,f:ask}];
const LAB=[[0,q('K1','Mindestens')-.1,'Leverkusen: Wohnhaus eingestürzt',RED],[q('K1','Mindestens')-.1,q('K1','Die')-.1,'Mindestens ein Toter, mehrere Verletzte',GRY],[q('K1','Die')-.1,q('R1')-.25,'Suche nach Vermissten',GRY],
 [q('R1')+.05,q('R1','Aber')-.1,'Laut Trump: US-Angriff auf Kuba',RED],[q('R1','Aber')-.1,q('K2')-.3,'Schaden nicht unabhängig bestätigt',GRY],
 [q('K2','Freitag')-.1,q('R3')-.3,'Mindestlohn steigt ab Freitag',BLU],
 [q('R3','Martin')+.05,q('R3','Neun-Darter')-.1,'Martin Schindler, Darts-WM',GRY],[q('R3','Neun-Darter')-.1,q('K5')-.3,'Erster deutscher Neun-Darter bei einer WM',BLU],
 [q('K5','wildfremder')-.1,q('K6','In')-.3,'Fremder Mann auf dem Sofa',RED],
 [q('K6','Der')+.1,q('K6','Rein')-.1,'Wohnung verwechselt',BLU],[q('K6','Rein')-.1,q('R5')-.3,'Über den Balkon eingestiegen',GRY]];
function labels(t){const l=LAB.find(l=>t>=l[0]&&t<l[1]);if(!l)return;const a=l[0]===0?1:Math.min(pr(t,l[0],.3),1-pr(t,l[1]-.2,.2));fade(a,()=>{c.font=`800 48px ${F}`;let w=c.measureText(l[2]).width,k=Math.min(1,880/w);w*=k;at(540,1130,()=>{sv(()=>{shadow(18,8,'rgba(0,0,0,.4)');R(-w/2-32,-46,w+64,92,10,l[3])});X(l[2],0,2,48*k,'#fff',800,{a:'center'})})})}
// ---- studio ----
const lay=document.createElement('canvas');lay.width=W;lay.height=WH;const main=document.getElementById('cv').getContext('2d');
const room=()=>{c.fillStyle=lg(0,WH-10,0,H,'#0d1524','#1a2942','#0b1220');c.fillRect(0,WH-10,W,H);c.fillStyle='#05080f';c.fillRect(0,WH-8,W,22);c.fillStyle=lg(0,0,W,0,'rgba(77,163,255,.25)','#7cc0ff','rgba(77,163,255,.25)');c.fillRect(0,WH+14,W,5);glow(540,WH+16,620,'rgba(70,140,230,.45)',.55);for(let i=1;i<6;i++){c.fillStyle='rgba(0,0,0,.35)';c.fillRect(i*180,WH+20,3,400)}};
const head=()=>{c.fillStyle=lg(0,0,0,330,'rgba(5,10,24,.78)','rgba(5,10,24,.5)','rgba(5,10,24,0)');c.fillRect(0,0,W,330);c.fillStyle=lg(0,1010,0,WH,'rgba(5,10,24,0)','rgba(5,10,24,.72)','rgba(5,10,24,.88)');c.fillRect(0,1010,W,WH-1010);R(60,128,12,52,3,'#4da3ff');X('News für dich',90,156,50,'#fff',800);X(DATA.cfg.date,960,156,33,'#d6e0ee',600,{a:'right'})};
const desk=()=>{sv(()=>{shadow(40,-12,'rgba(0,0,0,.5)');c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.lineTo(W+40,H);c.lineTo(-40,H);c.closePath();c.fillStyle=lg(0,1630,0,H,'#24344f','#121c2e');c.fill()});
  c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.lineTo(W+40,1702);c.quadraticCurveTo(540,1650,-40,1702);c.closePath();c.fillStyle=lg(0,0,W,0,'#8a5f3e','#c08d60','#8a5f3e');c.fill();c.strokeStyle='rgba(255,235,210,.55)';c.lineWidth=3;c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.stroke();
  c.strokeStyle='#5fb0ff';c.lineWidth=5;c.beginPath();c.moveTo(-40,1712);c.quadraticCurveTo(540,1660,W+40,1712);c.stroke();
  for(const[x,y,r]of[[285,1650,-.03],[795,1650,.03]])at(x,y,()=>{c.transform(1,0,-.25,.42,0,0);R(-86,-38,172,62,4,'#f4f6f9');for(let i=0;i<3;i++)R(-68,-24+i*15,110+(i%2)*22,5,2,'#aeb9c8')},1,r);
  for(const[x,y,l,a1,a2,tx]of[[432,1642,'K','#f1f4f8','#b4bfcd','#1a5fc4'],[942,1650,'R','#2f7fd6','#1b4f92','#fff']])at(x,y,()=>{c.strokeStyle=a2;c.lineWidth=8;c.beginPath();c.arc(27,-20,14,-1.4,1.4);c.stroke();R(-26,-48,52,56,[3,3,12,12],lg(-26,0,26,0,a1,a2));O(0,-48,26,a2,7);O(0,-48,21,'#4a2d1c',5);X(l,0,-17,30,tx,800,{a:'center'})},1.08);
  X('Klaus',285,1752,40,'#fff',700,{a:'center'});X('Rafael',795,1752,40,'#fff',700,{a:'center'});R(534,1732,12,40,3,'#4da3ff')};
const CAP=DATA.lines.flatMap(l=>{const o=[];let g=[];l.words.forEach((w,i)=>{g.push(w);const n=l.words[i+1],len=g.map(x=>x[0]).join(' ').length;if(!n||(/[.?!]$/.test(w[0])&&!(/^\d+\.$/.test(w[0])&&n&&!/^[A-ZÄÖÜ]/.test(n[0])))||(/,$/.test(w[0])&&len>22)||len+n[0].length>60){o.push({a:g[0][1],s:g.map(x=>x[0]).join(' ')});g=[]}});o.forEach((x,i)=>x.b=o[i+1]?o[i+1].a:l.end+.12);return o});
function captions(t){const k=CAP.find(x=>t>=x.a-.04&&t<x.b-.04);if(!k)return;let ls=wrap(k.s,46,700,900);if(ls.length===2)for(let m=880;m>380;m-=20){const z=wrap(k.s,46,700,m);if(z.length>2)break;ls=z}const y=1246-(ls.length-1)*27;ls.forEach((l,i)=>X(l,540,y+i*54,46,'#fff',700,{a:'center',sh:10}))}
// acting: [time, smile, brow, frown, wide, turn(-1 left..1 right)], blended between keys
const ACT={klaus:[[0,0,.1,.9,0,0],[q('R1'),0,0,.7,0,.8],[q('K2')-.3,.65,.5,0,0,0],[q('K2','Mindestlohn'),.5,.9,0,.1,0],[q('R2')-.1,.5,.4,0,0,.9],[q('K3'),.85,.4,0,0,.5],[q('K3','633'),.8,.8,0,0,0],[q('R3')-.1,.4,.5,0,0,.8],[q('R3','Neun-Darter'),.5,1,0,.6,.9],[q('K4')-.1,.75,1,0,.7,.6],[q('K4','perfekte'),.9,.6,0,.2,0],[q('K5')-.2,.45,.2,0,0,0],[q('K5','Wohnzimmer'),.3,.7,0,.3,0],[q('K5','wildfremder')-.1,.6,1,0,.8,0],[q('R4')-.1,1,.5,0,0,.9],[q('K6')-.1,1,.5,0,0,.8],[q('K6','In'),.7,.3,0,0,0],[q('K6','Vater'),.8,.8,0,0,0],[q('K6','Rein'),1,.9,0,.2,.3],[q('R5')-.1,.35,.4,0,0,.7],[q('K7')-.2,.75,.6,0,0,0],[q('K7','immer'),1,.6,0,0,0]],
 rafael:[[0,0,0,.7,0,-.7],[q('R1')-.2,0,.1,.9,0,0],[q('R1','Aber')-.1,0,.8,.6,.1,0],[q('R1','Wie'),0,.5,.7,0,0],[q('K2')-.2,.35,.2,0,0,-.8],[q('R2')-.2,.4,1,0,.15,-.7],[q('K3'),.55,.4,0,0,-.8],[q('R3')-.2,.8,.7,0,.4,0],[q('R3','Neun-Darter')-.1,1,1,0,.6,0],[q('R3','Das'),.8,.5,0,.2,0],[q('K4'),1,.5,0,0,-.8],[q('K5'),.35,.2,0,0,-.8],[q('K5','Wohnzimmer'),.2,.7,0,.2,-.8],[q('K5','wildfremder')+.1,.1,1,0,1,-.9],[q('R4')-.05,.6,1,0,1,-.9],[q('K6')+.2,1,.5,0,0,-.8],[q('K6','Der'),.6,.4,0,0,-.7],[q('K6','Balkon'),1,.8,0,.3,-.7],[q('R5')-.25,.35,.7,0,0,0],[q('R5','Reichen'),.2,.9,.2,.1,0],[q('R5','Schreib'),.8,.5,0,0,0],[q('K7'),.7,.3,0,0,-.6],[q('K7','immer')-.1,.9,.5,0,0,0]]};
for(const id in ACT)ACT[id]=ACT[id].filter(k=>k[0]<1e8);
const act=(id,t)=>{const k=ACT[id];let i=k.length-1;while(i&&t<k[i][0])i--;const b=k[i],a=k[Math.max(0,i-1)],p=io(pr(t,b[0],.32));return b.map((v,j)=>lerp(a[j],v,p))};
// slow loudness -> nods and livelier brows on stressed words
const loud=(id,t)=>{const e=DATA.env[id],n=Math.floor(t*30);let s=0,g=0;for(let i=-5;i<=5;i++){const f=6-Math.abs(i-(t*30-n));if(f>0){s+=(e[n+i]||0)*f;g+=f}}return s/g};
function hosts(t){for(const[id,x]of[['klaus',285],['rafael',795]]){const[,smile,brow,frown,wide,turn]=act(id,t),l=loud(id,t),d=id==='klaus'?0:1.7,talk=DATA.lines.some(z=>z.who===id&&t>z.start-.1&&t<z.end+.1);
  host(id,x,1500,.72,t,{sway:t*.75,look:turn*.9,turn,tilt:turn*.035+Math.sin(t*1.15+d)*.018+(talk?Math.sin(t*2.3+d)*l*.05:0),nod:l*13+(talk?0:Math.max(0,Math.sin(t*1.9+d*2))**6*5),quirk:id==='rafael'&&t>q('R2')-.2&&t<q('K3')?1:0,face:{smile,brow:brow+l*.35,frown,wide},arm:0})}}
const dots=(n)=>{for(let i=0;i<5;i++){const a=i===n;R(60+i*32+(i>n?30:0),212,a?46:16,10,5,i<=n?'#fff':'rgba(255,255,255,.4)')}};
function frame(t){c=main;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;still('room0',room);
  let i=V.length-1;while(i&&t<V[i].t)i--;const p=i?io(pr(t,V[i].t,.4)):1,run=(v,a)=>{c=lay.getContext('2d');c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.clearRect(0,0,W,WH);v.f(t);c=main;c.globalAlpha=a;c.drawImage(lay,0,0);c.globalAlpha=1};
  if(p<1)run(V[i-1],1);run(V[i],p);c.fillStyle='#05080f';c.fillRect(0,WH-6,W,6);
  still('head',head);dots(V[i].n);labels(t);captions(t);hosts(t);still('desk',desk)}
