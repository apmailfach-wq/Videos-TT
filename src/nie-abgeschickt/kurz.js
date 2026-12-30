// short bright format: bold title, big bubbles, no phone frame, no end card (loops)
let KB;const GELD={};const bal=(s,f,m)=>{let b=wrap(s,f,m);for(let q=m-20;q>200;q-=20){const z=wrap(s,f,q);if(z.length>b.length)break;b=z}return b};const KF=`600 60px ${UI}`,KL=76;
function startKurz(){KB=off(W,H,()=>{c.fillStyle=lg(0,H,...(F.himmel||['#ffe08a','#ffc27d','#ff9f8a']));c.fillRect(0,0,W,H);c.filter='blur(6px)';for(let i=0;i<30;i++){c.globalAlpha=.12+rnd(i+7)*.22;c.beginPath();c.arc(rnd(i)*W,rnd(i+50)*H,40+rnd(i+20)*90,0,TAU);c.fillStyle='#fff';c.fill()}});window.frame=frameKurz}
function frameKurz(t){c=main;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.drawImage(KB,0,0);
  const inc=P.msgs.filter(m=>m.von&&m.t<=t).pop(),k=inc?t-inc.t:9,sh=k<.4&&F.ton==='lustig'?Math.sin(k*70)*9*(1-k/.4):0,D=P.dots.find(d=>t>=d[0]&&t<d[1]);
  // title
  F.titel.forEach((l,i)=>{let z=i?66:92;c.font=`900 ${z}px ${UI}`;z=Math.min(z,z*860/c.measureText(l).width);c.font=`900 ${z}px ${UI}`;const w=c.measureText(l).width+56,y=i?272:140;RR(60,y,w,z*1.36,22,i?'#fff':'#14161c');T(l,88,y+z*1.02,`900 ${z}px ${UI}`,i?'#14161c':'#fff')});
  // chat card
  c.save();c.translate(sh,0);const x0=50,w0=900,y0=410,yh=560,yi=1360,y1=1500;c.shadowColor='rgba(120,50,20,.35)';c.shadowBlur=50;c.shadowOffsetY=18;RR(x0,y0,w0,y1-y0,54,'#eef1f4');c.shadowColor='transparent';c.beginPath();c.roundRect(x0,y0,w0,y1-y0,54);c.clip();
  let r='',ti=0;for(const[a,s]of P.inp){if(a>t)break;r=s;ti=a}const il=r?wrap(r,KF,690):[''],bh=70+il.length*70,by=y1-bh-22;
  const hist=[...F.alt.map(m=>({...m,t:-9})),...P.msgs.filter(m=>m.t<=t)];if(D)hist.push({dots:1,von:1,t:D[0]});
  let y=0;const L=hist.map(m=>{const a=m.t<0?1:out(pr(t,m.t,.2)),ls=m.dots||m.foto?0:bal(m.text,KF,640),h=m.foto?344:m.dots?112:ls.length*KL+52,q={m,a,ls,h,y};y+=(h+22)*a;return q});const avail=by-yh-52,sc=Math.max(0,y-avail);
  c.save();c.translate(0,yh+30-sc);for(const{m,a,ls,h,y}of L){const w=m.foto?530:m.dots?190:Math.max(...ls.map(l=>{c.font=KF;return c.measureText(l).width}))+76,x=m.von?x0+30:x0+w0-30-w,px=m.von?x:x+w;c.save();c.translate(px,y+h);const s=m.t<0?1:.7+.3*a+Math.sin(a*Math.PI)*.05;c.scale(s,s);c.translate(-px,-y-h);c.globalAlpha=a;c.beginPath();c.roundRect(x,y,w,h,m.von?[14,44,44,44]:[44,14,44,44]);c.fillStyle=m.von?'#fff':F.farbe[1];c.fill();
    if(m.foto)schein(x+14,y+14,w-28,h-28,m.foto==='hinten');else if(m.dots)for(let k=0;k<3;k++){c.beginPath();c.arc(x+55+k*40,y+56+Math.sin(t*9-k*.9)*8,11,0,TAU);c.fillStyle='#98a1ad';c.fill()}else ls.forEach((l,k)=>T(l,x+38,y+82+k*KL-4,KF,m.von?'#14161c':'#fff'));c.restore()}c.restore();
  // header, field
  RR(x0,y0,w0,yh-y0,0,'#fff');c.fillStyle='#dfe4ea';c.fillRect(x0,yh,w0,2);c.beginPath();c.arc(x0+96,y0+76,52,0,TAU);c.fillStyle='#ffe3c2';c.fill();T(F.bildchen,x0+96,y0+102,`72px ${UI}`,'#000','center');T(F.name,x0+174,y0+70,`800 48px ${UI}`,'#14161c');T(D?'schreibt …':'online',x0+174,y0+118,`600 36px ${UI}`,F.farbe[1]);
  c.fillStyle='#eef1f4';c.fillRect(x0,by-14,w0,y1);RR(x0+24,by,w0-160,bh,48,'#fff');il.forEach((l,k)=>T(l,x0+58,by+76+k*70+(il.length>1?-2:0),KF,'#14161c'));if(!r)T('Nachricht',x0+62,by+76,KF,'#a3abb6');if(t-ti<.45||(t%1)<.55){c.font=KF;RR(x0+62+(r?c.measureText(il.at(-1)).width:-8),by+26+(il.length-1)*70,6,66,3,F.farbe[1])}
  const sx=x0+w0-70,sy=y1-22-70,sn=P.sends.some(s=>t>s-.08&&t<s+.2);c.globalAlpha=r?1:.45;c.beginPath();c.arc(sx,sy,sn?58:50,0,TAU);c.fillStyle=F.farbe[1];c.fill();c.fillStyle='#fff';c.beginPath();c.moveTo(sx-20,sy-24);c.lineTo(sx+28,sy);c.lineTo(sx-20,sy+24);c.lineTo(sx-11,sy);c.closePath();c.fill();c.globalAlpha=1;c.restore();
  T('Nie abgeschickt · Erfundene Geschichte',500,1552,`600 28px ${UI}`,'rgba(30,20,30,.75)','center');if(F.ton!=='lustig')T('Klavierklänge: Salamander Grand Piano, Alexander Holm, CC BY 3.0',500,1590,`600 22px ${UI}`,'rgba(30,20,30,.7)','center')}

// dad's photo: 50 euro note on the kitchen table, crooked, thumb in the picture
function schein(x,y,w,h,back){c.save();c.beginPath();c.roundRect(x,y,w,h,32);c.clip();c.fillStyle='#b98352';c.fillRect(x,y,w,h);for(let i=0;i<9;i++){c.strokeStyle=`rgba(90,50,20,${.12+rnd(i)*.16})`;c.lineWidth=2+rnd(i+4)*4;c.beginPath();const yy=y+i*h/8;c.moveTo(x,yy);c.bezierCurveTo(x+w*.3,yy+14*rnd(i+1),x+w*.6,yy-16*rnd(i+2),x+w,yy+8);c.stroke()}
  c.fillStyle='#f4f1ea';c.beginPath();c.arc(x+w-30,y+26,84,0,TAU);c.fill();c.fillStyle='#6b3f22';c.beginPath();c.arc(x+w-30,y+26,62,0,TAU);c.fill();
  // official ECB specimen picture at its own size (397 px), the word stays fully visible
  c.translate(x+w*.485,y+h*.53);c.rotate(back?.05:-.05);const im=GELD[back?'hinten':'vorn'];c.shadowColor='rgba(40,20,0,.55)';c.shadowBlur=18;c.shadowOffsetY=8;c.fillStyle='#fff';c.fillRect(-198,-109,397,218);c.shadowColor='transparent';c.drawImage(im,-198,-109);
  c.rotate(back?-.05:.05);c.fillStyle='#eeb08c';c.save();c.translate(196,122);c.rotate(-.7);c.beginPath();c.roundRect(-34,-44,68,220,34);c.fill();c.fillStyle='#f9d5c2';c.beginPath();c.roundRect(-20,-35,40,48,19);c.fill();c.restore();c.restore()}
