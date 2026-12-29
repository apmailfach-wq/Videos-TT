const W=1080,H=1920,cv=document.getElementById('cv'),main=cv.getContext('2d'),TAU=Math.PI*2;let c=main,F,P;
const cl=x=>Math.min(1,Math.max(0,x)),pr=(t,a,d)=>cl((t-a)/d),io=x=>x*x*(3-2*x),out=x=>1-(1-x)**3,lerp=(a,b,k)=>a+(b-a)*k,rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const UI='Inter,"Noto Color Emoji"',SE='IS,"Noto Color Emoji",serif';
const T=(s,x,y,font,col,al='left')=>{c.font=font;c.fillStyle=col;c.textAlign=al;c.textBaseline='alphabetic';c.fillText(s,x,y)};
const RR=(x,y,w,h,r,f)=>{c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=f;c.fill()};
const wrap=(s,font,max)=>{c.font=font;s=s.replace(/ (?=\p{Extended_Pictographic})/gu,'\u00a0');const o=[];let l='';for(const w of s.split(/(?<= )/)){if(l&&c.measureText((l+w).trimEnd()).width>max){o.push(l.trimEnd());l=w}else l+=w}o.push(l);return o};
const lg=(y0,y1,...s)=>{const g=c.createLinearGradient(0,y0,0,y1);s.forEach((k,i)=>g.addColorStop(i/(s.length-1),k));return g};
const off=(w,h,f)=>{const o=document.createElement('canvas');o.width=w;o.height=h;const k=c;c=o.getContext('2d');f();c=k;return o};
// ---- blurred room behind the phone ----
const PAL={regen:[['#0a1222','#14233c','#1b2233'],['#ffb45e','#ff8a4a','#ffd9a0','#7fb0ff','#ff6a5a']],lichter:[['#1c0f1e','#3a1a30','#2a1424'],['#ffc27a','#ffd9a8','#ff9fae','#ffb45e','#fff0d0']],nacht:[['#0a1430','#142552','#101a3a'],['#6f9bff','#a8c4ff','#ffe2a0','#7fd0ff','#5a78d8']]};
let BG,DROP;
function bg(){const[g,cs]=PAL[F.bild];BG=off(W,H,()=>{c.fillStyle=lg(0,H,...g);c.fillRect(0,0,W,H);c.globalCompositeOperation='lighter';
  if(F.bild==='nacht'){const m=c.createRadialGradient(860,200,20,860,200,420);m.addColorStop(0,'rgba(190,210,255,.5)');m.addColorStop(1,'rgba(90,120,220,0)');c.fillStyle=m;c.fillRect(0,0,W,800)}
  c.filter='blur(5px)';for(let i=0;i<64;i++){const x=rnd(i)*W,y=F.bild==='lichter'?140+Math.sin(x/170+i%3)*90+(i%3)*330+rnd(i+90)*60:H*.08+rnd(i+50)*H*.9,r=22+rnd(i+20)*62;c.globalAlpha=.10+rnd(i+7)*.30;c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle=cs[i%5];c.fill();c.globalAlpha*=.7;c.lineWidth=3;c.strokeStyle=cs[i%5];c.stroke()}
  c.filter='none';c.globalAlpha=1;c.globalCompositeOperation='source-over';
  if(F.bild==='nacht'){const m2=off(160,160,()=>{c.fillStyle='#eef3ff';c.beginPath();c.arc(80,80,62,0,TAU);c.fill();c.globalCompositeOperation='destination-out';c.beginPath();c.arc(50,62,58,0,TAU);c.fill()});c.drawImage(m2,810,120);for(let i=0;i<46;i++){c.fillStyle=`rgba(255,255,255,${.25+rnd(i+3)*.6})`;c.beginPath();c.arc(rnd(i+200)*W,rnd(i+300)*900,1.2+rnd(i)*2,0,TAU);c.fill()}}});
  DROP=off(W/2,H/2,()=>{c.translate(W/2,H/2);c.rotate(Math.PI);c.filter='brightness(1.7) saturate(1.2)';c.drawImage(BG,0,0,W/2,H/2)})}
const drop=(x,y,r,a=1)=>{c.save();c.globalAlpha=a;c.beginPath();c.ellipse(x,y,r*.86,r,0,0,TAU);c.clip();const s=r*5;c.drawImage(DROP,cl(x/W)*(W/2-120),cl(y/H)*(H/2-120),120,120,x-r*1.2,y-r*1.2,r*2.4,r*2.4);const g=c.createRadialGradient(x,y+r*.35,r*.2,x,y,r);g.addColorStop(0,'rgba(255,255,255,.14)');g.addColorStop(.75,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,10,.5)');c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2);c.restore();c.globalAlpha=a*.8;c.fillStyle='#fff';c.beginPath();c.ellipse(x-r*.28,y-r*.42,r*.13,r*.2,.5,0,TAU);c.fill();c.globalAlpha=1};
function room(t){const z=1.06+Math.sin(t*.13)*.015;c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-W/2+Math.sin(t*.17)*10,-H/2);c.drawImage(BG,0,0);c.restore();
  if(F.bild==='regen'){for(let i=0;i<150;i++)drop(rnd(i+500)*W,rnd(i+700)*H,4+rnd(i+900)**2*13,.9);
    for(let i=0;i<13;i++){const sp=70+rnd(i+40)*130,y=((rnd(i+60)*H*1.3+t*sp+Math.sin(t*1.3+i)*26)%(H*1.25))-120,x=rnd(i+80)*W+Math.sin(y*.012+i)*9,r=11+rnd(i+30)*8;const g=c.createLinearGradient(0,y-230,0,y);g.addColorStop(0,'rgba(190,210,255,0)');g.addColorStop(1,'rgba(200,220,255,.20)');c.strokeStyle=g;c.lineWidth=r*.9;c.lineCap='round';c.beginPath();for(let k=0;k<=8;k++){const yy=y-230+k*28.7;c.lineTo(rnd(i+80)*W+Math.sin(yy*.012+i)*9,yy)}c.stroke();drop(x,y,r)}}
  else if(F.bild==='lichter'){c.save();c.globalCompositeOperation='lighter';for(let i=0;i<16;i++){const x=(i+.5)*W/16,y=150+Math.sin(i*.42)*56,a=.55+.2*Math.sin(t*.9+i*1.7),g=c.createRadialGradient(x,y,1,x,y,46);g.addColorStop(0,`rgba(255,226,170,${a})`);g.addColorStop(.25,`rgba(255,190,110,${a*.5})`);g.addColorStop(1,'rgba(255,160,80,0)');c.fillStyle=g;c.fillRect(x-46,y-46,92,92)}c.restore()}
  c.fillStyle=lg(0,H,'rgba(4,6,14,.55)','rgba(4,6,14,.16)','rgba(4,6,14,.2)','rgba(4,6,14,.6)');c.fillRect(0,0,W,H)}
// ---- phone ----
const px=86,pw=850,py=446,ph=1330,ix=px+16,iw=pw-32,kbY=1246,M=`500 43px ${UI}`,LH=56;
const bubble=(x,y,w,h,von,f)=>{c.beginPath();c.roundRect(x,y,w,h,von?[10,34,34,34]:[34,10,34,34]);c.fillStyle=f;c.fill()};
const RO=['qwertzuiopü','asdfghjklöä','yxcvbnm'];
function keyboard(t){const y0=kbY;c.fillStyle='#1a1d25';c.fillRect(ix,y0,iw,H);const last=[];for(let i=P.keys.length-1;i>=0;i--){const k=P.keys[i];if(k[0]>t)continue;if(t-k[0]>.13)break;last.push(k)}
  const hit=k=>Math.max(0,...last.filter(l=>l[1].toLowerCase()===k).map(l=>1-(t-l[0])/.13));const nx=P.keys.find(k=>k[0]>t-.05),up=nx&&nx[1]!==nx[1].toLowerCase()&&nx[0]-t<.4;
  const key=(x,y,w,h,s,k,dark,sz=36)=>{const a=hit(k);RR(x,y+3,w,h,11,'#0c0e13');RR(x,y,w,h,11,dark?'#2b303b':'#3d434f');if(a>0)RR(x,y,w,h,11,`rgba(255,255,255,${.42*a})`);if(s)T(s,x+w/2,y+h/2+sz*.35,`500 ${sz}px ${UI}`,'#f1f3f7','center')};
  const g=8,kw=(iw-24-g*10)/11,kh=76;RO.forEach((r,j)=>{const y=y0+16+j*(kh+13),n=r.length,x0=j<2?ix+12:ix+12+(kw+g)*2;[...r].forEach((k,i)=>key(x0+i*(kw+g),y,kw,kh,up?k.toUpperCase():k,k))});
  const y2=y0+16+2*(kh+13);key(ix+12,y2,kw*1.8,kh,'⇧','shift',1);key(ix+12+(kw+g)*9+kw*.2,y2,kw*1.8+g,kh,'','<',1);{const x=ix+12+(kw+g)*9+kw*.2+(kw*1.8+g)/2,y=y2+kh/2;c.strokeStyle='#f1f3f7';c.lineWidth=3.5;c.lineJoin='round';c.beginPath();c.moveTo(x-24,y);c.lineTo(x-10,y-15);c.lineTo(x+22,y-15);c.lineTo(x+22,y+15);c.lineTo(x-10,y+15);c.closePath();c.stroke();c.beginPath();c.moveTo(x-2,y-6);c.lineTo(x+11,y+7);c.moveTo(x+11,y-6);c.lineTo(x-2,y+7);c.stroke()}
  const y3=y0+16+3*(kh+13);key(ix+12,y3,kw*2,kh,'123','123',1,30);key(ix+12+kw*2+g,y3,iw-24-kw*4.6-g*2,kh,'Leerzeichen',' ',0,28);key(ix+iw-12-kw*2.6,y3,kw*2.6,kh,'Return','ret',1,28)}
const avatar=(x,y,r)=>{const g=c.createLinearGradient(x-r,y-r,x+r,y+r);g.addColorStop(0,F.farbe[0]);g.addColorStop(1,F.farbe[1]);c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle=g;c.fill();T(F.name.replace('Herr ','')[0],x,y+15,`700 42px ${UI}`,'#fff','center')};
let ALT;
function phone(t){const inn=out(pr(t,-.6,.9));c.save();c.translate(0,Math.sin(t*.7)*4+(1-inn)*40);c.shadowColor='rgba(0,0,0,.65)';c.shadowBlur=70;c.shadowOffsetY=30;RR(px-4,py-4,pw+8,ph+8,88,'#50566a');c.shadowColor='transparent';RR(px,py,pw,ph,84,'#07080c');
  c.beginPath();c.roundRect(ix,py+16,iw,ph-32,70);c.clip();c.fillStyle=lg(py,kbY,'#12151d','#0e1118');c.fillRect(ix,py,iw,ph);
  // conversation, bottom aligned above the field
  let raw=P.inp[0][1],ti=0;for(const[a,s]of P.inp){if(a>t)break;raw=s;ti=a}
  const il=raw?wrap(raw,M,iw-206):[''],n=il.length;ALT=ALT??n;const target=n,fh=(()=>{let h=1;for(const[a,s]of P.inp){if(a>t)break}const nBefore=(tt)=>{let r='';for(const[a,s]of P.inp){if(a>tt)break;r=s}return r?wrap(r,M,iw-206).length:1};let sum=0;for(let k=0;k<8;k++)sum+=nBefore(t-k*.018);return sum/8})(),boxH=48+fh*LH,by=kbY-boxH-20;
  const hist=[...F.alt.map(m=>({...m,t:-9})),...P.msgs.filter(m=>m.t<=t)],D=P.dots.find(d=>t>=d[0]&&t<d[1]);if(D)hist.push({dots:1,t:D[0],von:1});
  let y=by-26;for(let i=hist.length-1;i>=0;i--){const m=hist[i],a=m.t<0?1:out(pr(t,m.t,.28));if(m.datum){y-=62*a;c.font=`600 28px ${UI}`;const w=c.measureText(m.datum).width+44;RR(ix+iw/2-w/2,y+4,w,48,24,'rgba(255,255,255,.09)');T(m.datum,ix+iw/2,y+38,`600 28px ${UI}`,'#b9c0cf','center');y-=16;continue}
    if(m.dots){y-=84*a;c.globalAlpha=a;bubble(ix+24,y,140,76,1,'#262b37');for(let k=0;k<3;k++){c.beginPath();c.arc(ix+62+k*32,y+38+Math.sin(t*7-k*.9)*5,8,0,TAU);c.fillStyle='#aeb6c6';c.fill()}c.globalAlpha=1;y-=18*a;continue}
    const ls=wrap(m.text,M,iw-250),w=Math.max(...ls.map(l=>{c.font=M;return c.measureText(l).width}),110)+60,h=ls.length*LH+72;y-=h*a;const x=m.von?ix+24:ix+iw-24-w;c.save();c.globalAlpha=a;c.translate(m.von?x:x+w,y+h);c.scale(.8+.2*a,.8+.2*a);c.translate(-(m.von?x:x+w),-y-h);
    const gl=m.t<0&&i===hist.length-1?io(pr(t,P.glanz,.9))*(1-io(pr(t,P.glanz+2.4,.8))):0;if(gl>0){c.shadowColor=`rgba(140,185,255,${.9*gl})`;c.shadowBlur=60}
    let fill='#262b37';if(!m.von){fill=c.createLinearGradient(0,y,0,y+h);fill.addColorStop(0,F.farbe[0]);fill.addColorStop(1,F.farbe[1])}bubble(x,y,w,h,m.von,fill);c.shadowColor='transparent';ls.forEach((l,k)=>T(l,x+30,y+54+k*LH,M,'#f4f6fb'));T(m.uhr,x+w-26,y+h-18,`500 25px ${UI}`,'rgba(255,255,255,.55)','right');c.restore();y-=18*a}
  // header over it
  c.fillStyle='#171a23';c.fillRect(ix,py,iw,206);c.fillStyle='rgba(255,255,255,.08)';c.fillRect(ix,py+206,iw,2);T(F.uhr,ix+52,py+66,`700 32px ${UI}`,'#fff');RR(ix+iw/2-92,py+28,184,46,23,'#000');{const x=ix+iw-112,yy=py+42;c.strokeStyle='rgba(255,255,255,.7)';c.lineWidth=3;c.beginPath();c.roundRect(x,yy,52,25,8);c.stroke();RR(x+5,yy+5,F.ton==='lustig'?8:26,15,3,F.ton==='lustig'?'#ff6a5a':'#fff');RR(x+55,yy+8,4,9,2,'rgba(255,255,255,.7)')}
  c.strokeStyle='#9fb4e8';c.lineWidth=6;c.lineCap='round';c.lineJoin='round';c.beginPath();c.moveTo(ix+48,py+124);c.lineTo(ix+32,py+142);c.lineTo(ix+48,py+160);c.stroke();avatar(ix+118,py+142,42);T(F.name,ix+182,py+136,`700 40px ${UI}`,'#fff');T(D?'schreibt …':F.status,ix+182,py+176,`500 28px ${UI}`,D||F.status==='online'?'#7fd6a4':'#9aa3b5');
  // field
  c.fillStyle='#0e1118';c.fillRect(ix,by-8,iw,kbY-by+8);RR(ix+20,by,iw-140,boxH,40,'#232833');il.forEach((l,k)=>T(l,ix+50,kbY-20-24-(n-1-k)*LH-15,M,'#fff'));if(!raw)T('Nachricht',ix+62,kbY-59,M,'#6f788a');
  const typing=t-ti<.45;if(typing||(t%1.06)<.6){c.font=M;const xx=ix+50+(raw?c.measureText(il[n-1]).width:0)+4;RR(xx,kbY-100,5,54,2,F.farbe[0]==='#3f6fb5'?'#8fb6ff':F.farbe[0]==='#b0506f'?'#ff9fb8':'#7fe0b8')}
  const sx=ix+iw-62,sy=kbY-72,sn=P.sends.find(s=>t>s-.1&&t<s+.25),near=raw?1:.35;c.globalAlpha=near;c.beginPath();c.arc(sx,sy,sn?47:42,0,TAU);c.fillStyle=F.farbe[0];c.fill();c.fillStyle='#fff';c.beginPath();c.moveTo(sx-17,sy-19);c.lineTo(sx+23,sy);c.lineTo(sx-17,sy+19);c.lineTo(sx-10,sy);c.closePath();c.fill();c.globalAlpha=1;
  keyboard(t);c.restore()}
// ---- channel sign: a speech bubble that never became solid ----
const sign=(x,y,s,a=1)=>{c.save();c.translate(x,y);c.scale(s,s);c.globalAlpha=a;c.strokeStyle='#fff';c.lineWidth=4;c.lineCap='round';c.lineJoin='round';c.setLineDash([9,9]);c.beginPath();c.roundRect(-30,-22,60,40,14);c.stroke();c.setLineDash([]);c.beginPath();c.moveTo(-16,20);c.lineTo(-20,32);c.lineTo(-4,20);c.stroke();c.restore()};
const fit=(s,z,st,max)=>{c.font=`${st}${z}px ${SE}`;return Math.min(z,z*max/c.measureText(s).width)};
function frame(t){c=main;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;room(t);phone(t);const e=io(pr(t,P.ende,.7));
  if(e<1){c.globalAlpha=1-e;c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=22;sign(96,196,.62);T('Nie abgeschickt',132,206,`600 32px ${UI}`,'rgba(255,255,255,.85)');const a=fit(F.hook[0],78,'',900),b=fit(F.hook[1],78,'italic ',900);T(F.hook[0],76,302,`${a}px ${SE}`,'#fff');T(F.hook[1],76,386,`italic ${b}px ${SE}`,F.ton==='liebe'?'#ffc3d2':F.ton==='lustig'?'#b9f0d6':'#bcd3ff');c.shadowColor='transparent';c.globalAlpha=1}
  if(e>0){c.fillStyle=`rgba(5,7,14,${.86*e})`;c.fillRect(0,0,W,H);const k=out(pr(t,P.ende+.35,.7)),k2=out(pr(t,P.ende+.95,.7));sign(540,640+(1-k)*20,1.9,k);c.globalAlpha=k;T('Nie abgeschickt',540,830+(1-k)*20,`132px ${SE}`,'#fff','center');c.globalAlpha=k2;const ff=`italic 80px ${SE}`;let ls=wrap(F.frage,ff,800);for(let m=780;m>300;m-=20){const z=wrap(F.frage,ff,m);if(z.length>ls.length)break;ls=z};ls.forEach((l,i)=>T(l,540,985+i*92+(1-k2)*16,`italic 80px ${SE}`,F.ton==='liebe'?'#ffc3d2':F.ton==='lustig'?'#b9f0d6':'#bcd3ff','center'));c.globalAlpha=k2*.55;T('Erfundene Geschichte',540,1470,`500 28px ${UI}`,'#fff','center');c.globalAlpha=1}}
window.start=(f,p)=>{F=f;P=p;bg()};
