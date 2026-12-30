// Format "5 Schlagzeilen, ein Wort fehlt": headlines only, countdown 5..1, the gap is always solved on screen.
Object.assign(HOST.klaus,{top:['#34425a','#1d2738'],dark:'#141c2a'});Object.assign(HOST.rafael,{top:['#41506b','#273349'],dark:'#1a2333'});
const F='Inter',N='#0e1b30',INK='#151d2c',WH=1320,BLU='#1a5fc4',RED='#a3212c',GRY='#2b3444';
const X=(s,x,y,size,col=N,w=600,o={})=>T(s,x,y,size,col,{f:F,w,sh:0,a:'left',...o});
const q=(l,p,o)=>DATA.lines.some(x=>x.id===l)?cue(l,p,o):1e9,fade=(p,f)=>{if(p<=0)return;c.save();c.globalAlpha*=cl(p);f();c.restore()};
const wrap=(s,size,w,max)=>{c.font=`${w} ${size}px ${F}`;const o=[];let l='';for(const x of s.split(' ')){if(l&&c.measureText(l+' '+x).width>max){o.push(l);l=x}else l=l?l+' '+x:x}o.push(l);return o};
const foto=(n,t0,d,a,b,cr,over)=>t=>{const im=IMG[n],p=io(pr(t,t0,d))*.5+pr(t,t0,d)*.5,z=Math.max(W/im.width,WH/im.height)*lerp(a[2],b[2],p),w=im.width*z,h=im.height*z,x=Math.min(0,Math.max(W-w,W/2-lerp(a[0],b[0],p)*w)),y=Math.min(0,Math.max(WH-h,WH/2-lerp(a[1],b[1],p)*h));
  c.imageSmoothingQuality='high';c.drawImage(im,x,y,w,h);c.fillStyle=lg(0,330,0,WH,'rgba(5,10,24,.05)','rgba(5,10,24,.6)','rgba(5,10,24,.88)');c.fillRect(0,0,W,WH);if(over)over(t);c.font=`600 25px ${F}`;const m=c.measureText(cr).width;R(50,1252,m+32,40,8,'rgba(6,12,28,.72)');X(cr,66,1273,24,'#d6e0ee',600)};

const YEL='#ffd873';
// headline block: number badge, big lines, optional gap (word, reveal time, start of the thinking time, wrong guess)
const kopf=(nr,col,t0,rows,o={})=>t=>{const S=o.size||88,LH=S*1.2,n=rows.length+(o.w?1:0),y0=1150-(o.sub||o.up?58:0)-(o.w?26:0)-(n-1)*LH;
  const p=out(pr(t,t0,.35));at(60,y0-150,()=>{sv(()=>{shadow(20,8);R(0,-62,124,124,26,col)});X(''+nr,62,4,92,'#fff',800,{a:'center'})},lerp(.6,1,p));
  rows.forEach((r,i)=>fade(pr(t,t0+.06+i*.09,.25),()=>X(r,60+lerp(-40,0,out(pr(t,t0+.06+i*.09,.35))),y0+i*LH,S,'#fff',800,{sh:16,max:900})));
  if(o.w){const y=y0+(n-1)*LH+18,k=back(pr(t,o.at,.3)),open=t>=o.at;c.font=`800 ${S}px ${F}`;const w=Math.max(330,c.measureText(o.w).width+64),pu=t>o.wait&&!open?1+.03*Math.sin((t-o.wait)*13):1;
    fade(pr(t,t0+.3,.25),()=>at(60+w/2,y,()=>{sv(()=>{shadow(24,8);R(-w/2,-S*.66,w,S*1.32,20,open?YEL:'#fff')});
      if(open)X(o.w,0,4,S,N,800,{a:'center'});
      else if(o.wrong&&t>=o.wrong[1]){X(o.wrong[0],0,4,S,'#8a94a6',800,{a:'center'});const z=pr(t,o.wrong[2],.18);if(z>0)L([[-w*.3,0],[lerp(-w*.3,w*.3,z),0]],RED,14)}
      else{X('?',0,4,S,'#9aa7ba',800,{a:'center'});if(t>o.wait){const u=1-pr(t,o.wait,(o.wrong?o.wrong[1]:o.at)-o.wait);R(-w/2+24,S*.66-20,(w-48)*u,9,4,RED)}}},open?lerp(.82,1,k):pu));
    if(o.sub)fade(pr(t,o.at+.1,.25),()=>X(o.sub,64,y+S*.66+42,38,'#e3eaf5',700,{sh:10}))}};
const intro=t=>{X('5 Schlagzeilen',60,430,128,'#fff',800,{sh:18,max:930});fade(pr(t,q('K1','Errätst')-.1,.2),()=>X('Errätst du die letzte?',60,560,84,YEL,800,{sh:16,max:930}));
  fade(pr(t,q('K1','Errätst')-.05,.25),()=>{sv(()=>{shadow(24,8);R(60,800,880,300,26,'rgba(8,16,36,.82)')});R(60,800,12,300,6,YEL);X('Forscher beißen in',110,868,58,'#fff',800);X('jahrhundertealtes',110,944,58,'#fff',800);R(110,994,300,78,14,'#fff');X('?',260,1035,58,'#9aa7ba',800,{a:'center'})})};
const s2=q('K2')-.2,s3=q('R1')-.2,s4=q('K3')-.2,s5=q('K4')-.2,s6=q('K5')-.2,brt=q('K6','Brot'),en=id=>DATA.lines.find(l=>l.id===id).end;
const ph=(n,k,t0,t1,a,b,cr,over)=>({t:t0,n,f:foto(k,t0,t1-t0+.4,a,b,cr,over)});
const schluss=t=>fade(pr(t,brt+.15,.3),()=>['Quellen: tagesschau, ZDFheute, n-tv · Stand: 30.12.2026, 11:30 Uhr','Fotos: Archiv- und Symbolbilder · Stimmen KI-generiert'].forEach((s,i)=>X(s,60,1182+i*36,27,'#d6e0ee',600,{max:900})));
const brotKopf=kopf(1,BLU,s6+.1,['Amazonas:','Forscher beißen in','jahrhundertealtes'],{up:1,w:'Brot',at:brt,wait:en('K5'),wrong:['Eis?',q('R4')-.02,q('K6')]});
const V=[ph(-1,'amazonas',0,s2,[.5,.5,1.0],[.5,.5,1.08],'Symbolbild · Foto: CIAT, CC BY-SA 2.0',intro),
 ph(0,'lev1',s2,s3,[.3,.6,1.0],[.5,.6,1.07],'Archivbild Leverkusen · Foto: BAW, CC BY 2.0',kopf(5,RED,s2+.1,['Leverkusen:','acht Tote nach','Hauseinsturz'])),
 ph(1,'havanna',s3,s4,[.62,.5,1.0],[.72,.5,1.07],'Archivbild Havanna · Foto: szeke, CC BY-SA 2.0',kopf(4,RED,s3+.1,['Trump: USA reden','nach Angriff jetzt','täglich mit Kuba'])),
 ph(2,'tank2',s4,s5,[.62,.5,1.0],[.58,.5,1.08],'Symbolbild · Foto: futureatlas.com, CC BY 2.0',kopf(3,BLU,s4+.1,['Tanken wird ab','Neujahr wohl teurer,','um rund'],{w:'20 Cent',at:q('R2'),wait:en('K3'),sub:'pro Liter, schätzt der ADAC'})),
 ph(3,'kino',s5,s6,[.4,.5,1.0],[.55,.5,1.08],'Symbolbild · Foto: qubodup, CC BY 2.0',kopf(2,BLU,s5+.1,['Erfolgreichster','Kinofilm 2026 in','Deutschland: wohl'],{w:'Spider-Man',at:q('R3'),wait:en('K4'),sub:'rund 5,6 Millionen Tickets'})),
 ph(4,'amazonas',s6,brt,[.5,.5,1.1],[.5,.5,1.0],'Symbolbild · Foto: CIAT, CC BY-SA 2.0',brotKopf),
 ph(4,'laib',brt-.1,DATA.dur,[.5,.45,1.1],[.5,.45,1.0],'Symbolbild · Foto: muffinn, CC BY 2.0',t=>{brotKopf(t);schluss(t);fade(pr(t,q('R5','Und')-.1,.2),()=>X('„Und, schmeckt’s?“',430,1098,52,YEL,800,{sh:12}))})];
// ---- studio ----
const lay=document.createElement('canvas');lay.width=W;lay.height=WH;const main=document.getElementById('cv').getContext('2d');
const room=()=>{c.fillStyle=lg(0,WH-10,0,H,'#0d1524','#1a2942','#0b1220');c.fillRect(0,WH-10,W,H);c.fillStyle='#05080f';c.fillRect(0,WH-8,W,22);c.fillStyle=lg(0,0,W,0,'rgba(77,163,255,.25)','#7cc0ff','rgba(77,163,255,.25)');c.fillRect(0,WH+14,W,5);glow(540,WH+16,620,'rgba(70,140,230,.45)',.55);for(let i=1;i<6;i++){c.fillStyle='rgba(0,0,0,.35)';c.fillRect(i*180,WH+20,3,400)}};
const head=()=>{c.fillStyle=lg(0,0,0,330,'rgba(5,10,24,.78)','rgba(5,10,24,.5)','rgba(5,10,24,0)');c.fillRect(0,0,W,330);};
const desk=()=>{sv(()=>{shadow(40,-12,'rgba(0,0,0,.5)');c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.lineTo(W+40,H);c.lineTo(-40,H);c.closePath();c.fillStyle=lg(0,1630,0,H,'#24344f','#121c2e');c.fill()});
  c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.lineTo(W+40,1702);c.quadraticCurveTo(540,1650,-40,1702);c.closePath();c.fillStyle=lg(0,0,W,0,'#8a5f3e','#c08d60','#8a5f3e');c.fill();c.strokeStyle='rgba(255,235,210,.55)';c.lineWidth=3;c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.stroke();
  c.strokeStyle='#5fb0ff';c.lineWidth=5;c.beginPath();c.moveTo(-40,1712);c.quadraticCurveTo(540,1660,W+40,1712);c.stroke();
  for(const[x,y,r]of[[285,1650,-.03],[795,1650,.03]])at(x,y,()=>{c.transform(1,0,-.25,.42,0,0);R(-86,-38,172,62,4,'#f4f6f9');for(let i=0;i<3;i++)R(-68,-24+i*15,110+(i%2)*22,5,2,'#aeb9c8')},1,r);
  // mugs with the channel logo: white for Klaus, blue for Rafael
  for(const[x,y,a1,a2,tx,bar]of[[126,1656,'#f4f6fa','#bcc7d5','#12305f','#1a6fe0'],[634,1648,'#2f7fd6','#1b4f92','#fff','#9fd0ff']])at(x,y,()=>{c.strokeStyle=a2;c.lineWidth=8;c.beginPath();c.arc(-33,-23,15,Math.PI-1.4,Math.PI+1.4);c.stroke();R(-33,-54,66,62,[3,3,13,13],lg(-33,0,33,0,a1,a2));O(0,-54,33,a2,8);O(0,-54,27,'#4a2d1c',5.5);R(-26,-35,3.5,31,1.5,bar);X('News',-19.5,-27,16.5,tx,800);X('für dich',-19.5,-11,11.2,tx,800)},1.45);
  X('Klaus',285,1752,40,'#fff',700,{a:'center'});X('Rafael',795,1752,40,'#fff',700,{a:'center'});R(534,1732,12,40,3,'#4da3ff')};
// acting: [time, smile, brow, frown, wide, turn(-1 left..1 right)], blended between keys
const ACT={klaus:[[0,.7,.8,0,.1,0],[s2,0,.1,.9,0,0],[s3,0,.1,.7,0,.8],[s4,.1,.6,.3,0,0],[en('K3'),.3,1,0,.2,.8],[q('R2')+.2,.1,.6,.5,0,.8],[s5,.6,.8,0,0,0],[en('K4'),.6,1,0,.2,.8],[s6,.5,1,0,.2,0],[en('K5'),.7,1,0,.2,.9],[q('K6')-.1,.6,.6,0,0,.6],[brt,1,1,0,.3,0],[q('R5'),1,.6,0,0,.8]],
 rafael:[[0,.8,.6,0,0,-.5],[s2,0,0,.9,0,-.8],[s3,0,.2,.8,0,0],[s4,0,.4,.3,0,-.8],[q('R2')-.15,0,1,.4,.8,0],[s5,.4,.7,0,0,-.8],[q('R3')-.15,1,1,0,.3,0],[s6,.6,.8,0,0,-.8],[en('K5')+.1,.2,1,.2,0,0],[q('R4')-.1,.7,1,0,.2,-.6],[q('K6'),.1,1,.3,.4,-.8],[brt+.1,.2,1,.2,1,-.8],[q('R5')-.2,1,.8,0,.1,-.7]]};
for(const id in ACT)ACT[id]=ACT[id].filter(k=>k[0]<1e8).sort((a,b)=>a[0]-b[0]);
const act=(id,t)=>{const k=ACT[id];let i=k.length-1;while(i&&t<k[i][0])i--;const b=k[i],a=k[Math.max(0,i-1)],p=io(pr(t,b[0],.32));return b.map((v,j)=>lerp(a[j],v,p))};
// slow loudness -> nods and livelier brows on stressed words
const loud=(id,t)=>{const e=DATA.env[id],n=Math.floor(t*30);let s=0,g=0;for(let i=-5;i<=5;i++){const f=6-Math.abs(i-(t*30-n));if(f>0){s+=(e[n+i]||0)*f;g+=f}}return s/g};
function hosts(t){for(const[id,x]of[['klaus',285],['rafael',795]]){const[,smile,brow,frown,wide,turn]=act(id,t),l=loud(id,t),d=id==='klaus'?0:1.7,talk=DATA.lines.some(z=>z.who===id&&t>z.start-.1&&t<z.end+.1);
  host(id,x,1500,.72,t,{sway:t*.75,look:turn*.9,turn,tilt:turn*.035+Math.sin(t*1.15+d)*.018+(talk?Math.sin(t*2.3+d)*l*.05:0),nod:l*13+(talk?0:Math.max(0,Math.sin(t*1.9+d*2))**6*5),quirk:0,face:{smile,brow:brow+l*.35,frown,wide},arm:0})}}
const dots=(n)=>{for(let i=0;i<5;i++){const a=i===n;R(60+i*32+(i>n?30:0),212,a?46:16,10,5,i<=n?'#fff':'rgba(255,255,255,.4)')}};
// channel signature over the spinning globe: wordmark and date, both glide into the header
const brand=t=>{const p=1,k=lerp(2.2,1,p);if(p<1){c.fillStyle=lg(0,0,0,640,`rgba(7,14,34,${.7*(1-p)})`,`rgba(7,14,34,${.45*(1-p)})`,'rgba(7,14,34,0)');c.fillRect(0,0,W,640)}
  at(lerp(142,60,p),lerp(300,154,p),()=>{R(0,-26,12,52,3,'#4da3ff');X('News für dich',30,2,50,'#fff',800,p<1?{sh:10*(1-p)}:{})},k);
  const D=DATA.cfg.date,s=lerp(2.05,1,p);c.font=`${p<.5?800:600} 33px ${F}`;const w=c.measureText(D).width;at(lerp(540+w*2.05/2,960,p),lerp(432,156,p),()=>{if(p<1)R(-w-20,-29,w+40,58,8,`rgba(163,33,44,${1-p})`);X(D,0,0,33,p<.5?'#fff':'#d6e0ee',p<.5?800:600,{a:'right'})},s)};
function frame(t){c=main;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;still('room0',room);
  let i=V.length-1;while(i&&t<V[i].t)i--;const p=i?io(pr(t,V[i].t,.4)):1,run=(v,a)=>{c=lay.getContext('2d');c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.clearRect(0,0,W,WH);v.f(t);c=main;c.globalAlpha=a;c.drawImage(lay,0,0);c.globalAlpha=1};
  if(p<1)run(V[i-1],1);run(V[i],p);c.fillStyle='#05080f';c.fillRect(0,WH-6,W,6);
  still('head',head);brand(t);if(V[i].n>=0)dots(V[i].n);hosts(t);still('desk',desk)}
