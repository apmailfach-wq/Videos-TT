"""Turns an episode into a calm one: python3 calm.py <ep>. No flashing lights, shake, confetti or jumping captions."""
import sys,re,json
d=sys.argv[1];p=d+'/scenes.js';s=open(p).read()
def r(a,b,need=True):
    global s
    assert a in s or not need,a[:80]; s=s.replace(a,b)
def wave(m):
    n=float(m[2]); return m[0] if n<2.5 else f"Math.{m[1]}(t*{0 if n>=12 else 1.2}"
s=re.sub(r"Math\.(sin|cos)\(t\*(\d*\.?\d+)",wave,s)
r("Math.floor(t*7)%2","0");r("Math.floor(t*3)","0");r("Math.floor(t*2.5)","0");r("Math.floor(t*1.15)","Math.floor(t*.7)")
r("confetti(","nil(",False);r("burst(","nil(",False);s=s.replace("const S=[[","const nil=()=>{};\nconst S=[[",1)
r("spin:t>w?(t-w)*1.4:0","spin:0")
r("for(let i=0;i<9;i++)if(t>e)","if(0)for(let i=0;i<9;i++)");r("if(t>n)for(let j=0;j<12;j++)","if(0)for(let j=0;j<12;j++)")
r("for(let i=0;i<10;i++){const u=((t-s)","if(0)for(let i=0;i<10;i++){const u=((t-s)",False)
r("snow(t,110)","snow(t*.6,35)");r("(t*80+i*17)%46","(t*22+i*17)%46")
r("/.72,i=Math","/1.95,i=Math");r("(t*3%1<.5?'|':' ')","''");r("NAMES[i].slice(0,Math.ceil(NAMES[i].length*cl(u*2)))","NAMES[i]")
r("if(u>=0&&u<.45)k=","if(0)k=");r("c.globalAlpha=.34+k*.25","c.globalAlpha=.16")
i=s.index("for(let g=0;g<4;g++)");j=s.index("}else{c.fillStyle='#000'",i)
s=s[:i]+"c.drawImage(lay[1],0,0);c.globalAlpha=e;c.drawImage(lay[0],0,0);c.globalAlpha=1"+s[j:];r("const D=.26","const D=.32")
s=re.sub(r"\[DATA\.dur-\.22,t=>(\w+)\(t-DATA\.dur\+\.22\)\]",r"[DATA.dur-.34,()=>\1(0)]",s)
r("s*(w==='rafael'?.24:.13)","s*.05")
r("arm:undefined","arm:s*.55");s=re.sub(r"const em=REACT\.find.*?;if\(em\)","const em=null;if(em)",s)
r("*lerp(.88,1,out((t-ws[0][1])*9))","");r("if(on)R(x-12,-46,m+24,92,20,col);T(w[0],x+m/2,3,58,'#fff',{st:on?null:C.ink,lw:16,sh:on?4:10})","T(w[0],x+m/2,3,58,'#fff',{st:C.ink,lw:16,sh:8})")
open(p,'w').write(s)
e=json.load(open(d+'/episode.json'));e['calm']=True
keep={('H1','^','boom'),('H1','Polizei','siren'),('K9','^','whoosh'),('K9','einen','vac'),('K10','weitergesaugt','ding'),('E3','Name','pop'),('K3','^','whoosh'),('K3','17','ding'),('K3','6.','boom'),('K4','^','boom'),('K4b','8,50','cash'),('K4b','Heißt','ding'),('K11','^','whoosh'),('K11','Abzocke','pop')}
e['sfx']=[x for x in e['sfx'] if (x[1],x[2],x[0]) in keep and not(len(x)>3 and x[0]=='boom')]
json.dump(e,open(d+'/episode.json','w'),ensure_ascii=False,indent=1)
