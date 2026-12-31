// node render.js            -> ../../neujahr-video.mp4 (parallel in Segmenten)
// node render.js preview 1 9 20  -> Standbilder in build/neujahr/stills/
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),path=require('path'),os=require('os');
const ROOT=path.resolve(__dirname,'../..'),B=path.join(ROOT,'build/neujahr'),FPS=30;
const TL=JSON.parse(fs.readFileSync(path.join(B,'timeline.json')));
async function page(br){const p=await br.newPage();p.on('pageerror',e=>{console.error(e);process.exit(1)});
  await p.goto('file://'+path.join(__dirname,'scene.html'));await p.evaluate(t=>setup(t),TL);return p}
const grab=async(p,t,q)=>Buffer.from(await p.evaluate(([t,q])=>frame(t,q),[t,q]),'base64');
(async()=>{
  const a=process.argv.slice(2);
  if(a[0]==='preview'){const br=await chromium.launch(),p=await page(br),d=path.join(B,'stills');fs.mkdirSync(d,{recursive:true});
    for(const t of a.slice(1))fs.writeFileSync(path.join(d,`${t.padStart(5,'0')}.jpg`),await grab(p,+t,.9));return br.close()}
  const N=Math.floor(TL.total*FPS),K=Math.min(4,os.cpus().length),t0=Date.now();
  const segs=await Promise.all([...Array(K).keys()].map(async k=>{
    const br=await chromium.launch(),p=await page(br),f=path.join(B,`seg${k}.mp4`);
    const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','1','-preset','veryfast','-crf','18','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f],{stdio:['pipe','inherit','inherit']});
    const done=new Promise((ok,no)=>ff.on('close',c=>c?no(Error('ffmpeg '+c)):ok()));
    for(let i=Math.floor(N*k/K);i<Math.floor(N*(k+1)/K);i++)if(!ff.stdin.write(await grab(p,i/FPS,.95)))await new Promise(r=>ff.stdin.once('drain',r));
    ff.stdin.end();await done;await br.close();return f}));
  fs.writeFileSync(path.join(B,'segs.txt'),segs.map(s=>`file '${s}'`).join('\n'));
  execFileSync('ffmpeg',['-y','-v','error','-f','concat','-safe','0','-i',path.join(B,'segs.txt'),'-i',path.join(B,'mix.wav'),'-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','44100','-c:a','aac','-b:a','192k','-t',String(N/FPS),'-movflags','+faststart',path.join(ROOT,process.env.VIDEO_OUT||'neujahr-video.mp4')]);
  console.log(N,'frames',(Date.now()-t0)/1000,'s')})();
