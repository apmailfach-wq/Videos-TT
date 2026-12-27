// NODE_PATH=$(npm root -g) node logo.js  -> ../../logo/
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),O=path.join(__dirname,'../../logo');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']}),p=await b.newPage();await p.goto('file://'+path.join(__dirname,'index.html'));
await p.addScriptTag({content:'window.DATA={env:{klaus:[.35,.35],rafael:[.75,.75]},lines:[]}'});await p.addScriptTag({content:fs.readFileSync(path.join(__dirname,'engine.js'),'utf8')});
await p.evaluate(()=>Promise.all(['900 40px Unb','700 40px Unb7'].map(f=>document.fonts.load(f))));
const r=await p.evaluate(()=>{const mk=(n,round)=>{const cv=new OffscreenCanvas(n,n);c=cv.getContext('2d');c.scale(n/1080,n/1080);c.imageSmoothingQuality='high';
 if(round){c.beginPath();c.arc(540,540,540,0,TAU);c.clip()}
 c.fillStyle=lg(0,0,1080,1080,'#0c3f63','#071a3a','#050b1e');c.fillRect(0,0,1080,1080);
 sv(()=>{c.translate(540,560);for(let i=0;i<16;i++){c.rotate(TAU/16);P([[0,0],[1000,-95],[1000,95]],i%2?'rgba(25,211,189,.13)':'rgba(255,138,60,.13)')}});
 glow(300,520,520,'rgba(255,138,60,.55)');glow(780,520,520,'rgba(25,211,189,.55)');
 host('klaus',345,520,1.62,0,{look:1});host('rafael',740,535,1.62,0,{look:-1,mood:'shock'});
 // banner
 sv(()=>{shadow(50,-8);c.beginPath();c.moveTo(0,735);c.quadraticCurveTo(540,685,1080,735);c.lineTo(1080,1080);c.lineTo(0,1080);c.closePath();c.fillStyle=lg(0,700,0,1080,'#12304f','#050b1a');c.fill()});
 c.beginPath();c.moveTo(0,735);c.quadraticCurveTo(540,685,1080,735);c.strokeStyle=lg(0,0,1080,0,C.org,C.teal);c.lineWidth=16;c.stroke();
 T('HEISST',540,797,92,'#fff',{sh:8});T('FÜR DICH',540,900,112,C.yel,{sh:12,max:570});
 c.beginPath();c.arc(540,540,522,0,TAU);c.strokeStyle=lg(0,0,1080,1080,C.org,C.yel,C.teal);c.lineWidth=36;c.stroke();return cv};
 const u=async cv=>{const x=new Uint8Array(await(await cv.convertToBlob({type:'image/png'})).arrayBuffer());let s='';for(const v of x)s+=String.fromCharCode(v);return btoa(s)};
 return Promise.all([u(mk(1080,0)),u(mk(1080,1))])});
fs.writeFileSync(O+'/logo-tiktok.png',Buffer.from(r[0],'base64'));fs.writeFileSync(O+'/logo-rund-transparent.png',Buffer.from(r[1],'base64'));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
