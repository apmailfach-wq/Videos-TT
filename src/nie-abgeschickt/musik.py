"""Channel melody of "Nie abgeschickt", played only with recordings of real instruments (klang/, see klang/QUELLEN.md).
Two versions share the same tune. The last note of the phrase (C) is missing every time, two wooden taps
(the cursor) sit in the gap; the note only comes at the very end.
python3 musik.py traurig|lustig out.mp3      full track;  audio.py uses build() for the videos"""
import sys, subprocess, json, re
from functools import lru_cache
from pathlib import Path
import numpy as np
SR=44100; K=Path(__file__).resolve().parent/"klang"; MAN=json.loads((K/"manifest.json").read_text())["instruments"]
NN={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def filt(x,lo,hi):
    f=np.fft.rfftfreq(x.shape[-1],1/SR); g=1/(1+(f/hi)**4)
    if lo: g=g*(1-1/(1+(f/lo)**4))
    return np.fft.irfft(np.fft.rfft(x)*g,x.shape[-1])
@lru_cache(None)
def load(f):
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(K/f),"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).T.astype(float)
    return x
@lru_cache(None)
def onset(f): m=abs(load(f)).max(0); return max(0,int(np.argmax(m>.04*m.max()))-60)
@lru_cache(None)
def index(ins):
    o={}
    for f in sorted((K/ins).iterdir()):
        m=re.match(r"([A-G])(s?)(\d)(-p)?\.",f.name)
        if m and not (ins=="violins" and not m[4]): o[12*(int(m[3])+1)+NN[m[1]]+(m[2]=='s')]=f"{ins}/{f.name}"      # quiet violin takes only
    return o
@lru_cache(None)
def note(ins,m,d,att=0,rel=.25):
    """one played note: nearest recording, slightly retuned, looped inside its steady part when it must be longer"""
    ix=index(ins); b=min(ix,key=lambda k:abs(k-m)); s=load(ix[b]); r=2**((m-b)/12); L=int((d+rel)*SR)
    pos=onset(ix[b])+np.arange(L)*r; e=next((q for q in MAN.get(ins,{}).get("samples",[]) if q["file"]==ix[b]),{})
    if "loopEnd" in e:
        a,z=e["loopStart"]*SR,e["loopEnd"]*SR; pos=np.where(pos>z,a+(pos-a)%(z-a),pos)
    y=np.stack([np.interp(pos,np.arange(s.shape[1]),c,right=0) for c in s])
    # even level for every recording: loudest 250 ms
    n=11025; p=(s**2).mean(0); c=np.concatenate([[0],np.cumsum(p)]); y=y/(np.sqrt((c[n:]-c[:-n]).max()/n)+1e-9)*.1
    t=np.arange(L)/SR
    if att: y=y*np.minimum(1,t/att)**1.3
    return y*np.clip((d+rel-t)/rel,0,1)**1.5
@lru_cache(None)
def soft(m,d):                                                         # piano with the felt pedal down: duller and warmer
    y=note("piano",m,d,0,.7); return np.stack([filt(c,45,1500)+.10*filt(c,1500,6000) for c in y])
@lru_cache(None)
def hit(f): return load(f)[:,onset(f):]/abs(load(f)).max()*.5
TUNE=[[(0,.5,76),(.5,.5,76),(1,1,79),(2,1.5,76),(3.5,.5,74)],[(0,.5,72),(.5,.5,72),(1,1,76),(2,2,72)],[(0,.5,74),(.5,.5,74),(1,1,76),(2,1.5,79),(3.5,.5,76)],[(0,.5,74),(.5,.5,76),(1,1.7,74)]]
SAD=[(45,52,57,60,64),(41,48,57,60,65),(48,55,60,64,67),(43,50,55,59,62)]; HAPPY=[(48,(60,64,67)),(41,(60,65,69)),(45,(60,64,69)),(43,(59,62,67))]
WALK=[(48,52,55,52),(41,45,48,45),(45,48,52,48),(43,47,50,43)]
BPM={"traurig":70,"liebe":76,"lustig":112}
def build(ton,segs,D,ende):
    """segs: [start,stop] stretches with music, each starts with the tune; ende: moment of the missing note"""
    rng=np.random.default_rng(11); dry=np.zeros((2,int((D+7)*SR))); wet=dry.copy(); happy=ton=="lustig"; q=60/BPM[ton]
    def add(x,t,g=1,p=0,w=.5):
        i=int(max(0,t)*SR); x=x[:,:dry.shape[1]-i]; a=(p+1)*np.pi/4
        for c,k in((0,np.cos(a)),(1,np.sin(a))): dry[c,i:i+x.shape[1]]+=x[c]*g*k*1.41; wet[c,i:i+x.shape[1]]+=x[c]*g*w
    vel=lambda s=.10:1+rng.normal()*s
    lauf=0
    for a,b in segs:
        bar=0; n=int(np.ceil((b-.25-a)/(4*q)))
        while a+bar*4*q<b-.25:
            T0=a+bar*4*q; j=bar%4; lv=(lauf+bar)//4; ok=lambda u:u<b-.08; hum=lambda s=.009:rng.normal()*s
            hold=lambda d,u:max(.15,min(d,b-u))
            if not happy:
                ch=SAD[j]
                for k,i in enumerate((0,1,2,3,4,3,2,3)):               # left hand, pedal held through the bar
                    u=T0+k*.5*q+hum(.012)
                    if ok(u): add(soft(ch[i],hold((8-k)*.5*q,u)),u,(.50 if k==0 else .25 if k%4 else .31)*vel(),-.25+i*.08,.35)
                for o,l,m in TUNE[j]:
                    u=T0+o*q+hum(.014)
                    if not ok(u): continue
                    if lv%3!=1 or lv==0: add(soft(m,hold(l*q+.5,u)),u,.86*vel(.07)*(1.08 if o in(1,2) else .95),.15,.45)
                    if lv>=1: add(note("celli",m-12,round(hold(l*q,u),3),.10,.22),u-.05,(.62 if lv%3==1 else .34)*vel(.05),.35,.8)
                if lv>=1 and ok(T0+1):
                    for i,m in enumerate((ch[2],ch[3],ch[4])): add(note("violas",m,round(hold(4*q,T0),3),.7,.6),T0-.1+hum(.02),.15,(-.5,-.2,.1)[i],1)
                if lv>=2 and ok(T0+1):
                    add(note("basses",ch[0]-12 if ch[0]>43 else ch[0],round(hold(4*q,T0),3),.35,.5),T0,.24,.3,.5)
                    add(note("violins",(84,81,79,79)[j],round(hold(4*q,T0),3),.9,.7),T0-.1,.15,-.45,1.1)
            else:
                r,ch=HAPPY[j]; sw=.07*q
                for k in range(8):
                    u=T0+k*.5*q+(sw if k%2 else 0)+hum(.007)
                    if not ok(u): continue
                    if k%2==0: add(note("celliPizz",WALK[j][k//2] if lv%2 else (r if k%4==0 else r+7 if r<44 else r-5),.7),u,(.95 if k%4==0 else .72)*vel(),.3,.4)
                    if k%4==2 or(lv>=1 and k%2): [add(note("violinsPizz" if m>58 else "celliPizz",m,.4,0,.1),u+n*.006,(.36 if k%4==2 else .20)*vel(),-.45+n*.1,.5) for n,m in enumerate(ch)]
                    if lv>=2 and k%4==2: add(hit("triangle/muted1.mp3"),u,.10*vel(),.5,.5)
                if lv>=1 and ok(T0): add(hit("bassdrum/soft1.mp3"),T0,.16,0,.4)
                led="clarinet" if lv%2==0 else "bassoon"
                for o,l,m in TUNE[j]:
                    u=T0+o*q+(sw if o%1 else 0)+hum(.008)
                    if ok(u):
                        add(note(led,m if led=="clarinet" else m-12,round(hold(l*q*(.55 if l<1 else .8),u),3),.012,.07),u,.62*vel(.07),.12,.55)
                        add(note("violinsPizz",m,.5,0,.1),u,.34*vel(),-.3,.5)
                        if lv%2 and l>=1: add(note("glockenspiel",m+12,1.0),u,.10,.45,.8)
            if j==3 and lv<99:
                for o,g in((2.75,.8),(3.5,1)):
                    if ok(T0+o*q): add(hit("woodblock/claves1.mp3"),T0+o*q,(.20 if happy else .07)*g,.25,.9)
            bar+=1
        lauf+=n//4*4
    # the missing note
    if happy:
        for i,(ins,m,g) in enumerate((("celliPizz",48,1),("celliPizz",55,.6),("violinsPizz",60,.6),("violinsPizz",64,.5),("violinsPizz",67,.5),("violinsPizz",72,.7))): add(note(ins,m,1.2),ende+i*.007,g,(i-3)*.15,.6)
        add(note("clarinet",72,.32,.012,.1),ende,.6,.12,.7); add(note("glockenspiel",84,2.2),ende,.18,.4,1); add(hit("bassdrum/soft1.mp3"),ende,.2,0,.5)
    else:
        for i,m in enumerate((41,48,57,64)): add(soft(m,4.2),ende+i*.07,.42,-.2+i*.1,.5)
        for ins,m,g in(("celli",53,.22),("violas",60,.17),("violas",64,.14),("violins",69,.13)): add(note(ins,m,2.6,.6,1.3),ende,g,.1,1)
        add(soft(72,3.6),ende+.75,.95,.15,.7)
    L=int((2.8 if not happy else 1.1)*SR); S=dry.shape[1]+L; e=np.exp(-np.arange(L)/SR*(2.4 if not happy else 6.5))*np.minimum(1,np.arange(L)/(.018*SR)); rev=[]
    for c in(0,1):
        z=np.random.default_rng(20+c).normal(size=L); h=(filt(z,160,1800)*e+filt(z,1800,5000)*e**2*.7); h=h/np.sqrt((h**2).sum())
        rev.append(np.fft.irfft(np.fft.rfft(wet[c],S)*np.fft.rfft(h,S),S)[:dry.shape[1]])
    return dry+np.stack(rev)*(.75 if not happy else .5)
if __name__=="__main__":
    ton,out=sys.argv[1:3]; n=12 if ton!="lustig" else 16; e=n*4*60/BPM[ton]; D=e+(5.2 if ton!="lustig" else 2.6)
    y=build(ton,[(0.05,e)],D,e+.05)[:,:int(D*SR)]; y*=np.clip((D-np.arange(y.shape[1])/SR)/1.2,0,1)
    subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","loudnorm=I=-15:TP=-2:LRA=11","-ar","44100","-b:a","256k",out],input=y.T.astype(np.float32).tobytes(),check=True); print(ton,round(D,1),"s")
