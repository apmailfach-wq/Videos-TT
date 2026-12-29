// Music video for the news track: both hosts nod along with headphones and sing the hook in turns.
Object.assign(HOST.klaus,{top:['#34425a','#1d2738'],dark:'#141c2a'});Object.assign(HOST.rafael,{top:['#41506b','#273349'],dark:'#1a2333'});
const F='Inter',N='#0e1b30',INK='#151d2c',WH=1320,BLU='#1a5fc4',RED='#a3212c',GRY='#2b3444';
const X=(s,x,y,size,col=N,w=600,o={})=>T(s,x,y,size,col,{f:F,w,sh:0,a:'left',...o});
const q=(l,p,o)=>cue(l,p,o),fade=(p,f)=>{if(p<=0)return;c.save();c.globalAlpha*=cl(p);f();c.restore()};
const wrap=(s,size,w,max)=>{c.font=`${w} ${size}px ${F}`;const o=[];let l='';for(const x of s.split(' ')){if(l&&c.measureText(l+' '+x).width>max){o.push(l);l=x}else l=l?l+' '+x:x}o.push(l);return o};
// outlined shapes
const B=(x,y,w,h,f,r=0,lw=5)=>R(x,y,w,h,r,f,INK,lw),PO=(p,f,lw=5)=>P(p,f,INK,lw),LI=(p,col,w,o=9)=>{L(p,INK,w+o);L(p,col,w)};
const CI=(x,y,r,f,ry,lw=5)=>{O(x,y,r,f,ry);c.strokeStyle=INK;c.lineWidth=lw;c.stroke()};
const PA=(f,col,lw=5)=>{c.beginPath();f();c.closePath();c.fillStyle=col;c.fill();if(lw){c.strokeStyle=INK;c.lineWidth=lw;c.lineJoin='round';c.stroke()}};
const room=()=>{c.fillStyle=lg(0,WH-10,0,H,'#0d1524','#1a2942','#0b1220');c.fillRect(0,WH-10,W,H);c.fillStyle='#05080f';c.fillRect(0,WH-8,W,22);c.fillStyle=lg(0,0,W,0,'rgba(77,163,255,.25)','#7cc0ff','rgba(77,163,255,.25)');c.fillRect(0,WH+14,W,5);glow(540,WH+16,620,'rgba(70,140,230,.45)',.55);for(let i=1;i<6;i++){c.fillStyle='rgba(0,0,0,.35)';c.fillRect(i*180,WH+20,3,400)}};
const desk=()=>{sv(()=>{shadow(40,-12,'rgba(0,0,0,.5)');c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.lineTo(W+40,H);c.lineTo(-40,H);c.closePath();c.fillStyle=lg(0,1630,0,H,'#24344f','#121c2e');c.fill()});
  c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.lineTo(W+40,1702);c.quadraticCurveTo(540,1650,-40,1702);c.closePath();c.fillStyle=lg(0,0,W,0,'#8a5f3e','#c08d60','#8a5f3e');c.fill();c.strokeStyle='rgba(255,235,210,.55)';c.lineWidth=3;c.beginPath();c.moveTo(-40,1660);c.quadraticCurveTo(540,1604,W+40,1660);c.stroke();
  c.strokeStyle='#5fb0ff';c.lineWidth=5;c.beginPath();c.moveTo(-40,1712);c.quadraticCurveTo(540,1660,W+40,1712);c.stroke();
  for(const[x,y,r]of[[285,1650,-.03],[795,1650,.03]])at(x,y,()=>{c.transform(1,0,-.25,.42,0,0);R(-86,-38,172,62,4,'#f4f6f9');for(let i=0;i<3;i++)R(-68,-24+i*15,110+(i%2)*22,5,2,'#aeb9c8')},1,r);
  for(const[x,y,l,a1,a2,tx]of[[432,1642,'K','#f1f4f8','#b4bfcd','#1a5fc4'],[942,1650,'R','#2f7fd6','#1b4f92','#fff']])at(x,y,()=>{c.strokeStyle=a2;c.lineWidth=8;c.beginPath();c.arc(27,-20,14,-1.4,1.4);c.stroke();R(-26,-48,52,56,[3,3,12,12],lg(-26,0,26,0,a1,a2));O(0,-48,26,a2,7);O(0,-48,21,'#4a2d1c',5);X(l,0,-17,30,tx,800,{a:'center'})},1.08);
  X('Klaus',285,1752,40,'#fff',700,{a:'center'});X('Rafael',795,1752,40,'#fff',700,{a:'center'});R(534,1732,12,40,3,'#4da3ff')};
const main=document.getElementById('cv').getContext('2d');
const E4=60/121,BAR=4*E4,DROP=2*BAR,END=18*BAR;
const wall=()=>{c.fillStyle=lg(0,0,0,WH,'#16406f','#081426');c.fillRect(0,0,W,WH);glow(540,560,760,'rgba(77,163,255,.30)',1)};
// one smooth nod per beat, lowest on the kick
const beat=t=>t<DROP?.35*(.5+.5*Math.cos(t/E4*Math.PI)):t<END+.2?.5+.5*Math.cos(t/E4*TAU):0;
function frame(t){c=main;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;still('room0',room);still('wall',wall);
  const g=DATA.groove,f=Math.min(g.length-1.01,t*30),i=Math.floor(f),n=g[0].length,on=pr(t,0,.5),b=beat(t);
  for(let k=0;k<3;k++){const u=(t/BAR/2+k/3)%1;c.strokeStyle=`rgba(140,195,255,${.13*Math.sin(u*Math.PI)})`;c.lineWidth=5;c.beginPath();c.arc(540,520,250+u*420,0,TAU);c.stroke()}
  at(540,520,()=>{R(-312,-172,18,334,9,'#4da3ff');X('News',-264,-72,206,'#fff',800);X('für dich',-258,98,122,'#cfe3f8',700)},1+.018*b*on);
  // level bars, mirrored around the centre, smoothed
  const bw=26,gap=14;for(let k=0;k<n*2;k++){const j=k<n?n-1-k:k-n,v=lerp(g[i][j],g[i+1][j],f-i),h=14+v*210,x=540+(k-n)*(bw+gap)+gap/2;R(x,1000-h/2,bw,h,13,k%2?'#4da3ff':'#7dbbff')}
  const cta=io(pr(t,DROP+BAR*2,.6));fade(cta,()=>{c.font=`700 44px ${F}`;const s='Nimm den Sound für dein Video',w=c.measureText(s).width+88;R(540-w/2,1168,w,88,44,'#fff');X(s,540,1213,44,N,700,{a:'center'})});
  c.fillStyle='#05080f';c.fillRect(0,WH-6,W,6);
  for(const[id,x]of[['klaus',285],['rafael',795]]){const K=id==='klaus',e=DATA.env[id],z=Math.min(e.length-1,Math.round(t*30)),sing=DATA.sing.some(([w,a,d])=>(w===id||w==='both')&&t>a-.15&&t<d),p=DATA.sing.reduce((m,[w,a])=>Math.max(m,t>a-.2?a:0),0),q=io(pr(t,p-.2,.35)),was=DATA.sing.filter(v=>v[1]<p).pop(),
      T1=w=>!w?.0:w==='both'?.0:w===id?.1*(K?1:-1):.75*(K?1:-1),cur=DATA.sing.find(v=>v[1]===p),turn=lerp(T1(was&&was[0]),T1(cur&&cur[0]),q)*(t<END?1:0),sway=Math.sin(t/BAR*Math.PI+(K?0:.5));
    host(id,x,1478,.86,t,{sway:t*.4,look:turn*.9,turn,tilt:sway*.05*(t<DROP?.4:1)+turn*.03,nod:b*17,face:{smile:sing?.75:.6,brow:.35+(sing?.35:0)+b*.12,frown:0,wide:sing?.1:0},arm:0,phones:K?'#e8edf4':'#4da3ff'})}
  still('desk',desk)}
