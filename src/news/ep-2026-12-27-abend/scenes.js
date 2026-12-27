// "News für dich": calm bulletin look. One light panel, one fact per view, slow dissolves, nothing flashes.
Object.assign(HOST.klaus,{top:['#3a475e','#232d40'],dark:'#18202f'});Object.assign(HOST.rafael,{top:['#2c5f78','#1b4156'],dark:'#12303f'});
const F='Inter',N='#0e1b30',MUT='#5b6b82',BL='#1558b0',RD='#c2303a',GR='#1d7d57',PW=960,PX=60,PY=455,PH=690;
const X=(s,x,y,size,col=N,w=600,o={})=>T(s,x,y,size,col,{f:F,w,sh:0,a:'left',...o});
const q=(l,p,o)=>cue(l,p,o),fade=(p,f)=>{if(p<=0)return;c.save();c.globalAlpha*=cl(p);f();c.restore()};
const wrap=(s,size,w,max)=>{c.font=`${w} ${size}px ${F}`;const o=[];let l='';for(const x of s.split(' ')){if(l&&c.measureText(l+' '+x).width>max){o.push(l);l=x}else l=l?l+' '+x:x}o.push(l);return o};
const tick=(x,y,p)=>{O(x,y,34,GR);L([[x-15,y+1],[x-4,y+12],[x+16,y-11]],'#fff',7)};
const pump=(x,y,s,col)=>at(x,y,()=>{R(-60,-100,100,190,14,col);R(-42,-78,64,56,8,'#fff');R(-76,90,132,18,6,col);c.strokeStyle=col;c.lineWidth=12;c.lineCap='round';c.lineJoin='round';c.beginPath();c.moveTo(40,-10);c.lineTo(62,-10);c.lineTo(62,46);c.quadraticCurveTo(62,68,80,68);c.quadraticCurveTo(98,68,98,46);c.lineTo(98,-40);c.lineTo(70,-72);c.stroke()},s);
const tag=(n,s)=>`${n} von 3  ·  ${s}`;
const line=(y)=>R(60,y,840,2,0,'#d5dce6');
const rx=(x,y,s,r)=>at(x,y,()=>{sv(()=>{shadow(18,6,'rgba(14,27,48,.18)');R(-120,-150,240,300,12,'#fbe3e8')});X('Rezept',-90,-105,34,'#a63a55',800);for(let i=0;i<4;i++)R(-90,-60+i*42,i===3?110:180,10,5,'#e3a9b7')},s,r);
const box=(x,y,s,r)=>at(x,y,()=>{sv(()=>{shadow(18,6,'rgba(14,27,48,.2)');R(-150,-90,300,180,12,'#fff')});R(-150,-90,300,180,12,null,'#c9d3e0',4);R(-150,30,300,60,[0,0,12,12],BL);R(-120,-55,60,18,4,GR);R(-99,-76,18,60,4,GR);R(-40,-60,150,16,8,'#c9d3e0');R(-40,-28,110,16,8,'#dfe5ed')},s,r);
const flat=t=>sv(()=>{c.beginPath();c.roundRect(0,0,PW,PH,22);c.clip();c.fillStyle=lg(0,0,0,PH,'#0b1730','#1e3a66');c.fillRect(0,0,PW,PH);O(150,110,42,'#f5efd8');P([[0,520],[260,300],[430,470],[640,250],[960,520]],'#16294a');R(300,120,430,520,0,'#8b94a5');R(285,100,460,28,4,'#4a566b');c.fillStyle='#dfe8f3';c.fillRect(0,600,PW,120);
  for(const y of[165,470])for(const x of[345,585])R(x,y,100,105,4,'#1a2740','#e7ecf3',7);R(465,480,100,120,4,'#3a4457');
  R(420,315,190,125,4,'#ffdf94','#e7ecf3',7);O(515,372,20,'#33425c');R(491,392,48,48,[20,20,0,0],'#33425c');R(395,438,240,12,3,'#e7ecf3');for(let i=0;i<9;i++)R(400+i*28,398,6,44,0,'#e7ecf3');R(395,392,240,9,3,'#e7ecf3');
  c.lineWidth=7;c.lineCap='round';for(let i=0;i<3;i++){c.strokeStyle=`rgba(255,255,255,${.25+.35*(.5+.5*Math.sin(t*1.6-i*.9))})`;c.beginPath();c.arc(640,350,40+i*34,-.65,.35);c.stroke()}});
const mic=(x,y,s,t)=>at(x,y,()=>{R(-19,20,38,190,[8,8,19,19],lg(-19,0,19,0,'#2a364a','#5d6b80'));R(-34,4,68,30,8,'#8895a8');O(0,-48,60,lg(-60,-100,60,10,'#dfe5ed','#8f9cae'));c.strokeStyle='rgba(14,27,48,.22)';c.lineWidth=4;for(const k of[-30,0,30]){c.beginPath();c.moveTo(-54,-48+k*.7);c.quadraticCurveTo(0,-48+k*1.2,54,-48+k*.7);c.stroke();c.beginPath();c.moveTo(k*.7,-104);c.quadraticCurveTo(k*1.3,-48,k*.7,8);c.stroke()}},s,.32);
const nt=(x,y,s,col)=>at(x,y,()=>{O(-14,30,19,col,14);O(48,20,19,col,14);R(0,-46,8,78,0,col);R(62,-56,8,78,0,col);P([[0,-46],[70,-58],[70,-36],[0,-24]],col)},s);
const V=[
 {t:0,k:tag(1,'Geld'),h:['Noch ein Rezept zu Hause?','Bis Donnerstag einlösen!'],s:'krankenkasseninfo.de',f:t=>{
   rx(290,230,1.12,-.09);box(620,250,1.2,.05);X('Ab Freitag wird es in der Apotheke teurer',480,530,44,N,700,{a:'center',max:860});X('gilt für gesetzlich Versicherte ab 18',480,595,34,MUT,500,{a:'center'})}},
 {t:q('K2')-.15,k:tag(1,'Geld'),h:['So viel zahlst du','pro Packung dazu'],s:'krankenkasseninfo.de',f:t=>{
   const col=(x,a,b,d,cc,p)=>fade(p,()=>{R(x,60,405,430,18,cc===RD?'#fbe6e7':'#e8edf4');X(a,x+202,115,36,MUT,700,{a:'center'});X('mindestens',x+202,195,34,MUT,500,{a:'center'});X(b,x+202,265,88,cc,800,{a:'center'});X('höchstens',x+202,365,34,MUT,500,{a:'center'});X(d,x+202,425,62,cc,800,{a:'center'})});
   col(60,'bis 31. Dezember','5 €','10 €',N,1);col(495,'ab 1. Januar','7,50 €','15 €',RD,pr(t,q('K2','steigt'),.45));
   X('Es bleiben 10 Prozent vom Preis. Kostet das Mittel',60,560,34,MUT,500,{max:840});X('weniger als 7,50 €, zahlst du nur den Preis.',60,606,34,MUT,500,{max:840})}},
 {t:q('R1')-.15,k:tag(1,'Geld'),h:['So bekommst du noch','den alten Betrag'],s:'Landesapothekerverband BW, krankenkasseninfo.de',f:t=>{
   const it=(y,p,a,b)=>fade(.32+.68*io(p),()=>{tick(95,y,1);X(a,160,y-16,50,N,700,{max:750});X(b,160,y+40,35,MUT,500,{max:750})});
   it(140,pr(t,q('K3'),.4),'Rezept jetzt einlösen','das Datum auf dem Rezept hilft dir nicht');it(345,pr(t,q('K3','wenn'),.4),'Medikament noch 2026 abholen','spätestens am Donnerstag, 31. Dezember');it(550,pr(t,q('K3','noch'),.4),'Vorher kurz anrufen','ist es nicht vorrätig, muss es bestellt werden')}},
 {t:q('R2')-.15,k:tag(2,'Silvester'),h:['Feuerwerk: Was ist','an welchem Tag erlaubt?'],s:'Erste Verordnung zum Sprengstoffgesetz',f:t=>{
   const D=[['Di','29.'],['Mi','30.'],['Do','31.'],['Fr','1.']],row=(y,n,ok,p)=>{X(n,60,y,42,N,700);ok.forEach((o,i)=>fade(p,()=>{const x=360+i*155;if(o)tick(x,y,1);else{O(x,y,34,'#e3e8ef');L([[x-11,y-11],[x+11,y+11]],'#8f9cae',7);L([[x+11,y-11],[x-11,y+11]],'#8f9cae',7)}}))};
   D.forEach(([a,b],i)=>{const x=360+i*155;R(x-62,55,124,120,14,i<3?'#e8edf4':'#e8edf4');X(a,x,88,32,MUT,600,{a:'center'});X(b,x,138,50,N,800,{a:'center'})});
   row(255,'Kaufen',[1,1,1,0],pr(t,q('K4'),.4));line(320);row(385,'Zünden',[0,0,1,1],pr(t,q('K4','Zünden'),.4));line(455);
   fade(pr(t,q('K4','Achte')-.1,.45),()=>{X('Nur mit CE-Zeichen und Registriernummer',60,520,40,N,700,{max:840});X('Ab 18 Jahren. In vielen Städten gelten Verbotszonen.',60,585,35,MUT,500,{max:840})})}},
 {t:q('R3')-.15,k:tag(3,'Zum Schluss'),h:['Hilferufe vom Balkon:','Was ist hier los?'],s:'Landespolizei Liechtenstein',f:flat},
 {t:q('K5')-.1,k:tag(3,'Zum Schluss'),h:['Kein Notfall, sondern','eine Karaoke-Party'],s:'Landespolizei Liechtenstein',f:t=>{mic(455,235,1.35,t);nt(210,190,1.25,BL);nt(690,260,1.5,BL);X('Niemand brauchte Hilfe',480,545,48,N,700,{a:'center'});X('Liechtenstein, 25. Dezember, am Abend',480,607,35,MUT,500,{a:'center'})}},
 {t:q('R4')-.1,k:'Deine Meinung',h:['Bei welchem Lied rufen','deine Nachbarn die Polizei?'],s:'',f:t=>{mic(470,165,.85,t);nt(300,150,.9,BL);nt(640,190,1,BL);X('Schreib es in die Kommentare',480,395,50,BL,700,{a:'center',max:860});line(455);
   X('Quellen: krankenkasseninfo.de, Landesapothekerverband BW,',60,510,30,MUT,500,{max:840});X('1. SprengV, Landespolizei Liechtenstein. Stand: 27.12.2026',60,555,30,MUT,500,{max:840});X('Stimmen und Figuren sind KI-generiert.',60,615,30,MUT,500)}}];
const bg=()=>{c.fillStyle=lg(0,0,0,H,'#0f2744','#143456','#0b1c33');c.fillRect(0,0,W,H);c.filter='blur(26px)';for(let i=0;i<6;i++){R(i*200-30,-40,120,1700,0,i%2?'rgba(120,175,230,.07)':'rgba(120,175,230,.03)')}c.fillStyle=rg(W/2,1500,800,'rgba(110,170,230,.28)','rgba(110,170,230,0)');c.fillRect(0,700,W,1220);c.filter='none'};
const lay=document.createElement('canvas');lay.width=W;lay.height=H;const main=document.getElementById('cv').getContext('2d');
function view(v,t){X(v.k,60,262,32,'#7dbbff',700);v.h.forEach((l,i)=>X(l,60,327+i*74,66,'#fff',800,{max:960}));sv(()=>{shadow(36,12,'rgba(0,0,0,.35)');R(PX,PY,PW,PH,22,'#f7f9fc')});R(PX,PY,PW,10,[22,22,0,0],BL);sv(()=>{c.translate(PX,PY);v.f(t)});if(v.s)X('Quelle: '+v.s,60,1185,30,'#b9c9dd',500)}
// captions: whole phrases, max. two lines, fixed place
const CAP=DATA.lines.flatMap(l=>{const o=[];let g=[];l.words.forEach((w,i)=>{g.push(w);const n=l.words[i+1],len=g.map(x=>x[0]).join(' ').length;if(!n||(/[.?!]$/.test(w[0])&&!/^\d+\.$/.test(w[0]))||(/,$/.test(w[0])&&len>22)||len+n[0].length>62){o.push({a:g[0][1],s:g.map(x=>x[0]).join(' ')});g=[]}});o.forEach((x,i)=>x.b=o[i+1]?o[i+1].a:l.end+.12);return o});
function captions(t){const k=CAP.find(x=>t>=x.a-.04&&t<x.b-.04);if(!k)return;let ls=wrap(k.s,46,700,900);if(ls.length===2){for(let m=880;m>380;m-=20){const z=wrap(k.s,46,700,m);if(z.length>2)break;ls=z}}const _=0,y=1285-(ls.length-1)*29;ls.forEach((l,i)=>X(l,W/2,y+i*58,46,'#fff',700,{a:'center',sh:10}))}
function hosts(t){const sp=id=>DATA.lines.some(l=>l.who===id&&t>l.start&&t<l.end),k=sp('klaus'),r=sp('rafael');
  host('klaus',290,1562,.9,t,{sway:t*.4,look:r?.7:0,arm:0});host('rafael',790,1562,.9,t,{sway:t*.4,look:k?-.7:0,arm:0})}
function desk(){c.fillStyle=lg(0,1735,0,H,'#e9eff6','#b9c7d8');c.fillRect(0,1742,W,H-1742);c.fillStyle=BL;c.fillRect(0,1742,W,7);X('Klaus',290,1800,38,N,700,{a:'center'});X('Rafael',790,1800,38,N,700,{a:'center'})}
function frame(t){c=main;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;still('bg',bg);
  let i=V.length-1;while(i&&t<V[i].t)i--;const p=i?pr(t,V[i].t,.45):1;const run=(v,a)=>{c=lay.getContext('2d');c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.clearRect(0,0,W,H);view(v,t);c=main;c.globalAlpha=a;c.drawImage(lay,0,0);c.globalAlpha=1};
  if(p<.5)run(V[i-1],1-io(p*2));else run(V[i],i?io(p*2-1):1);
  R(60,142,12,48,3,'#4da3ff');X('News für dich',88,167,44,'#fff',800);X(DATA.cfg.date,1020,168,32,'#b9c9dd',500,{a:'right'});c.fillStyle='rgba(255,255,255,.18)';c.fillRect(60,218,960,2);
  hosts(t);still('desk',desk);captions(t)}
