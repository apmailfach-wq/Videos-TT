// node cover.cjs -> nie-abgeschickt-cover-*.png (everything important inside the 3:4 crop of the profile grid)
const{chromium}=require('playwright'),fs=require('fs'),path=require('path'),H=__dirname,F=JSON.parse(fs.readFileSync(H+'/folgen.json'));
const C={chef:['3-chef',['ICH','KÜNDIGE!!!'],['Der Chef schreibt','um 23 Uhr.']],jonas:['2-jonas',['Ich liebe','dich.'],['Morgen','heiratet er.']],papa:['1-papa',['Bin gut','angekommen.'],['Papa antwortet','seit drei Jahren nicht.']]};
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.goto('file://'+H+'/index.html');await p.addScriptTag({content:fs.readFileSync(H+'/engine.js','utf8')});
for(const n in C){const u=await p.evaluate(async([f,[,msg,hook]])=>{await Promise.all(['80px IS','italic 80px IS','600 40px Inter'].map(x=>document.fonts.load(x)));start(f,{});c=main;c.setTransform(1,0,0,1,0,0);room(3);c.fillStyle='rgba(4,6,14,.30)';c.fillRect(0,0,W,H);
const tint=f.ton==='liebe'?'#ffc3d2':f.ton==='lustig'?'#b9f0d6':'#bcd3ff';c.shadowColor='rgba(0,0,0,.55)';c.shadowBlur=26;
let z=150;for(const l of hook)z=fit(l,z,'',900)<z?fit(l,z,'',900):z;hook.forEach((l,i)=>T(l,540,500+i*z*1.02,`${z}px ${SE}`,'#fff','center'));
let s=170;for(const l of msg)s=Math.min(s,fit(l,s,'italic ',740));const bw=900,bh=s*1.08*2+150,x=90,y=770;c.shadowBlur=0;c.shadowColor='transparent';
c.beginPath();c.roundRect(x,y,bw,bh,90);c.fillStyle='rgba(8,11,20,.62)';c.fill();c.strokeStyle='#fff';c.lineWidth=9;c.lineCap='round';c.lineJoin='round';c.setLineDash([34,30]);c.stroke();c.setLineDash([]);c.beginPath();c.moveTo(x+bw-250,y+bh+8);c.lineTo(x+bw-150,y+bh+92);c.lineTo(x+bw-150,y+bh+8);c.stroke();
msg.forEach((l,i)=>T(l,x+72,y+75+s*.84+i*s*1.08,`italic ${s}px ${SE}`,tint));c.font=`italic ${s}px ${SE}`;const w=c.measureText(msg[1]).width;RR(x+72+w+22,y+75+s*1.08+s*.06,10,s*.92,5,'#fff');
c.font=`600 46px ${UI}`;const tw=c.measureText('Nie abgeschickt').width;c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=20;sign(540-tw/2-22,1478,.95);T('Nie abgeschickt',540-tw/2+28,1492,`600 46px ${UI}`,'#fff');c.shadowColor='transparent';return cv.toDataURL('image/png')},[F[n],C[n]]);
fs.writeFileSync(path.join(H,`../../nie-abgeschickt-cover-${C[n][0]}.png`),Buffer.from(u.slice(22),'base64'))}await b.close()})();
