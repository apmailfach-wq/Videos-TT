// "News für dich": calm bulletin look. One light panel, one fact per view, slow dissolves, nothing flashes.
Object.assign(HOST.klaus,{top:['#3a475e','#232d40'],dark:'#18202f'});Object.assign(HOST.rafael,{top:['#2c5f78','#1b4156'],dark:'#12303f'});
const F='Inter',N='#0e1b30',MUT='#5b6b82',BL='#1558b0',RD='#c2303a',GR='#1d7d57',PW=960,PX=60,PY=455,PH=690;
const X=(s,x,y,size,col=N,w=600,o={})=>T(s,x,y,size,col,{f:F,w,sh:0,a:'left',...o});
const q=(l,p,o)=>cue(l,p,o),fade=(p,f)=>{if(p<=0)return;c.save();c.globalAlpha*=cl(p);f();c.restore()};
const wrap=(s,size,w,max)=>{c.font=`${w} ${size}px ${F}`;const o=[];let l='';for(const x of s.split(' ')){if(l&&c.measureText(l+' '+x).width>max){o.push(l);l=x}else l=l?l+' '+x:x}o.push(l);return o};
const tick=(x,y,p)=>{O(x,y,34,GR);L([[x-15,y+1],[x-4,y+12],[x+16,y-11]],'#fff',7)};
const pump=(x,y,s,col)=>at(x,y,()=>{R(-60,-100,100,190,14,col);R(-42,-78,64,56,8,'#fff');R(-76,90,132,18,6,col);c.strokeStyle=col;c.lineWidth=12;c.lineCap='round';c.lineJoin='round';c.beginPath();c.moveTo(40,-10);c.lineTo(62,-10);c.lineTo(62,46);c.quadraticCurveTo(62,68,80,68);c.quadraticCurveTo(98,68,98,46);c.lineTo(98,-40);c.lineTo(70,-72);c.stroke()},s);
const tag=(n,s)=>`${n} von 3  ·  ${s}`;
const note=(x,y,r,s=1)=>at(x,y,()=>{R(-95,-50,190,100,8,'#cfe6d6','#6fa886',4);O(-40,0,24,'#b2d6bf');c.fillStyle='#c9ced6';c.fillRect(48,-48,12,96);X('50',-40,2,30,'#2f6b4a',800,{a:'center'})},s,r);
const pot=(x,y,s,t)=>at(x,y,()=>{O(0,150,250,'rgba(14,27,48,.12)',24);R(-205,-40,410,190,[10,10,46,46],lg(-205,0,205,0,'#7d8b9e','#c9d2de','#7d8b9e'));R(-225,-62,450,30,12,'#5d6b80');R(-290,-20,80,26,13,'#5d6b80');R(210,-20,80,26,13,'#5d6b80')},s);
const nightHouse=t=>{sv(()=>{c.beginPath();c.roundRect(0,0,PW,PH,22);c.clip();c.fillStyle=lg(0,0,0,PH,'#0b1730','#1e3a66');c.fillRect(0,0,PW,PH);O(800,120,46,'#f5efd8');c.fillStyle='#dfe8f3';c.fillRect(0,585,PW,120);
  P([[190,250],[480,85],[770,250]],'#4a566b');R(230,250,500,340,0,'#8b94a5');R(440,440,90,150,6,'#3a4457');
  // one warm light wandering slowly from window to window
  const g=280+400*(.5-.5*Math.cos(t*.95));[[270,300],[435,300],[600,300],[270,460],[600,460]].forEach(([x,y])=>{R(x-6,y-6,102,102,4,'#e7ecf3');R(x,y,90,90,0,'#1a2740');sv(()=>{c.beginPath();c.rect(x,y,90,90);c.clip();if(y<400){c.fillStyle=rg(g,345,130,'rgba(255,222,140,.95)','rgba(255,222,140,0)');c.fillRect(x,y,90,90)}});c.fillStyle='#e7ecf3';c.fillRect(x+43,y,4,90)});
  for(const[x,d]of[[130,1],[830,-1]])at(x,590,()=>{R(-95,-58,190,40,12,'#f3f6fa');P([[-60,-58],[-38,-92],[42,-92],[66,-58]],'#f3f6fa');P([[-46,-60],[-30,-84],[0,-84],[0,-60]],'#51627c');P([[8,-60],[8,-84],[36,-84],[52,-60]],'#51627c');R(-95,-44,190,14,0,BL);R(-20,-102,40,11,4,'#4da3ff');O(-55,-16,20,'#1a2433');O(55,-16,20,'#1a2433')},1.05*1)})};
const vac=(x,y,s,t)=>at(x,y,()=>{O(0,52,260,'rgba(14,27,48,.14)',26);R(-230,-30,460,78,[40,40,30,30],lg(0,-30,0,48,'#f2f5f9','#aeb9c8'));R(-230,14,460,12,0,'#8895a8');R(-70,-62,140,36,[16,16,0,0],'#4a566b');O(-190,2,9,'#4da3ff');for(const k of[-1,1]){O(k*52,-4,17,'#fff');O(k*52+Math.sin(t*.9)*5,-3,8,N)}L([[-22,22],[0,29],[22,22]],'#4a566b',5)},s);
const V=[
 {t:0,k:tag(1,'Warnung'),h:['„Legen Sie Ihr Bargeld','in einen Kochtopf“'],s:'Polizeipräsidium Neubrandenburg',f:t=>{
   const d=io(t/3.2);note(395,lerp(150,235,d),-.22,1);note(570,lerp(132,225,d),.2,1);note(480,lerp(108,205,d),-.04,1.05);pot(480,320,1,t);
   X('So rufen falsche Polizisten an',480,590,48,N,700,{a:'center',max:860})}},
 {t:q('K2')-.15,k:tag(1,'Warnung'),h:['Lassen sich Geldscheine','wirklich orten?'],s:'Polizeipräsidium Neubrandenburg',f:t=>{
   X('Das behaupten die Betrüger',60,85,36,MUT,600);X('Banden orten Geldscheine',60,145,50,N,700,{max:840});R(60,205,840,2,0,'#d5dce6');
   fade(pr(t,q('K2','Das'),.45),()=>{X('Das sagt die Polizei',60,265,36,MUT,600);X('Frei erfunden',56,345,84,RD,800);R(60,425,840,2,0,'#d5dce6')});
   fade(pr(t,q('K2','Raum'),.45),()=>{X('Beute im Raum Neubrandenburg',60,490,36,MUT,600);X('sechsstellig in einer Woche',60,560,54,N,800,{max:840})})}},
 {t:q('R1')-.15,k:tag(1,'Warnung'),h:['Das hilft, wenn so','jemand anruft'],s:'Polizeipräsidium Neubrandenburg',f:t=>{
   const it=(y,p,a,b)=>fade(.32+.68*io(p),()=>{tick(95,y,1);X(a,160,y-16,50,N,700,{max:750});X(b,160,y+40,35,MUT,500,{max:750})});
   it(140,pr(t,q('K3'),.4),'Sofort auflegen','nicht unter Druck setzen lassen');it(345,pr(t,q('K3','selbst'),.4),'Selbst die 110 wählen','nicht die Rückruftaste nutzen');it(550,pr(t,q('K3','erzähl'),.4),'Eltern und Großeltern warnen','am besten heute noch')}},
 {t:q('R2')-.15,k:tag(2,'Geld'),h:['Ab Freitag wird Tanken','voraussichtlich teurer'],s:'ADAC, Bundesregierung',f:t=>{
   pump(140,190,1.05,BL);X('Tankrabatt endet am 31. Dezember',300,105,36,MUT,600,{max:600});X('+ 17 Cent',296,195,100,RD,800);X('rund, pro Liter',300,280,38,MUT,600);
   R(60,365,840,2,0,'#d5dce6');fade(pr(t,q('K4','Tankrabatt')+1.6,.45),()=>{tick(95,475,1);X('Bis Mittwoch volltanken',160,455,52,N,700,{max:750});X('rät der ADAC. 50 Liter: etwa 8,50 € gespart',160,515,35,MUT,500,{max:750})});
   X('Der neue Preisdeckel gilt erst ab 6. Januar.',60,615,36,N,600,{max:840})}},
 {t:q('R3')-.15,k:tag(3,'Zum Schluss'),h:['Darmstadt, 3 Uhr nachts:','Wer ist in diesem Haus?'],s:'Polizeipräsidium Südhessen',f:nightHouse},
 {t:q('K5')-.1,k:tag(3,'Zum Schluss'),h:['Der „Einbrecher“','war ein Saugroboter'],s:'Polizeipräsidium Südhessen',f:t=>{vac(480,290,1.45,t);X('Kein Einbruch, keine Festnahme',480,520,46,N,700,{a:'center'});X('Seine Lichter hatten den Einsatz ausgelöst',480,585,36,MUT,500,{a:'center',max:840})}},
 {t:q('R4')-.1,k:'Deine Meinung',h:['Wie heißt dein','Saugroboter?'],s:'',f:t=>{vac(480,200,1.2,t);X('Schreib es in die Kommentare',480,385,50,BL,700,{a:'center',max:860});R(60,455,840,2,0,'#d5dce6');
   X('Quellen: Polizei Neubrandenburg, Polizei Südhessen,',60,510,30,MUT,500,{max:840});X('ADAC, bundesregierung.de. Stand: 27.12.2026',60,555,30,MUT,500);X('Stimmen und Figuren sind KI-generiert.',60,615,30,MUT,500)}}];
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
