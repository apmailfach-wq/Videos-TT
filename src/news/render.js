// node render.js <ep> [preview t1 t2 ...]   -> ../../build/<ep>/
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),path=require('path');
const ep=process.argv[2],B=path.resolve(__dirname,'../../build',ep),FPS=+(process.env.FPS||60),N=4;
async function page(){const b=await chromium.launch({args:['--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e.stack);process.exit(1)});
  await p.goto('file://'+path.join(__dirname,'index.html'));const I=path.join(__dirname,ep,'img');if(fs.existsSync(I)){await p.evaluate(async m=>{window.IMG={};for(const[k,u]of m){const i=new Image();i.src=u;await i.decode();IMG[k]=await createImageBitmap(i)}},fs.readdirSync(I).filter(f=>f.endsWith('.jpg')).map(f=>[f.slice(0,-4),'data:image/jpeg;base64,'+fs.readFileSync(path.join(I,f)).toString('base64')]));if(fs.existsSync(I+'/geo.js'))await p.addScriptTag({content:fs.readFileSync(I+'/geo.js','utf8')})}
  for(const f of[path.join(B,'data.js'),path.join(__dirname,'engine.js'),path.join(__dirname,ep,'scenes.js')])await p.addScriptTag({content:fs.readFileSync(f,'utf8')});
  await p.evaluate(()=>Promise.all(['900 40px Unb','700 40px Unb7','700 40px Cav'].map(f=>document.fonts.load(f))));return[b,p]}
// globe frames (globus/render.mjs) are loaded one by one, only those a moment needs
const glob=async(p,t)=>{const need=await p.evaluate(t=>{const n=window.globNeed?globNeed(t):[];window.GLOB=Object.fromEntries(n.filter(k=>window.GLOB&&GLOB[k]).map(k=>[k,GLOB[k]]));return n.filter(k=>!GLOB[k])},t);
  for(const k of need){const u='data:image/jpeg;base64,'+fs.readFileSync(path.join(B,'globus',k+'.jpg')).toString('base64');await p.evaluate(async([k,u])=>{const i=new Image();i.src=u;await i.decode();GLOB[k]=await createImageBitmap(i)},[k,u])}};
const shot=async(p,t,q=.95)=>(await glob(p,t),0)||Buffer.from((await p.evaluate(([t,q])=>{frame(t);return cv.toDataURL('image/jpeg',q)},[t,q])).slice(23),'base64');
(async()=>{
  if(process.argv[3]==='preview'){const[b,p]=await page();fs.mkdirSync(B+'/stills',{recursive:true});for(const t of process.argv.slice(4)){const s=Date.now();fs.writeFileSync(`${B}/stills/${(+t).toFixed(2).padStart(6,'0')}.jpg`,await shot(p,+t));console.log(t,Date.now()-s,'ms')}return b.close()}
  if(process.argv[3]==='check'){const dur=+process.argv[4];const bad=(await Promise.all([0,1,2,3].map(async k=>{const[b,p]=await page();const r=await p.evaluate(([k,dur])=>{const e=[];window.CHECK=1;for(let t=k/20;t<dur;t+=.2)try{frame(t);main.getImageData(0,0,1,1)}catch(x){e.push(t.toFixed(2)+' '+x.message)}return e},[k,dur]);await b.close();return r}))).flat();console.log(bad.length?bad.join('\n'):'all frames ok');process.exit(bad.length?1:0)}
  const dur=JSON.parse(fs.readFileSync(B+'/data.js','utf8').slice(12)).dur,n=Math.floor(dur*FPS);
  await Promise.all([...Array(N).keys()].filter(k=>!process.env.SEG||process.env.SEG.split(',').includes(''+k)).map(async k=>{const[b,p]=await page(),a=Math.floor(n*k/N),z=Math.floor(n*(k+1)/N);
    const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-c:v','libx264','-preset','medium','-crf','20','-threads','1','-pix_fmt','yuv420p','-color_range','tv',`${B}/p${k}.mp4`],{stdio:['pipe','inherit','inherit']});
    for(let i=a;i<z;i++){if(!ff.stdin.write(await shot(p,i/FPS)))await new Promise(r=>ff.stdin.once('drain',r));if((i-a)%400===0)console.log(k,i-a,'/',z-a)}
    ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close()}));
  fs.writeFileSync(B+'/list.txt',[...Array(N).keys()].map(k=>`file 'p${k}.mp4'`).join('\n'));
  execFileSync('ffmpeg',['-y','-v','error','-f','concat','-safe','0','-i',B+'/list.txt','-i',B+'/mix.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',B+'/out.mp4']);console.log('done')
})().catch(e=>{console.error('RENDER FAILED',e.message);process.exit(1)});
