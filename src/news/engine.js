// Shared drawing toolkit + the two hosts. Everything is a pure function of time.
const W=1080,H=1920,TAU=Math.PI*2;
const C={ink:'#0b1020',teal:'#19d3bd',teal2:'#0b8f86',org:'#ff8a3c',red:'#ff3b4e',yel:'#ffd23f',grn:'#37d67a',wht:'#fff'};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,t)=>a+(b-a)*t;
const io=x=>{x=cl(x);return x*x*(3-2*x)}, out=x=>1-Math.pow(1-cl(x),3), back=(x,s=1.7)=>{x=cl(x)-1;return 1+(s+1)*x*x*x+s*x*x};
const pr=(t,a,d)=>cl((t-a)/d);
const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const lineOf=id=>DATA.lines.find(l=>l.id===id);
const cue=(id,p='^',off=0)=>{const l=lineOf(id);const b=p==='^'?l.start:p==='$'?l.end:(l.words.find(w=>w[0]===p)||l.words.find(w=>w[0].startsWith(p))||[0,NaN])[1];if(isNaN(b))throw Error('cue '+id+' '+p);return b+off};
let c; // current 2d context
const sv=(f)=>{c.save();f();c.restore()};
const at=(x,y,f,s=1,r=0,sy=s)=>{c.save();c.translate(x,y);if(r)c.rotate(r);c.scale(s,sy);f();c.restore()};
const lg=(x0,y0,x1,y1,...st)=>{const g=c.createLinearGradient(x0,y0,x1,y1);st.forEach((s,i)=>Array.isArray(s)?g.addColorStop(s[0],s[1]):g.addColorStop(i/(st.length-1),s));return g};
const rg=(x,y,r,...st)=>{const g=c.createRadialGradient(x,y,0,x,y,r);st.forEach((s,i)=>g.addColorStop(i/(st.length-1),s));return g};
const R=(x,y,w,h,r,f,s,lw)=>{c.beginPath();c.roundRect(x,y,w,h,r);if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=lw||4;c.stroke()}};
const O=(x,y,r,f,ry)=>{c.beginPath();c.ellipse(x,y,r,ry||r,0,0,TAU);c.fillStyle=f;c.fill()};
const P=(pts,f,s,lw)=>{c.beginPath();pts.forEach((p,i)=>i?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1]));c.closePath();if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=lw;c.stroke()}};
const L=(pts,s,lw,cap='round')=>{c.beginPath();pts.forEach((p,i)=>i?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1]));c.strokeStyle=s;c.lineWidth=lw;c.lineCap=cap;c.lineJoin='round';c.stroke()};
const glow=(x,y,r,col,a=1)=>sv(()=>{c.globalCompositeOperation='lighter';c.globalAlpha*=a;c.fillStyle=rg(x,y,r,col,'rgba(0,0,0,0)');c.fillRect(x-r,y-r,2*r,2*r)});
const shadow=(b,y,col='rgba(0,0,0,.45)')=>{c.shadowBlur=b;c.shadowOffsetY=y;c.shadowColor=col};
const noSh=()=>{c.shadowBlur=0;c.shadowOffsetY=0;c.shadowColor='transparent'};
const T=(s,x,y,size,f='#fff',o={})=>sv(()=>{c.font=`${o.w||900} ${size}px ${o.f||'Unb'}`;c.textAlign=o.a||'center';c.textBaseline='middle';
  if(o.max){const m=c.measureText(s).width;if(m>o.max)c.font=`${o.w||900} ${size*o.max/m}px ${o.f||'Unb'}`}
  if(o.sh!==0)shadow(o.sh||18,6,o.shc||'rgba(0,0,0,.5)');
  if(o.st){c.lineJoin='round';c.strokeStyle=o.st;c.lineWidth=o.lw||12;c.strokeText(s,x,y);noSh()}
  c.fillStyle=f;c.fillText(s,x,y)});
const E=(e,x,y,s,r=0)=>at(x,y,()=>{c.font=`${s}px "Noto Color Emoji"`;c.textAlign='center';c.textBaseline='middle';c.fillStyle='#000';c.fillText(e,0,0)},1,r);
const cache={};
const cached=(k,f,w=W,h=H)=>{if(!cache[k]){const cv=new OffscreenCanvas(w,h),o=c;c=cv.getContext('2d');f();c=o;cache[k]=cv}return cache[k]};
const still=(k,f,x=0,y=0)=>c.drawImage(cached(k,f),x,y);
// mirror everything above yg onto a wet ground
const reflect=(yg,h,a=.35)=>sv(()=>{const cv=c.canvas,m=c.getTransform();c.setTransform(1,0,0,1,0,0);c.globalAlpha=a;c.beginPath();c.rect(0,yg,W,h);c.clip();c.translate(0,2*yg);c.scale(1,-1);c.filter='blur(5px)';c.drawImage(cv,0,yg-h,W,h,0,yg-h,W,h);c.filter='none';c.setTransform(m)});
const stars=(t,n=110,ymax=900)=>{for(let i=0;i<n;i++){c.globalAlpha=.25+.6*Math.abs(Math.sin(t*1.3+i*2.1));O(rnd(i)*W,rnd(i+500)*ymax,.8+rnd(i+90)*2.2,'#fff')}c.globalAlpha=1};
const snow=(t,n=90,a=.8)=>{for(let i=0;i<n;i++){const z=.4+rnd(i+7);c.globalAlpha=a*z*.6;O((rnd(i)*1200+Math.sin(t+i)*30+t*20*z)%1160-40,(rnd(i+300)*H+t*150*z)%H,2+z*4,'#fff')}c.globalAlpha=1};
const cloud=(x,y,s,a,col='255,255,255')=>at(x,y,()=>{for(const[p,q,r]of[[0,0,90],[90,20,70],[-90,22,66],[40,-40,70],[-40,-24,60],[150,36,44],[-150,38,40]]){c.fillStyle=rg(p,q,r*1.5,`rgba(${col},${a})`,`rgba(${col},0)`);c.fillRect(p-r*1.5,q-r*1.5,r*3,r*3)}},s);
const skyline=(y,col,seed,win,hmax=300,wmin=60)=>{let x=-20,i=seed*50;while(x<W+20){const w=wmin+rnd(i)*80,h=80+rnd(i+1)*hmax;R(x,y-h,w,h+10,[6,6,0,0],col);if(win)for(let a=x+12;a<x+w-14;a+=20)for(let b=y-h+16;b<y-12;b+=28)if(rnd(a*3.3+b*7.7)>.55){c.fillStyle=win;c.fillRect(a,b,9,13)}x+=w+4;i+=2}};
const card=(x,y,w,h,f,r=36,b=40)=>sv(()=>{shadow(b,18);R(x,y,w,h,r,f);noSh();R(x+2,y+2,w-4,h-4,r-2,null,'rgba(255,255,255,.28)',3)});
const burst=(x,y,p,col,n=60,rad=320,seed=1)=>{if(p<=0||p>=1)return;sv(()=>{c.globalCompositeOperation='lighter';const e=1-Math.pow(1-p,3);glow(x,y,rad*1.1,col,(1-p)*.45);
  for(let i=0;i<n;i++){const a=i/n*TAU*1+rnd(i+seed)*.2,v=(.55+.45*rnd(i*3+seed))*rad;const px=q=>[x+Math.cos(a)*v*q,y+Math.sin(a)*v*q+140*q*q*p];c.globalAlpha=Math.pow(1-p,.7)*(p>.6?.5+.5*Math.sin(i*9+p*90):1);L([px(Math.max(0,e-.16)),px(e)],col,5*(1-p)+1.5);const[qx,qy]=px(e);O(qx,qy,4*(1-p)+1.5,'#fff')}})};
const confetti=(t,x,y,n=60)=>{if(t<0||t>2.4)return;for(let i=0;i<n;i++){const a=-Math.PI/2+(rnd(i)-.5)*2.4,v=500+rnd(i+9)*800;const px=x+Math.cos(a)*v*t*.7,py=y+Math.sin(a)*v*t+850*t*t;at(px,py,()=>{c.fillStyle=[C.teal,C.org,C.yel,C.red,'#fff'][i%5];c.globalAlpha=cl(2.4-t);c.fillRect(-9,-6,18,12)},1,t*8*rnd(i+3)+i)}};
const stamp=(s,x,y,size,col,p,r=-.12,sub)=>{if(p<=0)return;const k=lerp(2.6,1,out(p*1.2));at(x,y,()=>{c.globalAlpha=cl(p*3);c.font=`900 ${size}px Unb`;const w=Math.max(c.measureText(s).width,sub?360:0)+90,h=size*1.25+(sub?70:40);sv(()=>{shadow(40,14);R(-w/2,-h/2,w,h,26,col)});R(-w/2+10,-h/2+10,w-20,h-20,18,null,'rgba(255,255,255,.75)',5);T(s,0,sub?-22:3,size,'#fff',{sh:6});if(sub)T(sub,0,size*.5+16,34,'#fff',{sh:4,max:w-60})},k,r)};
const pill=(s,x,y,size,f,col='#fff',p=1,r=0,w=700)=>{if(p<=0)return;at(x,y,()=>{c.font=`${w} ${size}px Unb7`;const m=c.measureText(s).width;sv(()=>{shadow(24,8);R(-m/2-size*.8,-size*.95,m+size*1.6,size*1.9,size,f)});R(-m/2-size*.8+2,-size*.95+2,m+size*1.6-4,size*1.9-4,size-2,null,'rgba(255,255,255,.3)',3);T(s,0,2,size,col,{sh:0,f:'Unb7',w:700})},back(p),r)};
const arrowUp=(x,y,s,col)=>at(x,y,()=>P([[0,-50],[46,0],[20,0],[20,50],[-20,50],[-20,0],[-46,0]],col),s);
const xmark=(x,y,s,p)=>{if(p>0)at(x,y,()=>{shadow(16,6);L([[-60,-60],[lerp(-60,60,out(p*2)),lerp(-60,60,out(p*2))]],C.red,30);if(p>.4)L([[60,-60],[lerp(60,-60,out((p-.4)*2)),lerp(-60,60,out((p-.4)*2))]],C.red,30)},s)};
const wheel=(x,y,r,rot)=>at(x,y,()=>{O(0,0,r,'#0d0f14');O(0,0,r*.62,lg(-r,-r,r,r,'#eef2f6','#7e8894'));for(let i=0;i<5;i++)at(0,0,()=>R(-r*.07,-r*.55,r*.14,r*.5,3,'#3a424d'),1,rot+i*TAU/5);O(0,0,r*.14,'#20252c')});
// side-view car, nose to the right; origin = ground centre, ~520 wide
const car=(x,y,s,t,o={})=>at(x,y,()=>{O(0,4,275,'rgba(0,0,0,.45)',20);const b=o.body||['#ff6b57','#b3182b'];
  const body=()=>{c.beginPath();c.moveTo(-255,-40);c.bezierCurveTo(-268,-100,-250,-118,-205,-124);c.bezierCurveTo(-150,-190,-120,-205,-20,-205);c.bezierCurveTo(60,-205,95,-170,140,-126);c.bezierCurveTo(215,-118,258,-100,260,-60);c.lineTo(258,-34);c.lineTo(-250,-34);c.closePath()};
  body();c.fillStyle=lg(0,-205,0,-34,b[0],b[1]);c.fill();
  sv(()=>{body();c.clip();if(o.police){c.fillStyle='#1557c9';c.fillRect(-270,-104,540,38);c.fillStyle='#d8f03a';c.fillRect(-270,-70,540,8);at(-15,-84,()=>T('POLIZEI',0,0,30,'#fff',{sh:0}),Math.sign(s),0,1)}c.fillStyle='rgba(255,255,255,.28)';c.fillRect(-270,-126,540,6);c.fillStyle='rgba(0,0,0,.25)';c.fillRect(-270,-48,540,20)});
  c.beginPath();c.moveTo(-172,-128);c.bezierCurveTo(-130,-180,-110,-188,-30,-188);c.lineTo(-30,-128);c.closePath();c.fillStyle=lg(0,-190,0,-126,'#bfe6ff','#24405f');c.fill();
  c.beginPath();c.moveTo(-16,-188);c.bezierCurveTo(45,-188,70,-166,108,-128);c.lineTo(-16,-128);c.closePath();c.fill();
  O(-150,-38,52,'#10131a');O(150,-38,52,'#10131a');wheel(-150,-36,42,(o.rot||0));wheel(150,-36,42,(o.rot||0));
  R(226,-98,32,20,8,'#fffbe0');R(-258,-100,22,24,6,'#ff2b2b');
  if(o.light!==0){sv(()=>{c.globalCompositeOperation='lighter';P([[250,-96],[760,-190],[760,20],[250,-76]],lg(250,0,760,0,o.police?'rgba(255,240,190,.16)':'rgba(255,240,190,.5)','rgba(255,240,190,0)'))});glow(246,-88,o.police?40:70,'rgba(255,240,190,.9)')}
  if(o.police&&DATA.cfg.calm){R(-70,-222,100,20,9,'#0a3fae');O(-48,-212,13,'#9fd0ff');O(8,-212,13,'#9fd0ff');glow(-20,-214,240,'rgba(40,120,255,.8)',.3+.12*Math.sin(t*1.5+(o.ph||0)))}else if(o.police){const f=Math.floor(t*7+(o.ph||0))%2;R(-70,-222,100,20,9,'#0a3fae');O(-48+f*56,-212,13,'#9fd0ff');glow(-48+f*56,-214,300,'rgba(40,120,255,.95)',.6)}
},s*(1),0,Math.abs(s));

// ---------------- hosts ----------------
const HOST={rafael:{skin:['#e9b48c','#c48257'],hair:'#1d1512',top:['#22e0c8','#0a7f78'],dark:'#066059'},klaus:{skin:['#f6cdaa','#d99770'],hair:'#8b6a4a',top:['#ff9d4d','#cf4e14'],dark:'#9c3a0d'}};
function host(who,x,y,s,t,o={}){const h=HOST[who],K=who==='klaus',env=DATA.env[who],fi=t*30,i0=Math.floor(fi),m=cl(lerp(env[i0]||0,env[i0+1]||0,fi-i0)*1.15);
  const ts=o.sway??t,sp=o.talk||0,ph=K?0:2.3,bob=Math.sin(ts*2.1+ph)*4+m*-9,tilt=Math.sin(ts*1.3+ph)*.03+(o.tilt||0)+sp*Math.sin(t*5.2)*.028,bl=t>1&&(t*.31+ph)%1<.035||t>1&&(t*.23+ph*2)%1<.03?0.08:1;
  const mood=o.mood||'',fc={smile:0,brow:0,frown:0,wide:0,...(o.face||{})},live=!!o.face;
  at(x,y+bob*.4,()=>{
    if(sp>0&&!DATA.cfg.formal)glow(0,-60,420,K?'rgba(255,138,60,.55)':'rgba(25,211,189,.5)',sp*.8);
    // body
    c.beginPath();c.moveTo(-215,330);c.bezierCurveTo(-225,170,-190,118,-70,96);c.lineTo(70,96);c.bezierCurveTo(190,118,225,170,215,330);c.closePath();c.fillStyle=lg(-200,90,200,330,h.top[0],h.top[1]);c.fill();
    c.strokeStyle='rgba(255,255,255,.35)';c.lineWidth=5;c.beginPath();c.moveTo(-205,215);c.bezierCurveTo(-190,140,-150,118,-80,102);c.stroke();
    if(K){P([[-52,92],[52,92],[0,215]],'#f7f7fb');P([[-14,112],[14,112],[20,200],[0,222],[-20,200]],'#1d3557');P([[-70,94],[-46,86],[0,220],[-20,250]],h.dark);P([[70,94],[46,86],[0,220],[20,250]],h.dark)}
    else if(DATA.cfg.formal){P([[-52,92],[52,92],[0,215]],'#f7f7fb');L([[0,120],[0,205]],'#d5dbe6',4);P([[-70,94],[-46,86],[0,220],[-20,250]],h.dark);P([[70,94],[46,86],[0,220],[20,250]],h.dark)}
    else{c.beginPath();c.ellipse(0,104,96,36,0,0,TAU);c.fillStyle=h.dark;c.fill();L([[-34,128],[-38,205]],'#eafffb',7);L([[34,128],[38,195]],'#eafffb',7);T('R',0,250,54,'rgba(255,255,255,.85)',{sh:0})}
    // arm gesture while talking / reacting
    const g=o.arm??(sp*(.55+.45*Math.sin(t*3.1+ph)));
    if(g>.02){const sd=K?1:-1,ex=sd*lerp(210,232,g),ey=lerp(330,70,g)+Math.sin(t*6)*8*sp;L([[sd*185,200],[sd*238,lerp(330,245,g)],[ex,ey]],h.top[1],62);L([[sd*185,196],[sd*234,lerp(330,240,g)]],h.top[0],18);
      at(ex,ey-28,()=>{O(0,0,36,lg(0,-36,0,36,...h.skin));for(let i=0;i<4;i++)L([[-20+i*13,-14],[-26+i*17,-54+Math.abs(i-1.5)*6]],h.skin[0],15);L([[sd*-24,4],[sd*-48,-20]],h.skin[0],15)},1,sd*.15+Math.sin(t*4)*.1*sp)}
    R(-36,40,72,76,30,h.skin[1]);
    at((o.turn||0)*9,bob*.6+(o.nod||0),()=>{at(0,0,()=>{
      // head
      O(-104,-28,20,h.skin[1],28);O(104,-28,20,h.skin[1],28);
      if(!K){O(0,-88,118,h.hair,82)}
      c.beginPath();c.moveTo(-100,-60);c.bezierCurveTo(-104,30,-70,88,0,90);c.bezierCurveTo(70,88,104,30,100,-60);c.bezierCurveTo(96,-140,-96,-140,-100,-60);c.closePath();c.fillStyle=DATA.cfg.refined&&!K?lg(-90,-120,90,90,'#ecba93','#d9a077'):lg(-90,-120,90,90,...h.skin);c.fill();
      sv(()=>{c.clip();if(DATA.cfg.refined){c.fillStyle=lg(10,0,104,0,'rgba(120,40,10,0)',`rgba(120,40,10,${K?.2:.16})`);c.fillRect(-110,-150,220,250)}else{c.fillStyle='rgba(120,40,10,.16)';c.beginPath();c.ellipse(80,20,70,130,0,0,TAU);c.fill()}
        if(!K&&!DATA.cfg.refined){c.fillStyle='rgba(40,25,20,.28)';c.beginPath();c.ellipse(0,92,92,62,0,0,TAU);c.fill()}if(!DATA.cfg.refined){O(-62,22,24,'rgba(255,90,80,.2)',16);O(62,22,24,'rgba(255,90,80,.2)',16)}else{if(K){c.fillStyle='rgba(90,35,15,.13)';c.beginPath();c.ellipse(0,102,86,26,0,0,TAU);c.fill()}c.fillStyle='rgba(255,235,210,.16)';c.beginPath();c.ellipse(-30,-74,46,24,0,0,TAU);c.fill()}});
      if(K){c.beginPath();c.moveTo(-110,-24);c.bezierCurveTo(-138,-140,-90,-206,10,-196);c.bezierCurveTo(100,-206,136,-120,108,-24);c.bezierCurveTo(102,-70,84,-92,50,-104);c.bezierCurveTo(0,-84,-60,-92,-78,-112);c.bezierCurveTo(-92,-90,-100,-70,-110,-24);c.closePath();c.fillStyle=lg(-60,-200,60,-30,'#8d6a4c','#4a3324');c.fill()}
      else if(DATA.cfg.refined){c.beginPath();c.moveTo(-104,-22);c.bezierCurveTo(-128,-110,-108,-186,-34,-192);c.bezierCurveTo(20,-214,112,-190,112,-104);c.bezierCurveTo(114,-70,108,-44,104,-22);c.bezierCurveTo(100,-56,94,-82,82,-100);c.bezierCurveTo(40,-116,-20,-104,-70,-112);c.bezierCurveTo(-90,-92,-98,-60,-104,-22);c.closePath();c.fillStyle=lg(-60,-200,60,-30,'#3a2a23','#17100e');c.fill();sv(()=>{c.clip();c.strokeStyle='rgba(255,225,200,.10)';c.lineWidth=7;for(let i=0;i<7;i++){c.beginPath();c.moveTo(-84+i*28,-116);c.quadraticCurveTo(-92+i*30,-160,-54+i*28,-196);c.stroke()}})}
      else for(let i=0;i<13;i++){const a=Math.PI+i/12*Math.PI;O(Math.cos(a)*92,-78+Math.sin(a)*62,34,i%2?'#2a1e19':h.hair);if(i<9)O(-64+i*16,-112-(i%3)*10,30,i%2?h.hair:'#30231d')}
      if(!DATA.cfg.refined)sv(()=>{c.globalCompositeOperation='lighter';c.strokeStyle=K?'rgba(255,190,120,.4)':'rgba(120,255,240,.4)';c.lineWidth=7;c.lineCap='round';c.beginPath();c.moveTo(-99,-40);c.bezierCurveTo(-100,30,-68,82,-14,87);c.stroke();c.strokeStyle=K?'rgba(255,255,255,.22)':'rgba(255,255,255,0)';c.lineWidth=12;c.beginPath();c.arc(-10,-60,112,Math.PI*1.15,Math.PI*1.5);c.stroke()});
      // eyes
      const wide=mood==='shock'?1.35:DATA.cfg.formal?.78:1,lk=o.look||0;
      if(DATA.cfg.refined)for(const q of[-1,1])at(q*40,-26,()=>{const hh=Math.max(1.5,(13.5+fc.wide*6-fc.smile*3.5)*bl);const eh=hh;O(0,0,20,'#fdfdfd',hh);if(bl>.5){sv(()=>{c.beginPath();c.ellipse(0,0,20,hh,0,0,TAU);c.clip();O(lk*6,1,11,K?'#4d6f8f':'#5a3a22');O(lk*6,1,5.5,'#120c0c');O(lk*6+4,-4,2.6,'#fff')})}c.strokeStyle='rgba(50,25,15,.75)';c.lineWidth=4;c.beginPath();c.moveTo(-21,-1);c.quadraticCurveTo(0,-hh*1.25-3,21,-1);c.stroke()});
      else for(const q of[-1,1])at(q*40,-26,()=>{O(0,0,22*wide**.5,'#fff',Math.max(2,24*wide*bl*(mood==='sad'?.7:1)));if(bl>.5){O(lk*8,2,11,'#22181a');O(lk*8+4,-3,4,'#fff')}});
      const br=live?-fc.brow*17-m*5+fc.frown*5:mood==='shock'?-20:mood==='sad'?0:-m*8;for(const q of[-1,1])L([[q*62,-62+br+(mood==='sad'?8:0)],[q*40,-70+br],[q*20,-62+br+(live?fc.frown*-9+(o.quirk||0)*q*7:mood==='sad'?-12:mood==='sus'?10*q:0)]],K?'#6b4d33':'#17100e',DATA.cfg.refined?8:11);
      if(K){c.strokeStyle='#1d2433';c.lineWidth=7;for(const q of[-1,1]){c.beginPath();c.roundRect(q*42-34,-56,68,60,22);c.stroke();c.fillStyle='rgba(180,230,255,.14)';c.fill()}L([[-9,-32],[9,-32]],'#1d2433',7)}
      c.beginPath();c.moveTo(-4,-14);c.quadraticCurveTo(20,16,-6,18);c.strokeStyle=h.skin[1];c.lineWidth=8;c.stroke();
      // mouth
      if(live){const my=52,vw=.5+.5*Math.sin(fi*.83+Math.sin(fi*.37)*2.2),w=lerp(19,27,vw)+fc.smile*9-fc.wide*4,h=m*lerp(25,14,vw)+fc.wide*7,cy=-fc.smile*8+fc.frown*4;if(h>3.5){c.beginPath();c.moveTo(-w,my+cy);c.quadraticCurveTo(0,my-h*.55+fc.smile*3,w,my+cy);c.quadraticCurveTo(w*.62,my+h*1.25+fc.smile*5,0,my+h*1.3+fc.smile*5);c.quadraticCurveTo(-w*.62,my+h*1.25+fc.smile*5,-w,my+cy);c.closePath();c.fillStyle='#541320';c.fill();c.strokeStyle='rgba(120,45,40,.85)';c.lineWidth=4;c.stroke();sv(()=>{c.clip();c.fillStyle='#fdfdfb';c.beginPath();c.ellipse(0,my-h*.42+fc.smile*2,w*.82,5+fc.smile*3,0,0,TAU);c.fill();O(0,my+h*1.3+5,w*.6,'#dc6370',h*.55)})}else{c.beginPath();c.moveTo(-w,my+cy);c.quadraticCurveTo(0,my+4+fc.smile*13-fc.frown*7,w,my+cy);c.strokeStyle='#7c2a2a';c.lineWidth=6;c.lineCap='round';c.stroke()}if(fc.smile>.25){c.strokeStyle=`rgba(110,50,30,${.45*fc.smile})`;c.lineWidth=4;for(const q of[-1,1]){c.beginPath();c.moveTo(q*(w+7),my-20);c.quadraticCurveTo(q*(w+17),my-6,q*(w+9),my+6);c.stroke()}}if(fc.frown>.3){c.strokeStyle=`rgba(90,45,25,${.45*fc.frown})`;c.lineWidth=3.5;for(const q of[-1,1])L([[q*6,-78],[q*5,-64]],c.strokeStyle,3.5)}}
      const my=DATA.cfg.refined?52:48,op=m*(DATA.cfg.refined?20:30)+(mood==='shock'?20:0);
      if(live){}else if(op>4){c.beginPath();c.ellipse(0,my+4,20+m*13,op*.72+3,0,0,TAU);c.fillStyle='#5a1420';c.fill();sv(()=>{c.clip();c.fillStyle='#fff';c.fillRect(-30,my-op*.72-2,60,9);O(0,my+op*.72+4,18,'#ff6b7a',9)})}
      else{c.beginPath();const k=mood==='sad'?-10:12;c.moveTo(-26,my);c.quadraticCurveTo(0,my+k,26,my);c.strokeStyle='#7c2a2a';c.lineWidth=7;c.lineCap='round';c.stroke()}
      if(K){c.beginPath();c.moveTo(-46,38);c.quadraticCurveTo(-20,16,0,26);c.quadraticCurveTo(20,16,46,38);c.quadraticCurveTo(20,42,0,36);c.quadraticCurveTo(-20,42,-46,38);c.fillStyle='#7d5c3d';c.fill()}
      if(o.phones){c.lineCap='round';for(const[w,k]of[[24,'#0f1626'],[12,'#39465f']]){c.strokeStyle=k;c.lineWidth=w;c.beginPath();c.moveTo(-116,-40);c.bezierCurveTo(-128,-262,128,-262,116,-40);c.stroke()}for(const q of[-1,1]){R(q*118-24,-74,48,92,22,'#0f1626');R(q*122-13,-56,26,56,13,o.phones)}}
    },1,tilt)})},s)}
