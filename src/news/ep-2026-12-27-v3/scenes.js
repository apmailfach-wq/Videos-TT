const q=(...a)=>cue(...a), G=1150;
const kicker=(n,s,t,t0,col)=>{const p=back((t-t0)/.4);if(p<=0)return;at(W/2,300,()=>{c.font='900 58px Unb';const w=c.measureText(s).width+150;sv(()=>{shadow(40,14);R(-w/2,-56,w,112,56,lg(-w/2,0,w/2,0,...col))});R(-w/2+3,-53,w-6,106,53,null,'rgba(255,255,255,.4)',3);O(-w/2+58,0,40,'#fff');T(n,-w/2+58,3,44,col[1],{sh:0});T(s,38,3,58,'#fff',{sh:8})},p)};
const src=(s)=>T('Quelle: '+s,W/2,1222,24,'rgba(255,255,255,.72)',{f:'Inter',w:600,sh:4,st:'rgba(8,12,28,.75)',lw:7});
const tip=(t,t0,l1,l2,y=880)=>{const p=back((t-t0)/.45,1.2);if(p<=0)return;at(W/2,y+(1-cl(p))*300,()=>{card(-430,-165,860,330,lg(-430,-165,430,165,'#0fc4b0','#0a6f86'),44,60);pill('HEISST FÜR DICH',0,-168,34,'#fff','#0a6f86');T(l1,0,-48,62,'#fff',{max:780});T(l2,0,58,62,C.yel,{max:780})},cl(p,0,1.06))};
const tile=(x,y,w,h,top,num,col,p,o={})=>{if(p<=0)return;at(x,y,()=>{sv(()=>{shadow(30,14);R(-w/2,-h/2,w,h,20,'#fff')});R(-w/2,-h/2,w,h*.28,[20,20,0,0],col);T(top,0,-h/2+h*.145,h*.13,'#fff',{sh:0,max:w-14});T(num,0,h*.14,h*.38,o.nc||'#141a2a',{sh:0,max:w-20})},back(p),o.r||0)};

// ---------- gas station ----------
function gasBG(){c.fillStyle=lg(0,0,0,G,'#160f3a','#5a2468','#e2577a','#ffb067');c.fillRect(0,0,W,G);c.fillStyle=rg(620,G-90,700,'rgba(255,220,140,.9)','rgba(255,140,90,0)');c.fillRect(0,0,W,G);
  cloud(210,430,1.6,.10,'255,190,190');cloud(880,560,1.9,.12,'255,200,170');skyline(G,'#4b2358',3,null,260);skyline(G,'#2b1642',8,'rgba(255,205,120,.75)',170);
  c.fillStyle=lg(0,G,0,H,'#2a2036','#0a0a16');c.fillRect(0,G,W,H-G)}
function gas(t,o={}){still('gas',gasBG);
  // price tower
  at(195,G,()=>{sv(()=>{shadow(50,0);R(-125,-640,250,640,[26,26,0,0],lg(-125,0,125,0,'#0d8f83','#065a5c'))});R(-125,-640,250,112,[26,26,0,0],lg(0,-640,0,-528,'#1fe0c9','#0fa796'));T('TANKE',0,-582,46,'#fff',{sh:6});
    ['SUPER E5','SUPER E10','DIESEL'].forEach((n,i)=>{const y=-500+i*150;R(-108,y,216,132,14,'#080b12','#22303c',4);T(n,0,y+24,20,'#8fa6b8',{sh:0,f:'Unb7',w:700});
      sv(()=>{c.beginPath();c.rect(-100,y+42,200,82);c.clip();if(!o.spin)T('?,??',0,y+84,56,'#ffb93b',{sh:0});else for(let d=0;d<3;d++){const sp=(o.spin||0)*(5+d*3)+i*3+d*7,f=sp%1;for(const k of[0,1])T(String((Math.floor(sp)+k)%10),-58+d*58,y+84+(k-f)*84,60,o.spin?'#ff5b4d':'#ffb93b',{sh:o.spin?20:0,shc:'#ff2a1a'})}});if(o.up>0)arrowUp(150,y+70-((t*90+i*30)%60)*.5,.75,C.red)});
    glow(0,-300,330,'rgba(255,90,60,.35)',o.spin?1:.3)});
  // canopy
  sv(()=>{for(const x of[470,980]){R(x-16,G-430,32,430,4,lg(x-16,0,x+16,0,'#f2f4f8','#8f98a8'))}shadow(40,20);P([[360,G-520],[1120,G-520],[1120,G-420],[400,G-420]],lg(0,G-520,0,G-420,'#17c9b6','#0a6a6b'));noSh();c.fillStyle='#eafffb';c.fillRect(398,G-428,700,10)});
  T('24H',640,G-470,44,'#fff',{sh:8});for(const x of[500,730,960]){R(x-55,G-420,110,12,4,'#fff');sv(()=>{c.globalCompositeOperation='lighter';P([[x-50,G-410],[x+50,G-410],[x+170,G],[x-170,G]],lg(0,G-410,0,G,'rgba(255,250,215,.34)','rgba(255,250,215,.02)'))})}
  for(const x of[620,860])at(x,G,()=>{O(0,4,90,'rgba(0,0,0,.4)',12);R(-70,-14,140,18,6,'#c9ced8');R(-54,-250,108,238,16,lg(-54,0,54,0,'#fafcff','#aeb8c8'));R(-54,-250,108,54,[16,16,0,0],C.teal);R(-40,-184,80,56,8,'#0b1220');T('E10',0,-155,24,C.yel,{sh:0});c.beginPath();c.moveTo(54,-150);c.bezierCurveTo(100,-130,96,-20,66,-60);c.strokeStyle='#1b2230';c.lineWidth=9;c.stroke();R(52,-190,20,54,6,'#e0364a')});
  if(o.car!==undefined)car(lerp(1500,770,out(o.car)),G+58,-1.0,t,{rot:-o.car*20,light:1});
  reflect(G+64,360,.3)}
function capLid(x,y,s,p){at(x,y,()=>{sv(()=>{shadow(50,20);c.beginPath();c.moveTo(-210,40);c.bezierCurveTo(-200,-110,200,-110,210,40);c.closePath();c.fillStyle=lg(-210,-80,210,40,'#f4f8ff','#8fa3bd','#e8eef8','#6b7f9b');c.fill()});R(-228,34,456,32,16,lg(0,34,0,66,'#e8eef8','#71849e'));R(-42,-122,84,40,18,'#1c2738');T('DECKEL',0,-6,58,'#123',{sh:0});},s,p||0)}
function sGas1(t){const a=q('K3','Tankrabatt'),b=q('K3','17'),w=q('K3','weg'),d=q('K3','Der',.0),n=q('K3','neue'),s6=q('K3','6.');
  const z=io((t-n)/.7);at(195,800,()=>{c.translate(-195,-800);gas(t,{spin:t>w?(t-w)*1.4:0,up:t>w?1:0})},lerp(1.0,1.06,z));
  kicker('1','SPRIT',t,q('K3'),['#ff8a3c','#e8364a']);
  // rabatt tag hanging from canopy, then dropping
  const fall=cl((t-w)/.8),py=back((t-a)/.45);if(py>0&&fall<1)at(735,640+fall*fall*900,()=>{L([[0,-90],[0,-160]],'#fff',5);sv(()=>{shadow(50,18);P([[0,-110],[250,-60],[250,150],[-250,150],[-250,-60]],lg(-250,-100,250,150,'#3df08c','#0c9a57'))});O(0,-78,14,'#063');T('TANKRABATT',0,-12,54,'#fff',{max:440});if(t>b)at(0,82,()=>T('−17 CENT',0,0,70,C.yel,{max:430}),back((t-b)/.3))},py,Math.sin(t*3)*.05+fall*1.8);
  if(t>a&&t<w)pill('endet an Silvester',735,850,34,'#111a2e','#fff',(t-q('K3','endet'))/.3);
  if(t>w&&t<n)stamp('WEG',735,690,120,C.red,(t-w-.1)/.3);
  if(t>n){const y=lerp(150,640,back((t-n)/.7,1.1));capLid(735,y,1.15,Math.sin(t*2.4)*.05);pill('PREISDECKEL',735,y+150,36,'#111a2e','#fff',(t-n-.3)/.3)}
  if(t>s6-.1){tile(735,985,230,240,'JANUAR','6.',C.teal,(t-s6+.1)/.35)}
  src('ADAC, t-online · 18.12.2026')}
function sGap(t){const k=q('K4'),tg=q('K4','Tage'),b=q('K4','Bei'),h=q('K4','Heißt');
  still('gas',gasBG);c.fillStyle='rgba(10,8,30,.55)';c.fillRect(0,0,W,H);glow(W/2,760,700,'rgba(255,50,70,.4)',.5+.3*Math.sin(t*5));
  kicker('1','SPRIT',99,0,['#ff8a3c','#e8364a']);
  if(t<b){const xs=i=>105+i*145;at(W/2,470,()=>T(t<k?'UND DANN?':'5 TAGE LÜCKE',0,0,t<k?90:92,t<k?'#fff':C.red,{st:t<k?C.ink:'#fff',lw:18,max:900}),t<k?1:lerp(1.5,1,out((t-k)*4)));
    const Y=760;L([[60,Y+190],[1020,Y+190]],'rgba(255,255,255,.25)',12);
    tile(xs(0),Y,136,190,'DEZ','31',C.grn,(t-q('R2')+.25)/.3);tile(xs(6),Y,136,190,'JAN','6',C.teal,(t-q('R2')+.1)/.3);T('Rabatt',xs(0),Y+130,30,C.grn,{f:'Unb7',w:700});T('Deckel',xs(6)-10,Y+130,30,C.teal,{f:'Unb7',w:700});
    for(let i=1;i<=5;i++){const p=(t-tg-(i-1)*.15)/.3;if(p>0){glow(xs(i),Y,170,'rgba(255,60,50,.8)',.6+.4*Math.sin(t*8+i));tile(xs(i),Y+Math.sin(t*5+i)*7,136,190,'JAN',String(i),C.red,p,{r:Math.sin(t*7+i)*.03});if(p>1)arrowUp(xs(i),Y+190-((t*80+i*17)%46),.62,C.red)}else R(xs(i)-62,Y-88,124,176,18,null,'rgba(255,255,255,.35)',4)}
    const o1=q('K4','ohne'),o2=q('K4','Deckel');if(t>o1)pill('KEIN RABATT',300,1080,40,C.red,'#fff',(t-o1)/.3);if(t>o2-.2)pill('KEIN DECKEL',780,1080,40,C.red,'#fff',(t-o2+.2)/.3)}
  else if(t<h){const e=q('K4','8,50'),f=io((t-b)/(e-b+.2));
    at(W/2,790,()=>{card(-400,-330,800,660,lg(0,-330,0,330,'#18233c','#0a1020'),50,70);T('50 LITER TANKEN',0,-255,48,'#fff',{sh:0});
      // jerrycan filling
      const y0=170,hh=290;R(-340,y0-hh,250,hh,30,'#0a0f1c','#e9eef7',10);sv(()=>{c.beginPath();c.roundRect(-332,y0-hh+8,234,hh-16,24);c.clip();const ly=y0-f*(hh-30);c.fillStyle=lg(0,ly,0,y0,'#ffd75a','#ff7a2d');c.beginPath();c.moveTo(-340,y0+10);for(let x=-340;x<=-90;x+=10)c.lineTo(x,ly+Math.sin(x*.05+t*7)*8);c.lineTo(-90,y0+10);c.fill()});R(-300,y0-hh-34,90,38,10,'#e9eef7');T(Math.round(f*50)+' L',-215,y0-120,56,'#fff',{sh:12});
      T('Rabatt weg',150,-120,40,'#9fb2cc',{f:'Unb7',w:700,sh:0});T('+'+(f*8.5).toFixed(2).replace('.',',')+' €',150,-10,92,C.red,{max:420,shc:'#ff2233',sh:t>e?40:0});T('50 × 17 Cent',150,95,34,'#9fb2cc',{f:'Unb7',w:700,sh:0});
      T('pro Tankfüllung, rund',0,262,32,'#cfe0f5',{f:'Inter',w:600,sh:0})},back((t-b)/.4,1.1));
    for(let i=0;i<9;i++)if(t>e){const u=((t-e)*.9+rnd(i))%1;E('💸',i%2?70+rnd(i)*50:960+rnd(i)*60,1190-u*800,84,Math.sin(u*9+i)*.4)}}
  else{at(W/2,560,()=>E('⛽',0,0,230),1+.05*Math.sin(t*6),Math.sin(t*3)*.06);tip(t,h,'Preise vergleichen','Vor Silvester tanken')}
  src('ADAC, t-online · 18.12.2026')}

// ---------- wage ----------
function wageBG(){c.fillStyle=lg(0,0,0,G,'#0b2a6b','#2f7fd6','#8fd3ff','#ffe9b8');c.fillRect(0,0,W,G);c.fillStyle=rg(540,G-150,760,'rgba(255,240,170,.95)','rgba(255,220,120,0)');c.fillRect(0,0,W,G);cloud(180,560,1.7,.5);cloud(900,470,1.5,.45);cloud(620,800,1.8,.35);skyline(G,'#7fb0dd',5,null,330);skyline(G,'#3f74ad',11,'rgba(255,245,190,.8)',200);c.fillStyle=lg(0,G,0,H,'#224a78','#081426');c.fillRect(0,G,W,H-G)}
const coin=(x,y,r=74)=>{O(x,y+18,r,'#a86a08',r*.34);c.fillStyle='#c98612';c.fillRect(x-r,y,r*2,18);O(x,y,r,lg(x-r,0,x+r,0,'#ffe27a','#ffb21e','#ffd95c'),r*.34);O(x,y,r*.7,'rgba(180,110,0,.35)',r*.23)};
function worker(x,y,s,t){at(x,y,()=>{O(0,0,90,'rgba(0,0,0,.25)',14);L([[-26,-120],[-30,-8]],'#27406e',38);L([[26,-120],[30,-8]],'#27406e',38);R(-52,-10,50,20,8,'#15181f');R(4,-10,50,20,8,'#15181f');R(-62,-280,124,176,34,lg(-62,0,62,0,'#ffb13b','#f07a18'));c.fillStyle='#f6ff7a';c.fillRect(-62,-220,124,16);c.fillRect(-62,-176,124,16);const a=Math.sin(t*7)*14;L([[-56,-250],[-120,-320+a],[-100,-400+a]],'#f28a22',32);L([[56,-250],[120,-320-a],[100,-400-a]],'#f28a22',32);O(-100,-412+a,20,'#f3bf96');O(100,-412-a,20,'#f3bf96');O(0,-330,56,'#f3bf96',60);c.beginPath();c.arc(0,-344,62,Math.PI,0);c.fillStyle=C.yel;c.fill();R(-76,-350,152,16,8,'#f0b400');O(-18,-322,6,'#222');O(18,-322,6,'#222');c.beginPath();c.arc(0,-310,20,.15,Math.PI-.15);c.fillStyle='#7b1e2b';c.fill()},s)}
function sWage(t){const k=q('K5'),m=q('K5','Mindestlohn'),e=q('K5','14,60'),v=q('K5','Vollzeit'),z=q('K5','120'),g=q('K5','brutto');still('wage',wageBG);
  sv(()=>{c.globalCompositeOperation='lighter';c.translate(W/2,G-150);c.rotate(t*.08);for(let i=0;i<14;i++){c.rotate(TAU/14);P([[0,0],[90,-1300],[-90,-1300]],'rgba(255,245,200,.055)')}});
  kicker('2','DEIN GELD',t,k,['#37d67a','#0a8f5a']);const gr=io((t-m)/(e-m+.4)),n1=4,n2=Math.round(lerp(3,9,gr));
  for(let i=0;i<n1;i++)coin(250,G-10-i*24);for(let i=0;i<n2;i++)coin(790+Math.sin(i)*4,G-10-i*24,98);
  tile(250,G-242,250,150,'BISHER','13,90 €','#5c6b82',(t-m)/.35);worker(790,G-20-n2*24,.74,t);
  if(t>m){const val=lerp(13.9,14.6,gr).toFixed(2).replace('.',',');at(W/2,470,()=>T(val+' €',0,0,150,t>e?C.yel:'#fff',{st:C.ink,lw:26,max:980}),1+.12*Math.max(0,1-Math.abs(t-e-.1)*5));T('MINDESTLOHN PRO STUNDE',W/2,582,38,'#fff',{st:C.ink,lw:12})}
  else T('AB 1. JANUAR',W/2,470,92,'#fff',{st:C.ink,lw:20});
  confetti(t-e,W/2,700,80);if(t>v){at(320,712,()=>{card(-290,-95,580,190,lg(-290,0,290,0,'#0c7d4f','#0a5a6a'),36,40);T(t>z-.1?'+ ca. 120 €':'VOLLZEIT',0,-22,64,C.yel,{max:520});T('brutto im Monat (40 h)',0,48,31,'#fff',{f:'Unb7',w:700,sh:0,max:520})},back((t-v)/.35))}
  for(let i=0;i<14;i++)if(t>g-.2){const u=((t-g+.2)*.8+rnd(i))%1;E('🪙',i%2?440+rnd(i+20)*180:960+rnd(i+20)*100,640+u*560,66,u*9)}
  src('biallo.de, regionalheute.de · Dez. 2026')}

// ---------- ticket / pharmacy ----------
function trainBG(){c.fillStyle=lg(0,0,0,G,'#0d1b3f','#23508a','#6fb1d8');c.fillRect(0,0,W,G);skyline(G-120,'#173a66',21,'rgba(255,225,150,.7)',280);for(let i=0;i<6;i++){R(i*210-10,560,16,480,0,'#33475f')}P([[0,500],[W,440],[W,540],[0,600]],lg(0,440,0,600,'#5b7694','#22364d'));for(let i=0;i<9;i++)L([[i*140,600-i*8],[i*140+90,500-i*6]],'rgba(255,255,255,.18)',6);
  c.fillStyle='#1b2433';c.fillRect(0,G-130,W,130);c.fillStyle=lg(0,G,0,H,'#59677a','#111824');c.fillRect(0,G,W,H-G);c.fillStyle='#f5f7fa';c.fillRect(0,G+26,W,12)}
function sTicket(t){const k=q('K6'),d=q('K6','Deutschlandticket'),e=q('K6','66,80');still('train',trainBG);const x=lerp(1500,-60,out((t-k)/1.3))-((t-k)>1.3?(t-k-1.3)*6:0);
  at(x,G-14,()=>{O(560,6,620,'rgba(0,0,0,.4)',16);c.beginPath();c.moveTo(0,-30);c.bezierCurveTo(10,-180,90,-300,240,-310);c.lineTo(1500,-310);c.lineTo(1500,-30);c.closePath();c.fillStyle=lg(0,-310,0,-30,'#ffffff','#c9d3df');c.fill();c.fillStyle=C.red;c.fillRect(40,-96,1460,44);P([[70,-190],[150,-272],[235,-272],[235,-180]],'#152238');for(let i=0;i<5;i++){R(290+i*230,-272,170,104,18,lg(0,-272,0,-168,'#ffe9a8','#e9b75a'));O(340+i*230,-196,24,'#3a2c3e');O(410+i*230,-190,22,'#27405e')}O(60,-74,14,'#fff');glow(50,-74,200,'rgba(255,245,200,.8)')});
  kicker('2','DEIN GELD',99,0,['#37d67a','#0a8f5a']);const f=(t-e)/.35,sc=f>0&&f<1?Math.abs(Math.cos(f*Math.PI)):1,nw=f>.5;
  if(t>d-.15)at(W/2,640,()=>{c.scale(1,Math.max(.03,sc));sv(()=>{shadow(60,26);c.beginPath();c.roundRect(-410,-170,820,340,34);c.fillStyle=nw?lg(-410,-170,410,170,'#ff5a5f','#a3123a'):lg(-410,-170,410,170,'#23406f','#12223f');c.fill()});for(const s of[-1,1])O(s*410,0,34,'#3d7099');L([[190,-140],[190,140]],'rgba(255,255,255,.5)',5);T('DEUTSCHLANDTICKET',-105,-100,38,'#fff',{sh:0,max:540});T(nw?'66,80 €':'63 €',-105,18,118,nw?C.yel:'#fff',{max:540});T('pro Monat',-105,122,32,'rgba(255,255,255,.85)',{f:'Unb7',w:700,sh:0});for(let i=0;i<7;i++)for(let j=0;j<7;j++)if(rnd(i*9+j)>.42||((i<2||i>4)&&(j<2)))R(228+i*22,-78+j*22,20,20,2,'#fff')},back((t-d+.15)/.4,1.2),-.035+Math.sin(t*2)*.012);
  if(nw)stamp('+3,80 €',800,860,70,'#111a2e',(t-e-.35)/.3,.08);src('biallo.de (Deutsche Bahn), regionalheute.de')}
function pharmBG(){c.fillStyle=lg(0,0,W,G,'#063b3a','#0f7a6b','#07504e');c.fillRect(0,0,W,G);for(let r=0;r<4;r++){const y=560+r*160;for(let i=0;i<13;i++){const h=60+rnd(r*20+i)*60;R(20+i*82,y-h,68,h,8,['#e8f7f4','#ffd9a0','#9fe5ff','#ff9fa8','#d6c4ff'][Math.floor(rnd(r*7+i*3)*5)]);c.fillStyle='rgba(0,40,40,.3)';c.fillRect(30+i*82,y-h*.6,48,8)}R(0,y,W,22,0,lg(0,y,0,y+22,'#d6fff6','#4aa899'))}c.fillStyle='rgba(2,30,32,.5)';c.fillRect(0,0,W,G);c.fillStyle=lg(0,G-60,0,H,'#e9fffa','#5aa79c','#0b2b2c');c.fillRect(0,G-60,W,H-G+60)}
function sPharm(t){const r=q('K6','Rezept'),e=q('K6','7,50'),s=q('K6','statt'),g=q('R4');still('ph',pharmBG);
  glow(900,560,260,'rgba(40,255,140,.8)',.6+.25*Math.sin(t*6));at(900,560,()=>{R(-30,-90,60,180,10,'#3dff9a');R(-90,-30,180,60,10,'#3dff9a')},.8);
  kicker('2','DEIN GELD',99,0,['#37d67a','#0a8f5a']);T('ZUZAHLUNG',W/2-90,470,84,'#fff',{st:C.ink,lw:18,max:800});
  at(W/2-60,840,()=>{sv(()=>{shadow(70,30);P([[300,-190],[380,-240],[380,190],[300,240]],'#b9c7d4')});P([[-300,-190],[-220,-240],[380,-240],[300,-190]],'#fff');R(-300,-190,600,430,6,lg(-300,-190,300,240,'#ffffff','#dfe9f2'));c.fillStyle=lg(-300,0,300,0,C.teal,'#1a7be0');c.fillRect(-300,-190,600,110);T('MEDIKAMENT AUF REZEPT',0,-133,34,'#fff',{sh:0,max:560});
    const p=t>e;if(p)at(0,60,()=>T('7,50 €',0,0,150,C.red,{sh:0,max:540}),lerp(1.8,1,out((t-e)*5)));else T('5 €',0,60,150,'#26344d',{sh:0});if(p){T('vorher mind. 5 €',0,185,38,'#5c6b82',{f:'Unb7',w:700,sh:0});}else T('mindestens',0,185,38,'#5c6b82',{f:'Unb7',w:700,sh:0})},back((t-q('K6','Und'))/.45,1.1),Math.sin(t*2)*.015);
  if(t>e)for(let i=0;i<14;i++){const u=(t-e)*1.1-rnd(i)*.5;if(u>0&&u<1.7)at(480+(rnd(i+3)-.5)*1100*u,760-900*u+1000*u*u,()=>{R(-40,-17,80,34,17,'#fff');R(-40,-17,40,34,[17,0,0,17],i%2?C.red:C.teal)},1,u*8+i)}
  src('biallo.de, regionalheute.de · i. d. R., max. 15 €')}

// ---------- new year ----------
function nyBG(){c.fillStyle=lg(0,0,0,G,'#050823','#1a1450','#4a1f6e');c.fillRect(0,0,W,G);skyline(G,'#20164f',31,'rgba(255,205,120,.5)',240);
  at(880,G,()=>{const f='#0d0a2b';P([[-12,-120],[12,-120],[5,-560],[-5,-560]],f);O(0,-430,44,f);R(-3,-680,6,130,2,f);c.fillStyle='#ff5b7a';for(let i=-3;i<4;i++)c.fillRect(i*12-3,-434,6,6)},1.05);
  at(330,G,()=>{const f='#0b0826';c.fillStyle=f;c.fillRect(-230,-250,460,56);c.fillRect(-250,-200,500,18);for(let i=0;i<6;i++)c.fillRect(-222+i*83,-190,30,190);c.fillRect(-90,-292,180,46);O(0,-310,34,f,26);for(const k of[-40,-14,14,40])O(k,-300,14,f,24)});
  c.fillStyle=lg(0,G,0,H,'#0d0a2e','#04040f');c.fillRect(0,G,W,H-G)}
const FWS=[[250,560,C.yel],[820,470,C.teal],[540,640,C.red],[160,800,'#b48cff'],[930,760,C.org],[420,460,'#7ad7ff'],[700,860,C.grn],[300,700,'#ff8ad4']];
const sky=(t,d=1)=>FWS.forEach(([x,y,col],i)=>{const per=2.1,u=(t/per+i*.37)%1,n=Math.floor(t/per+i*.37);const xx=x+(rnd(n*5+i)-.5)*160;if(u<.22)L([[xx,G-(G-y)*u/.22],[xx,G-(G-y)*Math.max(0,u/.22-.12)]],'#ffe9b0',5);else burst(xx,y,(u-.22)/.78,col,52,(230+90*rnd(i+n))*d,i+n)});
function sNY(t){const k=q('K7'),d=q('K7','Dienstag'),z=q('K7','Zünden'),d31=q('K7','31.'),d1=q('K7','1.'),b=q('K7','Wer'),e=q('K7','50.000');still('ny',nyBG);stars(t,70,700);sky(t);reflect(G,420,.4);
  kicker('3','SILVESTER',t,k,['#b14dff','#5a1fd1']);
  if(t>d-.2&&t<b){c.fillStyle='rgba(5,4,25,.35)';c.fillRect(0,380,W,860);T(t<z?'KAUFEN':'ZÜNDEN',W/2,480,110,t<z?C.teal:C.yel,{st:C.ink,lw:22});const buy=t<z;
    [['DI','29.'],['MI','30.'],['DO','31.'],['FR','1.']].forEach(([w,n],i)=>{const ok=buy?i<3:(i==2&&t>d31)||(i==3&&t>d1),x=171+i*246,p=(t-d+.2-i*.1)/.35;if(ok)glow(x,740,230,buy?'rgba(25,211,189,.8)':'rgba(255,190,50,.9)',.8);tile(x,740,220,270,w,n,ok?(buy?C.teal2:'#f08a00'):'#6a7288',p,{r:Math.sin(t*3+i)*.02,nc:ok?'#141a2a':'#9aa3b5'});if(p>1){if(ok)E(buy?'🛒':'🎆',x,935,92);else if(!buy&&i<2)xmark(x,745,.95,(t-z-.2-i*.12)/.4)}});
    T('Kategorie F2 · ab 18 Jahren · Verbotszonen beachten',W/2,1085,31,'#fff',{f:'Inter',w:700})}
  if(t>=b){const boo=q('K7','böllert');T('ZU FRÜH GEBÖLLERT?',W/2,480,72,'#fff',{st:C.ink,lw:18,max:900});at(W/2,770,()=>{card(-330,-200,660,400,lg(0,-200,0,200,'#fffdf4','#e9e0c8'),18,60);T('BUSSGELD',0,-125,62,'#222b3d',{sh:0});for(let i=0;i<4;i++)R(-270,-60+i*48,[540,470,510,330][i],16,8,'#c9c0a8')},back((t-boo)/.4,1.2),-.05);if(t>boo)burst(W/2,770,(t-boo)/.9,C.org,60,520,3);stamp('BIS 50.000 €',W/2,840,96,C.red,(t-e)/.3,-.1,'theoretisch möglich')}
  src('drohnen.de, om-online.de · örtliche Regeln prüfen')}
function sIllegal(t){const k=q('K8')-.1,ce=q('K8','CE-'),f=q('K8','Finger'),j=q('K8','3');c.fillStyle=lg(0,0,0,H,'#1a0510','#5a0b1c','#16040b');c.fillRect(0,0,W,H);for(let i=0;i<16;i++)sv(()=>{c.globalAlpha=.06;c.translate(W/2,780);c.rotate(i/16*TAU+t*.15);P([[0,0],[1400,-130],[1400,130]],C.red)});kicker('3','SILVESTER',99,0,['#b14dff','#5a1fd1']);
  const sh=t>ce?Math.sin(t*50)*3:0;glow(W/2,800,560,'rgba(255,60,30,.55)',.7+.2*Math.sin(t*9));
  at(W/2+sh,830,()=>{sv(()=>{shadow(70,30);R(-330,-120,600,240,30,lg(0,-120,0,120,'#ff6a55','#c4121f','#6e0713'))});R(-330,-120,56,240,[30,0,0,30],'#ffd23f');R(214,-120,56,240,[0,30,30,0],'#ffd23f');c.fillStyle='rgba(255,255,255,.3)';c.fillRect(-270,-92,480,16);T('KRAWUMM',-30,-6,74,'#fff',{max:440});T('???',-30,72,44,C.yel,{sh:0});
    c.beginPath();c.moveTo(270,0);c.bezierCurveTo(350,-10,340,-130,410,-150);c.strokeStyle='#d9c9a0';c.lineWidth=14;c.stroke();glow(410,-150,150,'rgba(255,220,100,1)');for(let i=0;i<22;i++){const u=(t*3+rnd(i))%1,a=rnd(i+4)*TAU;O(410+Math.cos(a)*110*u,-150+Math.sin(a)*110*u+50*u*u,5*(1-u)+1,i%2?'#fff':C.yel)}},back((t-k+.05)/.4,1.3),-.12+Math.sin(t*3)*.02);
  if(t<j-.3)T(t<ce?'BÖLLER AUS DEM AUSLAND?':t<f?'KEIN CE-ZEICHEN?':'FINGER WEG!',W/2,490,t<f?76:104,t<f?'#fff':C.yel,{st:C.ink,lw:20,max:900});
  if(t>ce-.1&&t<j){at(lerp(300,W/2-30,out((t-ce)/.6)),850,()=>{sv(()=>{shadow(40,16);L([[110,110],[230,230]],'#3a2a22',44)});O(0,0,150,'rgba(210,240,255,.92)');c.strokeStyle='#e9eef7';c.lineWidth=22;c.beginPath();c.arc(0,0,150,0,TAU);c.stroke();T('CE',0,4,120,'#9aa6b8',{sh:0});xmark(0,0,1.25,(t-ce-.35)/.4)},back((t-ce+.1)/.35))}
  if(t>j-.35){const y=lerp(-900,0,out((t-j+.35)/.35));for(let i=0;i<9;i++)R(50+i*122-14,y+400,28,800,8,lg(50+i*122-14,0,50+i*122+14,0,'#e2e8f0','#5f6b7c'));R(0,y+400,W,30,4,'#8b97a8');R(0,y+1160,W,30,4,'#8b97a8');stamp('BIS 3 JAHRE',W/2,790,104,C.red,(t-j)/.3,-.08,'Haft im Extremfall')}
  src('§ 40 SprengG · mandati.de')}

// ---------- darmstadt ----------
const LO=5.8,LA=55.1,MS=128;const gp=([x,y])=>[(x-LO)*MS*.64+100,(LA-y)*MS+200];
function mapBG(){c.fillStyle=rg(540,700,1300,'#14315e','#050a1c');c.fillRect(0,0,W,H);DATA.geo.forEach(g=>g.p.forEach(p=>{sv(()=>{shadow(0,14,'#04101f');P(p.map(gp),'#0a2b4a')})}));DATA.geo.forEach(g=>g.p.forEach(p=>P(p.map(gp),g.n==='Hessen'?lg(200,600,400,900,'#ffb04d','#e8562e'):lg(100,200,800,1100,'#1fa99b','#145c86'),'rgba(255,255,255,.55)',g.n==='Hessen'?4:2.5)))}
function sMap(t){const k=q('K9'),d=q('K9','Darmstadt');c.fillStyle='#050a1c';c.fillRect(0,0,W,H);const [px,py]=gp([8.65,49.87]),z=lerp(1.05,2.6,io((t-k-.3)/2.6));at(W/2,lerp(760,820,io((t-k)/2)),()=>{const f=io((t-k-.2)/2);c.translate(-lerp(470,px,f),-lerp(640,py,f));still('map',mapBG)},z);snow(t,70,.6);
  if(t>d-.05){const p=(t-d+.05)/.35,x=W/2,y=820;for(let i=0;i<3;i++){const u=(t*.9+i/3)%1;c.strokeStyle=`rgba(255,255,255,${1-u})`;c.lineWidth=6;c.beginPath();c.ellipse(x,y,u*230,u*90,0,0,TAU);c.stroke()}at(x,y-(1-out(p))*500,()=>{sv(()=>{shadow(30,16);c.beginPath();c.moveTo(0,0);c.bezierCurveTo(-30,-60,-78,-92,-78,-146);c.arc(0,-146,78,Math.PI,0);c.bezierCurveTo(78,-92,30,-60,0,0);c.fillStyle=lg(-78,-220,78,0,'#ff6a6f','#c4122f');c.fill()});O(0,-146,38,'#fff')},1.1);pill('DARMSTADT',x,930,60,'#fff','#111a2e',(t-d-.2)/.3)}
  kicker('4','ABSURD!',t,k,['#ff4fa0','#c2185b']);if(t>q('K9','Weihnachten'))pill('25. Dezember · 3 Uhr nachts',W/2,1080,38,'#111a2e','#fff',(t-q('K9','Weihnachten'))/.3)}
function houseBG(){c.fillStyle=lg(0,0,0,G,'#040a22','#12265a','#2d4a86');c.fillRect(0,0,W,G);O(850,420,70,'#fff6d8');glow(850,420,330,'rgba(255,245,210,.55)');for(let i=0;i<8;i++){const x=i*160-30,h=200+rnd(i)*180;P([[x-90,G],[x,G-h],[x+90,G]],'#0a1c3c');P([[x-40,G-h*.6],[x,G-h],[x+40,G-h*.6]],'#c9dcf5')}
  sv(()=>{shadow(80,0);R(230,G-430,620,430,0,lg(230,0,850,0,'#8a5a50','#4a2d3a'))});for(let y=0;y<14;y++)for(let x=0;x<10;x++)if(rnd(x*7+y*13)>.6){c.fillStyle='rgba(0,0,0,.12)';c.fillRect(236+x*62,G-425+y*31,54,24)}
  P([[180,G-420],[540,G-700],[900,G-420]],'#2b2036');c.beginPath();c.moveTo(165,G-405);c.quadraticCurveTo(340,G-600,540,G-722);c.quadraticCurveTo(740,G-600,915,G-405);c.quadraticCurveTo(880,G-420,850,G-428);c.lineTo(540,G-672);c.lineTo(228,G-426);c.quadraticCurveTo(200,G-400,165,G-405);c.fillStyle=lg(0,G-720,0,G-400,'#fff','#bcd2f2');c.fill();R(690,G-690,70,150,4,'#5b3b42');R(680,G-706,90,28,14,'#fff');
  R(486,G-190,108,190,[54,54,0,0],'#2d5a48');O(540,G-120,34,'#1c7a44');O(540,G-120,18,'#2d5a48');c.fillStyle=lg(0,G,0,H,'#dfeaff','#7f97c6','#101a36');c.fillRect(0,G,W,H-G)}
const WIN=[[300,G-370],[470,G-370],[640,G-370],[300,G-190],[660,G-190]];
function houseWin(t,b){WIN.forEach(([x,y],i)=>{const w=120,h=130;R(x-8,y-8,w+16,h+16,6,'#e8e2d6');R(x,y,w,h,2,'#0b1226');sv(()=>{c.beginPath();c.rect(x,y,w,h);c.clip();const cy=(t*.75+i*.31)%1.5;if(i===Math.floor(t*1.15)%5||i===(Math.floor(t*1.15)+1)%5){const lx=x+((t*150)%(w+80))-40;c.fillStyle=rg(lx,y+80,120,'rgba(255,246,190,1)','rgba(255,220,110,.12)');c.fillRect(x,y,w,h)}});L([[x+w/2,y],[x+w/2,y+h]],'#e8e2d6',7);L([[x,y+h/2],[x+w,y+h/2]],'#e8e2d6',7);R(x-12,y+h+2,w+24,16,8,'#fff')});
  for(let i=0;i<26;i++){const x=226+i*25,y=G-408+Math.abs(Math.sin(i*.9))*20,col=[C.red,C.yel,C.teal,'#7ab8ff'][(i+Math.floor(t*3))%4];O(x,y,7,col);glow(x,y,34,col,.6)}}
const cop=(x,y,s,t,ph=0)=>at(x,y,()=>{O(0,0,70,'rgba(0,0,0,.3)',12);L([[-18,-110],[-24,-6]],'#0f1b3a',32);L([[18,-110],[24,-6]],'#0f1b3a',32);R(-52,-262,104,170,28,lg(-52,0,52,0,'#27448a','#12214a'));R(-52,-196,104,20,0,'#e6f53a');at(0,-222,()=>T('POLIZEI',0,0,17,'#fff',{sh:0}),Math.sign(s),0,1);const a=Math.sin(t*3+ph)*10;L([[44,-236],[96,-190],[140,-214+a]],'#1c3270',28);R(134,-228+a,50,18,6,'#111');sv(()=>{c.globalCompositeOperation='lighter';P([[184,-228+a],[520,-330+a*3],[520,-110+a*3],[184,-212+a]],lg(184,0,520,0,'rgba(255,250,210,.6)','rgba(255,250,210,0)'))});O(0,-304,42,'#f0bd95',46);R(-48,-352,96,34,14,'#14224a');R(-10,-326,66,12,6,'#0a1228');O(0,-340,9,C.yel)},s,0,Math.abs(s));
function sHouse(t,st0){const st=st0??q('K9','Polizei')-.1;still('house',houseBG);at(0,0,()=>houseWin(t));const p=(t-st)/.8,fl=Math.floor(t*7)%2;
  if(p>0){sv(()=>{c.globalCompositeOperation='lighter';c.fillStyle=fl?'rgba(20,70,255,.20)':'rgba(40,120,255,.07)';c.fillRect(0,0,W,H)});cop(130,G+16,1,t);cop(960,G+16,-1,t,2);car(lerp(-500,215,out(p)),G+120,.86,t,{police:1,body:['#f4f7fb','#b9c5d6'],rot:p<1?p*20:0});car(lerp(1600,875,out(p-.15)),G+120,-.86,t,{police:1,body:['#f4f7fb','#b9c5d6'],ph:1,light:1})}
  snow(t,110)}
function sDar(t){const a=q('K9','Lichter'),b=q('K9','Polizei'),u=q('K9','umstellt');at(W/2,900,()=>{c.translate(-W/2,-900);sHouse(t)},lerp(1.28,1.02,io((t-b+.4)/1)));kicker('4','ABSURD!',99,0,['#ff4fa0','#c2185b']);if(t>a-.1&&t<b)T('LICHTER IM HAUS?',W/2,470,82,C.yel,{st:C.ink,lw:20,max:900});if(t>=u)T('HAUS UMSTELLT!',W/2,470,92,'#fff',{st:'#0b3fae',lw:22,max:900});src('Polizeipräsidium Südhessen, hessenschau.de')}
function roomBG(){c.fillStyle=lg(0,0,0,G,'#141a3a','#2a2550');c.fillRect(0,0,W,G);for(let i=0;i<12;i++){c.fillStyle='rgba(255,255,255,.025)';c.fillRect(i*96,0,48,G-120)}R(120,540,250,180,6,'#5a4630');R(134,554,222,152,2,lg(134,554,356,706,'#355c8f','#d98a6a'));
  R(90,G-330,470,210,46,'#5b3a78');R(60,G-250,120,150,40,'#6d4790');R(470,G-250,120,150,40,'#6d4790');R(150,G-230,350,70,24,'#7c54a3');c.fillStyle=lg(0,G-120,0,H,'#6a4636','#2a1a22','#0c0810');c.fillRect(0,G-120,W,H);for(let i=0;i<9;i++)L([[540+(i-4)*110,G-120],[540+(i-4)*330,H]],'rgba(0,0,0,.25)',5);O(560,G+40,470,'#8d2f45',95);O(560,G+40,420,'#b4485a',78);
  for(let i=0;i<4;i++)P([[850-190+i*28,G-130-i*130],[850,G-420-i*110],[850+190-i*28,G-130-i*130]],lg(650,0,1050,0,'#0f6b45','#07402f'));R(825,G-135,50,60,4,'#4a2d1d');[[700,G-110,'#e8364a'],[930,G-100,'#19b3d3']].forEach(([x,y,k])=>{R(x-50,y-20,100,80,6,k);c.fillStyle=C.yel;c.fillRect(x-8,y-20,16,80)})}
function robot(x,y,s,t,hero){at(x,y,()=>{O(0,34,190,'rgba(0,0,0,.45)',26);if(!hero){sv(()=>{c.globalCompositeOperation='lighter';const d=Math.sin(t*.9)>0?1:-1;for(const k of[-26,26])P([[d*150,k*.3-6],[d*820,-230+k*4],[d*820,120+k*3],[d*150,k*.3+12]],lg(d*150,0,d*820,0,'rgba(255,248,205,.5)','rgba(255,248,205,0)'))})}
  R(-180,-34,360,66,33,lg(0,-34,0,32,'#4a5468','#151a26'));O(0,-34,180,lg(-180,-80,180,10,'#f6f9fd','#a9b4c6'),50);O(0,-40,118,'rgba(90,105,130,.28)',30);O(0,-62,40,'#1a2232',14);R(-40,-84,80,22,10,'#2c374d');O(0,-84,40,'#46546f',12);O(14,-86,7,'#ff3b4e',4);glow(14,-86,60,'rgba(255,60,80,.9)',.6+.4*Math.sin(t*9));
  for(const k of[-1,1]){O(k*62,-4,24,'#fff',23);O(k*62+Math.sin(t*2)*7,-2,11,'#0b1020');glow(k*62,-4,80,'rgba(255,245,190,.7)',.7)}c.beginPath();c.arc(0,6,16,.2,Math.PI-.2);c.strokeStyle='#fff';c.lineWidth=5;c.stroke();for(const k of[-1,1])at(k*170,26,()=>{for(let i=0;i<4;i++)L([[0,0],[Math.cos(i*TAU/4+t*22)*34,Math.sin(i*TAU/4+t*22)*9]],'#cfd8e6',4)})},s)}
function sRoom(t){const s=q('K9','schaut'),e=q('K9','einen'),h=q('R6'),n=q('K10'),w=q('K10','weitergesaugt');still('room',roomBG);for(let i=0;i<30;i++){const a=i/30,x=850+Math.sin(i*2.4)*(170-a*140),y=G-150-a*620,col=[C.red,C.yel,C.teal,'#ff8ad4'][(i+Math.floor(t*2.5))%4];O(x,y,9,col);glow(x,y,46,col,.7)}E('⭐',850,G-775,90);glow(850,G-775,170,'rgba(255,220,100,.8)');
  const rx=540+Math.sin(t*.9+1.2)*250*(t>h&&t<n?.0:1);robot(rx,G+10,t>e?1.25:1.05,t);for(let i=0;i<10;i++){const u=(t*1.4+rnd(i))%1;O(rx-Math.cos(t*.9+1.2)*(220+90*(1-u)),G+20+rnd(i+2)*24,5*(1-u),'rgba(255,255,255,.5)')}
  const fr=1-io((t-e+.1)/.5);if(fr>0){sv(()=>{c.globalAlpha=1;const g=lerp(700,0,fr);c.fillStyle='#0a0f22';for(const[x,y,a,b]of[[0-g,0,90,H],[W-90+g,0,90,H],[0,-g,W,390],[0,1235+g,W,H]])c.fillRect(x,y,a,b);c.fillStyle='#e8e2d6';c.fillRect(W/2-14,390,28,860*fr);c.fillRect(60-g,390,30,860);c.fillRect(W-90+g,390,30,860);
    for(const[x,k]of[[250,1],[830,-1]])at(x,1330+g*1.3,()=>{O(0,-250,125,'#0a1330',130);R(-150,-380,300,100,40,'#0d1a42');R(-190,-150,380,500,90,'#0b1636')})});const f2=Math.floor(t*7)%2;c.fillStyle=f2?'rgba(20,70,255,.14)':'rgba(0,0,0,0)';c.fillRect(0,0,W,H)}
  kicker('4','ABSURD!',99,0,['#ff4fa0','#c2185b']);
  if(t>e&&t<n)T('SAUGROBOTER!',W/2,470,104,C.yel,{st:C.ink,lw:22,max:900});if(t>h&&t<n){E('🚨',180,650,130,Math.sin(t*9)*.2);pill('Hände hoch!',360,790,46,'#fff','#111a2e',(t-h)/.3,-.05)}
  if(t>=n){T('TATVERDÄCHTIGER',W/2,450,70,'#fff',{st:C.ink,lw:18,max:940});stamp('SAUGT WEITER',W/2,640,84,'#0c9a57',(t-w+.1)/.3,-.07,'kein Einbruch, nur Staub')}
  src('Polizeipräsidium Südhessen, hessenschau.de')}

// ---------- title + call to action ----------
function studio(t){c.fillStyle=lg(0,0,0,H,'#071a3a','#0b4a63','#06101f');c.fillRect(0,0,W,H);sv(()=>{c.globalCompositeOperation='lighter';for(let i=0;i<7;i++){const x=W/2+Math.sin(t*.5+i*1.7)*420;P([[W/2+(i-3)*170,-20],[x-140,1300],[x+140,1300]],lg(0,0,0,1300,i%2?'rgba(255,138,60,.25)':'rgba(25,211,189,.28)','rgba(0,0,0,0)'))}});at(W/2,700,()=>{for(let i=0;i<4;i++){c.strokeStyle=`rgba(80,240,220,${.32-i*.06})`;c.lineWidth=3;c.beginPath();c.arc(0,0,320+i*90,t*.4*(i%2?1:-1)+i,t*.4*(i%2?1:-1)+i+4.4);c.stroke()}});for(let i=0;i<50;i++){const y=(rnd(i)*1500-t*40*(1+rnd(i+3))+4500)%1500;O(rnd(i+70)*W,y,1.5+rnd(i)*3,'rgba(160,255,240,.6)')}}

// ---------- v2: open-loop hook, menu, comment duel ----------
const REACT=[['H2','😱'],['R2','🤔'],['R4','😩'],['R6','😂'],['E2','😡']];
const PUNCH=[['H1','ist',1.3],['H2','^',.8],['H3','Schluss',.8],['H3','Geld',.8],['K3','weg',1],['K3','6.',1],['K4','Tage',1],['K4','8,50',1],['K5','14,60',1.2],['K6','66,80',1.2],['K6','7,50',1.2],['K7','50.000',1.3],['K8','Finger',.8],['K8','3',1.4],['K9','umstellt',.8],['K9','einen',1.4],['E1','^',1],['E1','F',1],['E1','A',1],['E2','A!',1.4],['E3','Name',.7]].map(([l,w,a])=>[q(l,w),a]);
function mystery(t,h0,head,big,tb){ // the dark house; something with glowing eyes is moving behind the glass
  const z=1.02+.5*io((t-h0)/4.4);at(W/2,1010,()=>{c.translate(-W/2,-1010);sHouse(t,h0-1.6);
    const ey=(x,y,s)=>{glow(x,y,70*s,'rgba(255,240,150,.9)');for(const k of[-1,1])at(x+k*17*s,y,()=>{O(0,0,10,'#fff6b0',(t*.7)%1<.06?1:11);O(Math.sin(t*2.3)*3,0,4,'#231')},s)};const n=Math.floor((t-h0)*.8)%3,[wx,wy]=WIN[[3,1,4][n]];ey(wx+30+((t-h0)*48)%60,wy+88,1.25);
    glow(540,G-95,260,'rgba(255,210,63,.75)',.6+.3*Math.sin(t*7));at(540,G-100,()=>T('?',0,0,190,C.yel,{st:C.ink,lw:20}),1+.07*Math.sin(t*7))},z);
  const v=.35+.25*Math.sin(t*6);c.fillStyle=lg(0,0,0,H,`rgba(200,10,40,${v*.35})`,'rgba(0,0,0,0)',`rgba(20,60,255,${v*.4})`);c.fillRect(0,0,W,H);
  T(head,W/2,325,68,'#fff',{st:C.ink,lw:20,max:900});if(t>=tb)at(W/2,460,()=>T(big,0,0,126,C.yel,{st:C.ink,lw:26,max:930}),lerp(1.45,1,out((t-tb)*6)),-.025+Math.sin(t*24)*.006*Math.max(0,1-(t-tb)*1.4))}
function sHookA(t){const u=q('H1','Und');mystery(t,0,'POLIZEI UMSTELLT HAUS','WER IST DA DRIN?!',t<u?-1:u);if(t<u)pill('3 Uhr nachts · Darmstadt',W/2,590,38,'#fff','#111a2e',1,-.02)}
function sMenu(t){const k=q('H3'),e=q('H3','Erst'),m=q('H3','Geld');studio(t);
  if(t<e){at(W/2,760,()=>{glow(0,0,520,'rgba(255,79,160,.6)');card(-330,-300,660,600,lg(-330,-300,330,300,'#ff4fa0','#3a0f4e'),60,70);E('🔒',0,-85,270,Math.sin(t*16)*.07);T('AM SCHLUSS',0,140,76,'#fff',{max:580});T('Wer war im Haus?',0,225,36,C.yel,{f:'Unb7',w:700,sh:0})},back((t-k+.05)/.3))}
  else{T('AB FREITAG',W/2,380,66,'#fff',{st:C.ink,lw:18});at(W/2,500,()=>T('KOSTET ES DICH!',0,0,96,C.red,{st:'#fff',lw:18,max:1000}),lerp(1.4,1,out((t-e)*5)));
    [['⛽','SPRIT',C.org],['💊','REZEPT',C.grn],['🎟️','TICKET','#3aa0ff'],['🎆','BÖLLER','#a05bff']].forEach(([em,n,col],i)=>{const p=(t-e-.1-i*.14)/.28;if(p>0)at(290+(i%2)*500,755+Math.floor(i/2)*275,()=>{card(-215,-120,430,240,lg(-215,-120,215,120,col,'#101a34'),36,40);E(em,0,-28,118);T(n,0,76,44,'#fff',{sh:6,max:380})},back(p),Math.sin(t*4+i)*.02)});
    if(t>m)for(let i=0;i<16;i++){const u=(t-m)*1.1+rnd(i)*.9-.5;if(u>0)E('💸',i%2?30+rnd(i+31)*50:1000+rnd(i+31)*50,300+u*900,90,Math.sin(u*8+i)*.5)}}}
const NAMES=['SAUGUSTUS','KRÜMELATOR','SIR SAUGALOT','STAUBI'];
function sDuel(t){const k=q('E1'),f=q('E1','F'),a=q('E1','A'),r=q('E2'),ra=q('E2','A!'),r3=q('E1','Fünf');studio(t);
  if(t<f){at(W/2,t<r3?700:470,()=>T('JETZT DU!',0,0,t<r3?160:110,'#fff',{st:C.red,lw:28,max:1000}),lerp(1.7,1,out((t-k)*5)));
    if(t>r3){for(let i=1;i<=5;i++)tile(105+i*145+0,760,132,190,'JAN',String(i),C.red,(t-r3-(i-1)*.07)/.25,{r:Math.sin(t*7+i)*.04});const o1=q('E1','Rabatt'),o2=q('E1','Deckel');if(t>o1)pill('KEIN RABATT',300,980,42,C.red,'#fff',(t-o1)/.25);if(t>o2)pill('KEIN DECKEL',780,980,42,C.red,'#fff',(t-o2)/.25)}}
  else{T('SCHREIB NUR 1 BUCHSTABEN',W/2,375,58,'#fff',{st:C.ink,lw:16,max:980});
    c.fillStyle=lg(0,0,0,1200,'rgba(25,211,189,.25)','rgba(25,211,189,.02)');c.fillRect(0,440,W/2,760);c.fillStyle=lg(0,0,0,1200,'rgba(255,59,78,.3)','rgba(255,59,78,.02)');c.fillRect(W/2,440,W/2,760);
    const v=(x,p,cols,L1,n,em,hot)=>{if(p<=0)return;at(x,765,()=>{glow(0,0,420,cols[2],hot?1:.65);card(-235,-270,470,540,lg(0,-270,0,270,cols[0],cols[1]),60,64);T(L1,0,-55,300,'#fff',{sh:30});T(n,0,165,64,C.yel,{max:400});E(em,170,-215,120,Math.sin(t*5+x)*.2)},back(p)*(hot?1.1+.04*Math.sin(t*16):1+.02*Math.sin(t*6+x)),x<500?-.04:.04)};
    v(280,(t-f+.05)/.28,['#2ff0c8','#07776f','rgba(25,211,189,.8)'],'F','FAIR','👍',0);v(800,(t-a+.05)/.28,['#ff6a72','#9c1030','rgba(255,60,80,.8)'],'A','ABZOCKE','😡',t>ra);
    if(t>a)at(W/2,765,()=>{O(0,0,74,'#fff');T('VS',0,3,56,C.ink,{sh:0})},back((t-a)/.25));if(t>ra)burst(800,765,(t-ra)/.9,C.red,60,460,4);
    if(t>a+.4)pill('Deine Antwort in die Kommentare 👇',W/2,1115,36,'#fff','#111a2e',(t-a-.4)/.3)}}
function sName(t){const k=q('E3'),d=q('E3','Der'),n=q('E3','Name'),g=q('E3','Folge');studio(t);
  T('WIE HEISST DEIN',W/2,360,72,'#fff',{st:C.ink,lw:18});T('SAUGROBOTER?',W/2,475,112,C.yel,{st:C.ink,lw:24,max:1000});
  glow(W/2,960,520,'rgba(25,211,189,.45)');robot(W/2+Math.sin(t*2.2)*26,985,1.45*back((t-k+.05)/.35),t,1);
  const nt=Math.max(0,t-k)/.72,i=Math.floor(nt)%NAMES.length,u=nt%1,nm=NAMES[i].slice(0,Math.ceil(NAMES[i].length*cl(u*2)));
  at(W/2,725,()=>{sv(()=>{shadow(40,16);R(-400,-85,800,170,26,'#fff')});R(-400,-85,800,46,[26,26,0,0],C.red);T('HALLO, ICH HEISSE',0,-61,27,'#fff',{sh:0});T(nm+(t*3%1<.5?'|':' '),0,26,74,C.ink,{sh:0,max:740})},back((t-k-.1)/.3),Math.sin(t*2)*.02);
  if(t>d)pill('🏆 Lustigster Name = nächste Folge',W/2,1130,37,C.yel,'#111a2e',(t-d)/.3);
  if(t>n)for(let j=0;j<12;j++){const w=((t-n)*.7+rnd(j))%1;sv(()=>{c.globalAlpha=1-w;E(['💬','😂','❤️','🏆'][j%4],j%2?70+rnd(j)*90:920+rnd(j)*100,1180-w*760,82)})}
  confetti(t-g,W/2,900,70)}

// ---------- timeline ----------
const S=[[0,sHookA],[q('H3')-.1,sMenu],[q('K3')-.1,sGas1],[q('R2')-.05,sGap],[q('K5')-.1,sWage],[q('K6')-.05,sTicket],[q('K6','Und')-.12,sPharm],[q('K7')-.1,sNY],[q('K8')-.1,sIllegal],[q('K9')-.1,sMap],[q('K9','Ein')-.12,sDar],[q('K9','schaut')-.1,sRoom],[q('E1')-.1,sDuel],[q('E3')-.1,sName],[DATA.dur-.27,t=>sHookA(t-DATA.dur+.27)]];
const MOOD=[['H2','shock'],['E2','shock'],['R2','sus'],['R4','sad'],['R6','']];
const CUT=[0,q('K3')-.1,q('K5')-.1,q('K7')-.1,q('K9')-.1,q('E1')-.1,DATA.dur];
function hud(t){c.fillStyle=lg(0,0,0,260,'rgba(4,8,24,.75)','rgba(4,8,24,0)');c.fillRect(0,0,W,260);
  T('HEISST FÜR DICH',60,150,40,'#fff',{a:'left',sh:10});T(DATA.cfg.date+' · NEWS',60,200,27,C.teal,{a:'left',f:'Unb7',w:700,sh:8});
  const h=q('H3','Erst'),z=q('K9');if(t>h&&t<z)pill('🔒 Wer war im Haus?',850,203,23,'rgba(255,79,160,.92)','#fff',(t-h)/.3,Math.sin(t*2.5)*.02);let i=CUT.findIndex((x,k)=>t>=x&&t<CUT[k+1]);if(i<0)i=5;for(let k=0;k<6;k++){const w=62,x=590+k*70;R(x,160,w,12,6,'rgba(255,255,255,.28)');if(k<i)R(x,160,w,12,6,C.teal);else if(k===i)R(x,160,Math.max(12,w*pr(t,CUT[k],CUT[k+1]-CUT[k])),12,6,C.org)}}
function captions(t){const l=DATA.lines.find(l=>t>=l.start-.05&&t<l.end+.05);if(!l)return;const g=[];let cur=[];l.words.forEach((w,i)=>{cur.push(w);const len=cur.map(x=>x[0]).join(' ').length;const nx=l.words[i+1];if(!nx||/[.!?:,]$/.test(w[0])&&!/^\d+\.$/.test(w[0])||len+nx[0].length>19){g.push(cur);cur=[]}});
  let k=g.findIndex((x,i)=>!g[i+1]||t<g[i+1][0][1]);const ws=g[k];const col=l.who==='klaus'?C.org:C.teal;c.font='900 58px Unb';const sp=20;let tw=ws.reduce((a,w)=>a+c.measureText(w[0]).width+sp,-sp);const sc=Math.min(1,960/tw)*lerp(.88,1,out((t-ws[0][1])*9));at(W/2,lerp(1482,1300,stage(t)),()=>{let x=-tw/2;ws.forEach((w,i)=>{c.font='900 58px Unb';const m=c.measureText(w[0]).width,on=t>=w[1]-.03&&(!ws[i+1]||t<ws[i+1][1]-.03);if(on)R(x-12,-46,m+24,92,20,col);T(w[0],x+m/2,3,58,'#fff',{st:on?null:C.ink,lw:16,sh:on?4:10});x+=m+sp})},sc)}
const END=DATA.dur-.36;
const VIS={klaus:[[q('H3'),q('H3','$')],[q('K3'),q('K3','endet')],[q('K4','Heißt'),q('K4','$')],[q('K5'),q('K5','Der')],[q('K6'),q('K6','kostet')],[q('K7'),q('K7','Ab')],[q('K8','Finger'),q('K8','drohen')],[q('K9'),q('K9','Weihnachten')],[q('K10')+.14,q('K10','$')],[q('E1'),END]],
  rafael:[...['H2','R2','R4','R6'].map(l=>[q(l),q(l,'$')]),[q('E1','Fünf'),END]]};
const vis=(w,t)=>VIS[w].reduce((m,[a,b])=>Math.max(m,Math.min(pr(t,a-.12,.22),1-pr(t,b,.2))),0);
const stage=t=>io(Math.max(vis('klaus',t),vis('rafael',t)));
function hosts(t){const duo=t>q('E1')-.12,sp=id=>io(DATA.lines.reduce((a,l)=>l.who===id?Math.max(a,Math.min(pr(t,l.start-.15,.2),1-pr(t,l.end,.25))):a,0)),v=stage(t);
  c.fillStyle=lg(0,1330,0,H,'rgba(4,8,24,0)',`rgba(4,8,24,${.45+.35*v})`,'rgba(4,8,24,.95)');c.fillRect(0,1330,W,H-1330);
  const md=MOOD.find(([l])=>t>=q(l)-.1&&t<q(l,'$')+.45),draw=(w,x)=>{const a=vis(w,t);if(a<=0)return;const K=w==='klaus',k=sp(w),e=back(a,1.3),s=duo?.92+k*.2:(K?1.16:1.42)+k*.04,y=(duo?1632:K?1590:1625)+(1-e)*640;
      host(w,x,y,s,t,{talk:k,look:duo?(K?1:-1)*(k>.4?.1:.9):0,mood:!K&&md?md[1]:'',arm:!K&&(t>q('E2')&&t<q('E2','$'))?1:undefined});
      if(!duo)pill(K?'KLAUS':'RAFAEL',K?800:270,1700,36,K?'#e8641f':'#0b9488','#fff',a,K?-.03:.03)};
  if(sp('klaus')>sp('rafael')){draw('rafael',duo?790:700);draw('klaus',duo?290:350)}else{draw('klaus',duo?290:350);draw('rafael',duo?790:700)}
  const em=REACT.find(([l])=>t>=q(l)&&t<q(l,'$')+.1);if(em)at(duo?545:300,duo?1450:1500,()=>E(em[1],0,0,duo?150:210),back((t-q(em[0]))/.25,2.4)*(1+.05*Math.sin(t*14)),Math.sin(t*9)*.1)}
const main=document.getElementById('cv').getContext('2d'),lay=[0,1].map(()=>Object.assign(document.createElement('canvas'),{width:W,height:H}));
const fx=[270,1080].map((w,i)=>Object.assign(document.createElement('canvas'),{width:270,height:480}));
function frame(t){let i=S.length-1;while(i&&t<S[i][0])i--;const D=.26,p=i?(t-S[i][0])/D:1;const run=(j,x)=>{c=lay[x].getContext('2d');c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.clearRect(0,0,W,H);sv(()=>S[j][1](t))};
  run(i,0);c=main;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
  // camera: slow drift + punch-in and shake on the key words
  let k=0;for(const[a,g]of PUNCH){const u=t-a;if(u>=0&&u<.45)k=Math.max(k,g*Math.pow(1-u/.45,2))}
  const cam=f=>sv(()=>{c.translate(W/2+Math.sin(t*.7)*3+Math.sin(t*71)*k*9,860+Math.cos(t*.9)*3+Math.cos(t*63)*k*9);c.scale(1.012+k*.06,1.012+k*.06);c.rotate(Math.sin(t*.5)*.0025+Math.sin(t*50)*k*.004);c.translate(-W/2,-860);f()});
  const wide=1-stage(t),zz=1+.045*wide,dy=118*wide,base=(im,x=0)=>sv(()=>{c.translate(W/2+x,dy);c.scale(zz,zz);c.translate(-W/2,0);c.drawImage(im,0,0);if(dy>.5){c.scale(1,-1);c.drawImage(im,0,0,W,124,0,0,W,124)}});
  if(p<1){run(i-1,1);c=main;const e=io(p),d=i%2?1:-1;for(let g=0;g<4;g++){c.globalAlpha=[1,.5,.33,.22][g];const o=g*34*Math.sin(p*Math.PI);base(lay[1],-d*(e*W+o));base(lay[0],d*((1-e)*W+o))}c.globalAlpha=1;c.fillStyle=`rgba(255,255,255,${.22*Math.sin(p*Math.PI)})`;c.fillRect(0,0,W,H)}else{c.fillStyle='#000';c.fillRect(0,0,W,H);cam(()=>base(lay[0]))}
  // bloom: isolate the highlights at quarter size, blur, screen back
  const g=fx[0].getContext('2d'),b=fx[1].getContext('2d');g.globalCompositeOperation='source-over';g.drawImage(c.canvas,0,0,270,480);g.globalCompositeOperation='multiply';g.drawImage(fx[0],0,0);g.drawImage(fx[0],0,0);b.globalCompositeOperation='copy';b.filter='blur(9px)';b.drawImage(fx[0],0,0);b.filter='none';
  sv(()=>{c.globalCompositeOperation='screen';c.globalAlpha=.34+k*.25;c.imageSmoothingQuality='high';c.drawImage(fx[1],0,0,W,H)});
  c.fillStyle=rg(W/2,860,1250,'rgba(0,0,0,0)','rgba(0,0,0,0)','rgba(0,0,10,.5)');c.fillRect(0,0,W,H);hosts(t);hud(t);captions(t)}
