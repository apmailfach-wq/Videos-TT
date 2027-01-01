// "Zwei Brüder. Ein Haus.": a house cut open, two floors, both type the same and neither sends. film.cjs renders it.
const D=18.6,HX=50,HW=980,RA=430,RB=960,RH=490;
const TY=(s,a,b)=>[...s].map((_,i)=>[a+(b-a)*(i+1)/s.length,s.slice(0,i+1)]),DEL=(s,a,b)=>[...s].map((_,i)=>[a+(b-a)*(i+1)/s.length,s.slice(0,s.length-1-i)]);
const F1='Du fehlst mir.',F2='Es tut mir leid.',F3='Komm hoch.';
const KA=[...TY(F1,.02,.95),...DEL(F1,3.5,3.85),...TY(F2,4.3,5.1),...DEL(F2,6.15,6.6),...TY(F3,10.35,10.85)],KBB=[...TY(F1,1.75,2.6),...DEL(F1,3.8,4.15),...TY(F2,4.65,5.5)];
const SEND=8.6,ARR=9.3,SA=11.1,GO=12.0,KN=13.25,IN=13.75,HUG=14.75,POSE=16.35;window.EV={D,keys:[...KA,...KBB].map(k=>k[0]).sort((a,b)=>a-b),SEND,ARR,SA,GO,KN,IN,HUG,POSE,still:6.1};
const txt=(K,t)=>{let r='';for(const[a,s]of K){if(a>t)break;r=s}return r},E=(f,x,y,rx,ry,a=0)=>{c.beginPath();c.ellipse(x,y,rx,ry,a,0,TAU);c.fillStyle=f;c.fill()},Q=(st,w,...p)=>{c.strokeStyle=st;c.lineWidth=w;c.lineCap='round';c.lineJoin='round';c.beginPath();c.moveTo(p[0],p[1]);if(p.length===4)c.lineTo(p[2],p[3]);else c.quadraticCurveTo(p[2],p[3],p[4],p[5]);c.stroke()};
const rg=(x,y,r,...s)=>{const g=c.createRadialGradient(x,y,0,x,y,r);s.forEach((k,i)=>g.addColorStop(i/(s.length-1),k));return g};
// the same childhood photo hangs in both flats
function photo(x,y){RR(x,y,150,116,6,'#6b4428');RR(x+10,y+10,130,96,3,'#bfe0e8');c.fillStyle='#8cc07a';c.fillRect(x+10,y+76,130,30);for(const[dx,h,s]of[[48,'#3a2a22','#4f7fc0'],[98,'#a65a2a','#d0603c']]){RR(x+dx-17,y+62,34,42,12,s);E('#f0c29e',x+dx,y+48,16,17);c.fillStyle=h;c.beginPath();c.arc(x+dx,y+44,17,Math.PI,0);c.fill();Q('#8a4a34',2.5,x+dx-6,y+54,x+dx,y+59,x+dx+6,y+54)}Q('#4f7fc0',9,x+62,y+68,x+74,y+64,x+84,y+70)}
function door(x,fl,o,warm){RR(x-12,fl-352,164,356,8,'#efe6d8');c.fillStyle=warm?'#ffd79a':'#2b2230';c.fillRect(x,fl-340,140,340);if(warm&&o>.02){c.fillStyle='#c98f5a';for(let i=0;i<5;i++)c.fillRect(x,fl-30-i*34,140-i*22,8)}const w=140*(1-.82*o);c.fillStyle='#8a5436';c.fillRect(x,fl-340,w,340);c.fillStyle='#9d6443';c.fillRect(x+w*.14,fl-312,w*.72,120);c.fillRect(x+w*.14,fl-164,w*.72,132);if(o<.9)E('#f0c66a',x+w*.86,fl-176,8*(1-.6*o),8)}
function win(x,y,t,k){RR(x-10,y-10,190,220,8,'#e9e2d6');c.save();c.beginPath();c.rect(x,y,170,200);c.clip();c.fillStyle=lg(y,y+200,'#0d1738','#2a3a72');c.fillRect(x,y,170,200);for(let i=0;i<16;i++){const yy=y+((rnd(i+k)*200+t*(26+rnd(i)*20))%200);E('rgba(255,255,255,.8)',x+rnd(i+k+40)*170+Math.sin(t+i)*5,yy,2.6,2.6)}c.restore();c.fillStyle='#e9e2d6';c.fillRect(x+81,y,8,200);c.fillRect(x,y+96,170,8);RR(x-20,y+200,210,18,5,'#f5efe4')}
function lamp(x,y,on){c.fillStyle='#57422f';c.fillRect(x-4,y-250,8,250);E('#57422f',x,y,44,9);c.beginPath();c.moveTo(x-36,y-330);c.lineTo(x+36,y-330);c.lineTo(x+62,y-240);c.lineTo(x-62,y-240);c.closePath();c.fillStyle=on>.3?'#ffe3a3':'#8b7a63';c.fill()}
function head(s,t,look,smile){const ny=look*7;RR(-20,34,44,44,16,s.sk2);E(s.sk,0,0,62,68);E(s.sk2,-56,8,11,16);
  if(s.beard){c.fillStyle=s.hair;c.beginPath();c.moveTo(-52,10);c.quadraticCurveTo(-52,74,6,76);c.quadraticCurveTo(60,72,60,12);c.quadraticCurveTo(44,34,20,28);c.quadraticCurveTo(-20,34,-52,10);c.fill()}
  c.fillStyle=s.hair;c.beginPath();c.moveTo(-64,8);c.quadraticCurveTo(-74,-78,2,-78);c.quadraticCurveTo(70,-76,62,-10);c.quadraticCurveTo(44,-44,6,-40);c.quadraticCurveTo(-36,-38,-46,-4);c.quadraticCurveTo(-52,16,-64,8);c.fill();
  const bl=((t+ (s.flip?1.3:0))%3.4)<.12;for(const ex of[-4,40]){if(look<-.3||bl){Q('#33241e',5,ex-10,4+ny*.6,ex,10+ny*.6,ex+10,4+ny*.6)}else{E('#fff',ex,2,11,11);E('#33241e',ex+2,2-ny*.7,6,6.5)}
    Q(s.hair,6,ex-13,-17-smile*4-look*3+(ex<20?0:-3)*(1-smile),ex,-22-smile*6-look*3,ex+13,-17-smile*4-look*3+(ex<20?-3:0)*(1-smile))}
  Q(s.sk2,6,20,10,28,20,18,23);Q(s.beard?'#f3c9ae':'#8a4434',5,2,45-smile*3+(1-smile)*2,18,40+smile*15,36,43-smile*4+(1-smile)*2);if(smile>.3){c.globalAlpha=(smile-.3)*.5;E('#f08a78',-22,26,11,7);E('#f08a78',50,24,9,7);c.globalAlpha=1}}
// standing or walking; m: walk phase (null = still), arm: list of [x,y] hand targets
function stand(x,y,s,t,o){c.save();c.translate(x,y);c.scale(o.flip?-.88:.88,.88);const w=o.m==null?0:Math.sin(o.m),b=o.m==null?Math.sin(t*1.7)*1.5:-Math.abs(Math.cos(o.m))*7;E('rgba(0,0,0,.25)',0,4,80,12);
  for(const[k,d]of[[-1,'#2f384f'],[1,'#39435c']]){const fx=k*(o.m==null?24:46)*(o.m==null?1:w),up=o.m==null?0:Math.max(0,k*Math.cos(o.m))*14;Q(d,44,k*16,-150+b,k*16+fx*.5,-80,fx,-26-up);RR(fx-22,-24-up,62,24,12,s.sl)}
  if(o.back)for(const[a,z]of o.back){Q(s.sw2,38,0,-262+b,(a)*.55,(z-262)/2-6,a,z+b);E(s.sk,a,z+b,18,17)}
  RR(-60,-306+b,120,180,50,s.sw2);RR(-56,-308+b,114,176,48,s.sw);c.save();c.translate(o.hx||0,-362+b);c.rotate(o.tilt||0);head(s,o.closed?0:t,o.closed?-1:o.look||0,o.smile);c.restore();
  for(const[a,z]of o.arm||[]){Q(s.sw2,42,-8,-262+b,a*.5-6,(z-262)/2+14,a,z+b);Q(s.sw,36,-8,-262+b,a*.5-6,(z-262)/2+14,a,z+b);E(s.sk,a,z+b,18,17)}c.restore()}
// s: hair, sweater, chair, beard; look -1 down .. 1 up; smile 0..1; hold 1 = phone in front, 0 = phone on the arm rest
function man(x,y,s,t,look,smile,hold,lit,tap){c.save();c.translate(x,y);if(s.flip)c.scale(-1,1);const br=Math.sin(t*1.7+(s.flip?2:0))*2.2;
  E('rgba(0,0,0,.22)',0,6,190,16);RR(-150,-330,270,330,70,s.ch2);RR(-132,-314,234,300,58,s.ch);
  c.save();c.translate(0,br);RR(-88,-212,170,190,62,s.sw2);RR(-82,-214,160,186,58,s.sw);c.restore();
  RR(-96,-74,250,66,32,'#39435c');RR(100,-66,58,72,24,'#39435c');RR(96,-16,96,26,13,s.sl);RR(-176,-150,62,150,28,s.ch2);RR(-172,-152,54,140,25,s.ch);
  c.save();c.translate(4,-262+br+(look<0?8:0));c.rotate(look<0?.10:-.05*look);head(s,t,look,smile);c.restore();
  // arms and phone
  const hx=lerp(-142,82,hold),hy=lerp(-158,-142,hold)+br*.6;Q(s.sw2,46,-66,-168+br,lerp(-110,-50,hold),-90,hx-14,hy+16);Q(s.sw,46,58,-166+br,110,-104,lerp(70,hx+22,hold),lerp(-60,hy+24,hold));
  c.save();c.translate(hx,hy);c.rotate(lerp(1.35,.18,hold));RR(-24,-44,48,86,9,'#14161f');RR(-19,-38,38,74,5,lit>.05?`rgba(215,232,255,${.25+.75*lit})`:'#232838');c.restore();E(s.sk,hx-20,hy+20,17,15);if(hold>.5){E(s.sk,hx+24,hy+22,17,15);Q(s.sk,13,hx+18,hy+18,hx+6+tap*3,hy+10-tap*12)}
  c.restore();return[x+(s.flip?-1:1)*hx,y+hy]}
function glow2(x,y,r,a,col){c.save();c.globalCompositeOperation='lighter';c.globalAlpha=a;c.fillStyle=rg(x,y,r,col,'rgba(0,0,0,0)');c.fillRect(x-r,y-r,r*2,r*2);c.restore()}
function bubble2(x,y,s,sent,a,col,t,cur,sc=1){if(a<=0)return;const f=`800 62px ${UI}`;c.font=f;const w=Math.max(150,c.measureText(s||' ').width+84),h=116;c.save();c.globalAlpha=a;c.translate(x,y);c.scale(sc,sc);if(sent){c.shadowColor='rgba(255,220,150,.9)';c.shadowBlur=46}c.beginPath();c.roundRect(-w/2,-h/2,w,h,46);c.fillStyle=sent?col:'rgba(12,18,40,.72)';c.fill();c.shadowColor='transparent';if(!sent){c.setLineDash([20,17]);c.lineWidth=6;c.strokeStyle='#fff';c.lineCap='round';c.stroke();c.setLineDash([])}T(s,-w/2+42,22,f,'#fff');if(cur&&(t%.9)<.55){c.font=f;RR(-w/2+46+(s?c.measureText(s).width:0),-34,6,66,3,'#ffd98a')}c.restore()}
const MA={hair:'#33251f',sw:'#4f7fc0',sw2:'#3c659e',ch:'#a9745a',ch2:'#875743',sk:'#f0c29e',sk2:'#dba380',sl:'#7a4a3a'},MB={hair:'#8f4a22',sw:'#d0603c',sw2:'#a9482b',ch:'#5f8a78',ch2:'#466b5c',sk:'#f2c7a6',sk2:'#dda684',sl:'#4a4f6a',beard:1,flip:1};
function room(y,wall,floor,t,k,on){c.fillStyle=wall;c.fillRect(HX,y,HW,RH);c.fillStyle='rgba(255,255,255,.05)';for(let i=0;i<14;i++)c.fillRect(HX+i*70,y,35,RH);c.fillStyle=floor;c.fillRect(HX,y+RH-62,HW,62);c.fillStyle='rgba(255,255,255,.35)';c.fillRect(HX,y+RH-72,HW,10)}
// camera: [time, focus x, focus y, zoom]
const CAM=[[0,505,690,1.34],[1.15,505,690,1.36],[1.75,575,1215,1.36],[2.75,575,1215,1.38],[3.4,540,900,1],[6.6,540,900,1.02],[7.35,562,1215,1.34],[8.65,562,1215,1.38],[9.3,512,690,1.33],[10.9,512,690,1.35],[11.5,540,900,1],[14.3,540,900,1],[15.1,690,700,1.42],[16.2,690,700,1.46],[17.2,700,690,1.62],[30,700,690,1.7]];
function cam(t){let i=0;while(i<CAM.length-2&&CAM[i+1][0]<=t)i++;const a=CAM[i],b=CAM[i+1],k=io(pr(t,a[0],b[0]-a[0]));return[1,2,3].map(j=>lerp(a[j],b[j],b[0]>=30?pr(t,a[0],6):k))}
function film(t){c=main;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.fillStyle=lg(0,H,'#0b1436','#1c2b63','#31417e');c.fillRect(0,0,W,H);
  for(let i=0;i<60;i++)E(`rgba(255,255,255,${.25+.5*rnd(i+9)})`,rnd(i)*W,rnd(i+100)*900,1.3+rnd(i+5)*1.8,1.3+rnd(i+5)*1.8);
  const[fx,fy,z]=cam(t);c.save();c.translate(540,900);c.scale(z,z);c.translate(-fx,-fy);
  c.fillStyle='#c9d6f2';c.beginPath();c.moveTo(-460,1500);c.quadraticCurveTo(540,1455,1540,1500);c.lineTo(1540,2400);c.lineTo(-460,2400);c.fill();
  RR(HX-26,RA-34,HW+52,RB+RH-RA+68,10,'#8a5a44');RR(HX-60,RA-56,HW+120,44,14,'#eef3ff');
  const fA=RA+RH-36,fB=RB+RH-36,offA=io(pr(t,6.95,.35))*(1-io(pr(t,SA+.2,.5))),litA=t<6.9?1:t<ARR?1-pr(t,6.85,.2):1,holdA=t<6.9?1-io(pr(t,6.65,.4)):io(pr(t,ARR+.1,.4)),smA=io(pr(t,ARR+.55,.5)),smB=io(pr(t,SA+.45,.4)),upA=12.7;
  // ---- upstairs
  c.save();c.beginPath();c.rect(HX,RA,HW,RH);c.clip();room(RA,'#7f92b8','#5b4636',t);const oA=io(pr(t,IN-.1,.35));door(812,fA,oA,1);c.save();c.translate(500,RA+62);c.scale(1.08,1.08);photo(0,0);c.restore();lamp(425,fA,1-offA);
  const la=KA.filter(k=>k[0]<=t).pop(),tapA=la&&t-la[0]<.07?1:0,lookA=t<6.6?-1:t<ARR+.1?-.9:t<ARR+.5?lerp(-.9,1,io(pr(t,ARR+.1,.25))):t<10.3?lerp(1,-.9,io(pr(t,ARR+.55,.25))):t<SA+.1?-1:lerp(-1,.6,io(pr(t,SA+.1,.3)));let ph=null;
  if(t<upA)ph=man(250,fA,MA,t,lookA,smA,holdA,litA,tapA);
  else{RR(100,fA-330,270,330,70,MA.ch2);RR(118,fA-314,234,300,58,MA.ch);RR(74,fA-150,62,150,28,MA.ch2);RR(78,fA-152,54,140,25,MA.ch);RR(330,fA-150,56,150,26,MA.ch)}
  const wk=t<POSE?0:io(pr(t,POSE,.55)),inA=io(pr(t,13.9,.85)),xa=lerp(lerp(290,668,inA),718,wk),xb=lerp(lerp(885,772,io(pr(t,IN+.15,.8))),838,wk),hug=io(pr(t,HUG-.2,.35))*(1-wk);
  if(t>=IN)for(const q of[0,1]){if(q===0)stand(xb,fA,MB,t,{flip:1,m:t<HUG-.15?(t-IN)*11:null,smile:1,closed:hug>.5||wk>.3,look:.1,hx:hug*6,tilt:hug*.16-wk*.05,back:wk>.3?[[126,-262]]:null,arm:wk>.3?[[-44,-130]]:hug>.1?[[96*hug,-232]]:[[38,-150]]})}
  if(t>=upA)stand(xa,fA,MA,t,{m:t>13.9&&t<HUG-.1?(t-13.9)*11:null,smile:1,closed:hug>.5||wk>.3,look:.1,hx:hug*6,tilt:hug*.16-wk*.05,back:null,arm:wk>.3?[[-44,-130]]:hug>.1?[[118*hug,-214]]:[[30,-150]]});
  if(wk>.3){E(MB.sk,xa-44,fA-238,16,15);E(MA.sk,xb+44,fA-238,16,15)}
  c.fillStyle=`rgba(5,9,30,${.10*(1-wk)+.68*offA-.14*io(pr(t,ARR,.3))*offA})`;c.fillRect(HX,RA,HW,RH);if(offA<1)glow2(425,fA-285,wk?420:330,.42*(1-offA),'rgba(255,205,120,.75)');if(oA>.02)glow2(880,fA-170,300,.35*oA,'rgba(255,205,120,.8)');if(ph)glow2(ph[0],ph[1]-20,offA>.5?300:170,(t>7&&t<ARR?0:litA)*(.35+.35*offA),'rgba(150,190,255,.9)');c.restore();
  // ---- downstairs
  c.save();c.beginPath();c.rect(HX,RB,HW,RH);c.clip();room(RB,'#b98a6a','#6a4b38',t);const oB=io(pr(t,GO+.55,.3));door(118,fB,oB,1);c.save();c.translate(330,RB+62);c.scale(1.08,1.08);photo(0,0);c.restore();lamp(645,fB,1);
  const lb=KBB.filter(k=>k[0]<=t).pop(),tapB=lb&&t-lb[0]<.07?1:0,lookB=t<5.75?-1:t<6.5?lerp(-1,1,io(pr(t,5.75,.3))):t<7.4?lerp(1,-1,io(pr(t,6.6,.3))):t<8.1?lerp(-1,1,io(pr(t,7.4,.25))):t<SEND+.1?lerp(1,-1,io(pr(t,8.0,.25))):t<SA+.5?lerp(-1,1,io(pr(t,SEND+.1,.3))):.6;
  if(t<GO){const p=man(830,fB,MB,t,lookB,smB,1,1,t>8.35&&t<SEND+.1?1:tapB);glow2(p[0],p[1]-20,170,.35,'rgba(150,190,255,.9)')}
  else{RR(680+30,fB-330,270,330,70,MB.ch2);RR(728,fB-314,234,300,58,MB.ch);RR(944,fB-150,62,150,28,MB.ch2);RR(948,fB-152,54,140,25,MB.ch);RR(692,fB-150,56,150,26,MB.ch);const g=pr(t,GO,1.05);if(g<1){c.globalAlpha=1-pr(g,.88,.12);stand(lerp(790,190,g**1.2),fB,MB,t,{flip:1,m:(t-GO)*15,smile:1,look:.2,arm:[[50+20*Math.sin((t-GO)*15),-170]]});c.globalAlpha=1}}
  c.fillStyle='rgba(20,8,20,.10)';c.fillRect(HX,RB,HW,RH);glow2(645,fB-285,330,.42,'rgba(255,205,120,.75)');c.restore();
  c.fillStyle='#6e4534';c.fillRect(HX-26,RA+RH,HW+52,RB-RA-RH);c.fillStyle='rgba(255,255,255,.10)';c.fillRect(HX-26,RA+RH,HW+52,6);RR(HX-26,RB+RH,HW+52,30,4,'#6e4534');
  // ---- messages: dashed = never sent
  const sa=txt(KA,t),sb=txt(KBB,t),xA=640,yA=RA+330,xB=436,yB=RB+330;
  if(t<6.75)bubble2(xA,yA,sa,0,(1-pr(t,6.6,.15))*(1-pr(t,1.45,.2)+pr(t,3.0,.25)),0,t,1);
  if(t>1.3&&t<SEND)bubble2(xB,yB,sb,0,1,0,t,1,1+.03*Math.sin(t*9)*pr(t,6.9,.5));
  else if(t>=SEND){const k=io(pr(t,SEND+.16,ARR-SEND-.16));bubble2(lerp(xB,xA,k),lerp(yB,yA,k),F2,1,1-pr(t,10.15,.18),'#d0603c',t,0,1+.16*Math.sin(Math.PI*pr(t,SEND,.2))+.12*Math.sin(Math.PI*pr(t,ARR,.25)))}
  if(t>=10.33&&t<SA)bubble2(xA,yA,sa,0,1,0,t,1);if(t>=SA){const k=io(pr(t,SA+.1,.42));bubble2(lerp(xA,xB,k),lerp(yA,yB,k),F3,1,1-pr(t,GO+.25,.25),'#3f74bd',t,0,1+.14*Math.sin(Math.PI*pr(t,SA,.2)))}
  for(let i=0;i<46;i++){const yy=(rnd(i+300)*H+t*(60+rnd(i)*60))%H,x=rnd(i+400)*W+Math.sin(t*.8+i)*18;if(yy<RA-60||yy>1490)E('rgba(255,255,255,.85)',x,yy,3+rnd(i+2)*3,3+rnd(i+2)*3)}
  if(wk>0)for(let i=0;i<7;i++){const q=((t-POSE)*.45+rnd(i+70))%1;c.globalAlpha=wk*Math.sin(Math.PI*q)*.9;T('❤️',610+i*52,fA-385-q*70,`${26+rnd(i+90)*22}px ${UI}`,'#fff','center');c.globalAlpha=1}
  c.restore();
  // ---- title: the white line tells where we are
  const L=[[0,'Er schreibt seinem Bruder.'],[1.35,'Der wohnt genau unter ihm.'],[4.2,'Schickt es einer ab?'],[SEND+.1,'Er hat es abgeschickt.'],[HUG,'Bis heute. ❤️']].filter(l=>l[0]<=t).pop(),pop=1+.05*Math.sin(Math.PI*pr(t,L[0]||-1,.25));
  const box=(s,z,y,b,f,k)=>{c.font=`900 ${z}px ${UI}`;const w=c.measureText(s).width+52;c.save();c.translate(50,y);c.scale(k,k);RR(0,0,w,z*1.36,20,b);T(s,26,z*1.02,`900 ${z}px ${UI}`,f);c.restore()};box('3 Jahre kein Wort.',88,104,'#14161c','#fff',1);box(L[1],60,240,'#fff','#14161c',pop);
  // ---- channel name: "Nie" is crossed out once a message was sent
  c.fillStyle=lg(1480,1680,'rgba(201,214,242,0)','rgba(201,214,242,.96)','rgba(201,214,242,1)');c.fillRect(0,1480,W,H-1480);c.font=`800 46px ${UI}`;const w=c.measureText('Nie abgeschickt').width,wn=c.measureText('Nie').width,x0=540-w/2;T('Nie abgeschickt',x0,1612,`800 46px ${UI}`,'#1c2a5c');const q=io(pr(t,SEND+.2,.35));if(q>0)Q('#d0402c',9,x0-8,1600,x0-8+(wn+16)*q,1592);
  T('Erfundene Geschichte · Klavier: Salamander Grand Piano, Alexander Holm, CC BY 3.0',540,1652,`600 21px ${UI}`,'rgba(28,42,92,.8)','center')}
