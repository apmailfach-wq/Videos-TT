// story -> exact timeline (typed text, keys, messages). Same result every time, used by picture and sound.
module.exports=f=>{let s=7;const r=()=>((s=(s*16807)%2147483647)/2147483647),z=x=>[...new Intl.Segmenter('de',{granularity:'grapheme'}).segment(x)].map(g=>g.segment);
let t=0,cur=[],inp=[[0,'']],keys=[],msgs=[],dots=[],sends=[],still=[],glanz=1e9;const set=()=>inp.push([t,cur.join('')]);
for(const[a,x,v]of f.akte){if(a==='p')t+=x;
 else if(a==='t')for(const c of z(x)){t+=(v||.052)*(.6+r()*.8)+(c===' '?.015:0)+(/[.,?!:]/.test(c)?.05:0);cur.push(c);set();keys.push([t,c])}
 else if(a==='d'){const n=cur.length;for(let i=0;i<n;i++){t+=v?v*(.8+r()*.4):i<2?.13:Math.max(.011,1.15/n);cur.pop();set();keys.push([t,'<'])}}
 else if(a==='s'){sends.push(t);msgs.push({t,von:0,text:cur.join(''),uhr:f.uhr});cur=[];set()}
 else if(a==='dots'){dots.push([t,t+x,v]);t+=x}else if(a==='in')msgs.push({t,von:1,wer:v,text:x,uhr:f.uhr});else if(a==='sys')msgs.push({t,von:1,sys:1,text:x,uhr:f.uhr});else if(a==='still'){if(x)still.push([t,1e9]);else still[still.length-1][1]=t}else if(a==='foto')msgs.push({t,von:1,text:'',foto:x,uhr:f.uhr});else if(a==='glanz')glanz=t}
return{inp,keys,msgs,dots,sends,still,glanz,ende:t,D:f.kurz?t:t+3.9,kurz:f.kurz}};
