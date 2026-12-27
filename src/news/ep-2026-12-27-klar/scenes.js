// "News für dich": calm bulletin look. One light panel, one fact per view, slow dissolves, nothing flashes.
Object.assign(HOST.klaus,{top:['#3a475e','#232d40'],dark:'#18202f'});Object.assign(HOST.rafael,{top:['#2c5f78','#1b4156'],dark:'#12303f'});
const F='Inter',N='#0e1b30',MUT='#5b6b82',BL='#1558b0',RD='#c2303a',GR='#1d7d57',PW=960,PX=60,PY=455,PH=690;
const X=(s,x,y,size,col=N,w=600,o={})=>T(s,x,y,size,col,{f:F,w,sh:0,a:'left',...o});
const q=(l,p,o)=>cue(l,p,o),fade=(p,f)=>{if(p<=0)return;c.save();c.globalAlpha*=cl(p);f();c.restore()};
const wrap=(s,size,w,max)=>{c.font=`${w} ${size}px ${F}`;const o=[];let l='';for(const x of s.split(' ')){if(l&&c.measureText(l+' '+x).width>max){o.push(l);l=x}else l=l?l+' '+x:x}o.push(l);return o};
const tick=(x,y,p)=>{O(x,y,34,GR);L([[x-15,y+1],[x-4,y+12],[x+16,y-11]],'#fff',7)};
const pump=(x,y,s,col)=>at(x,y,()=>{R(-60,-100,100,190,14,col);R(-42,-78,64,56,8,'#fff');R(-76,90,132,18,6,col);c.strokeStyle=col;c.lineWidth=12;c.lineCap='round';c.lineJoin='round';c.beginPath();c.moveTo(40,-10);c.lineTo(62,-10);c.lineTo(62,46);c.quadraticCurveTo(62,68,80,68);c.quadraticCurveTo(98,68,98,46);c.lineTo(98,-40);c.lineTo(70,-72);c.stroke()},s);
// every view: headline, source, and the panel content in panel coordinates (0..960 x 0..690)
const V=[
 {t:0,h:['Ab Freitag wird Tanken','voraussichtlich teurer'],s:'ADAC, Bundesregierung',f:t=>{
   pump(140,225,1.15,BL);X('Der Tankrabatt endet am',312,160,42,MUT,500);X('31. Dezember',308,250,92,N,800,{max:590});
   R(60,430,840,2,0,'#d5dce6');X('Danach gilt wieder der volle Steuersatz',60,500,40,N,600,{max:840});X('auf Benzin und Diesel.',60,556,40,N,600)}},
 {t:q('K2')-.15,h:['Rund 17 Cent mehr','Steuer pro Liter'],s:'ADAC',f:t=>{
   X('Pro Liter',60,95,40,MUT,500);X('rund 17 Cent',56,190,104,N,800,{max:840});R(60,300,840,2,0,'#d5dce6');
   fade(pr(t,q('K2','Bei'),.5),()=>{X('Bei einer Tankfüllung mit 50 Litern',60,375,40,MUT,500);X('etwa 8,50 €',56,475,104,RD,800,{max:840});X('Rechnung: 50 × 17 Cent',60,590,34,MUT,500)})}},
 {t:q('R1')-.15,h:['Der Preisdeckel','kommt erst am 6. Januar'],s:'Bundesregierung',f:t=>{
   const d=[['31.','Dez.'],['1.','Jan.'],['2.','Jan.'],['3.','Jan.'],['4.','Jan.'],['5.','Jan.'],['6.','Jan.']],gp=io(pr(t,q('K3','Vom'),.6));
   d.forEach(([a,b],i)=>{const x=45+i*126,g=i>0&&i<6,col=i===0?GR:i===6?BL:'#e8edf4';R(x,190,114,170,14,col);const f=g?N:'#fff';X(a,x+57,255,52,f,800,{a:'center'});X(b,x+57,315,30,g?MUT:'#fff',600,{a:'center'});if(g&&gp>0){c.globalAlpha=gp;R(x,190,114,170,14,'#fbe6e7',RD,4);X(a,x+57,255,52,RD,800,{a:'center'});X(b,x+57,315,30,RD,600,{a:'center'});c.globalAlpha=1}});
   X('Rabatt',45,150,34,GR,700);X('Deckel',915,150,34,BL,700,{a:'right'});
   fade(gp,()=>{L([[171,395],[171,415],[789,415],[789,395]],RD,5,'butt');X('5 Tage ohne Rabatt und ohne Deckel',480,480,46,RD,700,{a:'center',max:840});X('1. bis 5. Januar 2027',480,545,36,MUT,500,{a:'center'})})}},
 {t:q('R2')-.15,h:['Wird es mit dem Deckel','wieder günstiger?'],s:'Stuttgarter Zeitung',f:t=>{
   ['„Der Spritpreisdeckel soll','Preisspitzen vermeiden.','Wir gehen nicht davon aus,','dass die Preise dann nach','unten gehen.'].forEach((l,i)=>X(l+(i===4?'“':''),60,120+i*78,54,N,i<2?500:700));
   R(60,530,70,5,0,BL);X('Katharina Luca, Sprecherin des ADAC',60,600,36,MUT,600)}},
 {t:q('R3')-.15,h:['Das kannst du','jetzt tun'],s:'ADAC, Stuttgarter Zeitung',f:t=>{
   const it=(y,p,a,b)=>fade(.32+.68*io(p),()=>{tick(95,y,1);X(a,160,y-16,46,N,700,{max:750});X(b,160,y+38,35,MUT,500,{max:750})});
   it(140,pr(t,q('K5','spätestens')-.2,.5),'Bis Mittwoch, 30. Dezember','volltanken, rät der ADAC');it(345,pr(t,q('K5','Preise')-.2,.5),'Preise per App vergleichen','zum Beispiel ADAC Drive, Clever Tanken');it(550,pr(t,q('K5','vergleichen')-.1,.5),'Nicht nach der Uhrzeit gehen','die 12-Uhr-Regel endet zum Jahreswechsel')}},
 {t:q('R4')-.15,h:['Volltanken oder abwarten?','Wie machst du es?'],s:'',f:t=>{
   X('Das Wichtigste',60,90,40,BL,700);[['31. Dez.','Tankrabatt endet'],['1.–5. Jan.','kein Rabatt, kein Deckel'],['ab 6. Jan.','Preisdeckel gilt']].forEach(([a,b],i)=>{const y=185+i*95;X(a,60,y,42,N,800);X(b,330,y,42,N,500,{max:580});R(60,y+46,840,2,0,'#dfe5ed')});
   X('Quellen: bundesregierung.de, ADAC,',60,520,32,MUT,500);X('Stuttgarter Zeitung. Stand: 27.12.2026',60,564,32,MUT,500);X('Stimmen und Figuren sind KI-generiert.',60,626,32,MUT,500)}}];
const bg=()=>{c.fillStyle=lg(0,0,0,H,'#0f2744','#143456','#0b1c33');c.fillRect(0,0,W,H);c.filter='blur(26px)';for(let i=0;i<6;i++){R(i*200-30,-40,120,1700,0,i%2?'rgba(120,175,230,.07)':'rgba(120,175,230,.03)')}c.fillStyle=rg(W/2,1500,800,'rgba(110,170,230,.28)','rgba(110,170,230,0)');c.fillRect(0,700,W,1220);c.filter='none'};
const lay=document.createElement('canvas');lay.width=W;lay.height=H;const main=document.getElementById('cv').getContext('2d');
function view(v,t){v.h.forEach((l,i)=>X(l,60,290+i*80,70,'#fff',800,{max:960}));sv(()=>{shadow(36,12,'rgba(0,0,0,.35)');R(PX,PY,PW,PH,22,'#f7f9fc')});R(PX,PY,PW,10,[22,22,0,0],BL);sv(()=>{c.translate(PX,PY);v.f(t)});if(v.s)X('Quelle: '+v.s,60,1185,30,'#b9c9dd',500)}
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
