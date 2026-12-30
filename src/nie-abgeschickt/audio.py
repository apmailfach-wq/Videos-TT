"""Sound for one story, all synthesised: room, soft piano or pizzicato, key clicks, message sounds. python3 audio.py <folge>"""
import json, sys, subprocess
from pathlib import Path
import numpy as np
SR=44100; n=sys.argv[1]; B=Path(__file__).resolve().parents[2]/"build/na"; P=json.loads((B/f"{n}.json").read_text()); D=P["D"]; N=int(D*SR); rng=np.random.default_rng(5)
hz=lambda m:440*2**((m-69)/12)
def filt(x,lo,hi):
    f=np.fft.rfftfreq(len(x),1/SR); g=1/(1+(f/hi)**4)
    if lo: g=g*(1-1/(1+(f/lo)**4))
    return np.fft.irfft(np.fft.rfft(x)*g,len(x))
mus=np.zeros((2,N+SR*6)); fx=np.zeros((2,N+SR*6))
def add(b,x,t,g=1,p=0):
    i=int(t*SR)
    if 0<=i<b.shape[1]:
        x=x[:b.shape[1]-i]; b[0,i:i+len(x)]+=x*g*np.cos((p+1)*np.pi/4)*1.2; b[1,i:i+len(x)]+=x*g*np.sin((p+1)*np.pi/4)*1.2
from musik import build, note
ton=P["ton"]; segs=[]; a=.1
for x,y in P["still"]: segs.append((a,x)); a=y
ENDE=P["msgs"][-1]["t"]+.35 if P.get("kurz") else P["ende"]+.5
if not P.get("kurz"): segs.append((a,P["ende"]))
mus=build(ton,segs,D,ENDE); mus=np.pad(mus,((0,0),(0,max(0,N+SR*6-mus.shape[1]))))[:,:N+SR*6]
# keys
base=[filt(rng.normal(size=1500),700,3200)*np.exp(-np.arange(1500)/(70+20*i)) for i in range(5)]
body=lambda f:np.sin(2*np.pi*f*np.arange(1500)/SR)*np.exp(-np.arange(1500)/220)
lt=-1
for t,ch in P["keys"]:
    if t-lt<.028: continue
    lt=t; g=1.25+rng.random()*.5; add(fx,base[rng.integers(5)]*.22+body(170 if ch==' ' else 260 if ch!='<' else 215)*.16,t,g*(1 if ch!='<' else .8),rng.random()*.3-.15)
x=np.arange(int(.32*SR))/SR
for t in P["sends"]: add(fx,filt(rng.normal(size=len(x)),500,2600)*np.sin(np.pi*x/.32)**2*.16,t,1)
for m in P["msgs"]:                                          # incoming message: two real glockenspiel notes
    if m["von"]:
        for i,k in enumerate((79,84)): add(fx,note("glockenspiel",k,.9).mean(0),m["t"]+i*.1,.85)
# no rain or room noise at all: it hissed on phone speakers
def lufs(x):
    r=subprocess.run(["ffmpeg","-nostats","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","ebur128","-f","null","-"],input=x.T.astype(np.float32).tobytes(),capture_output=True).stderr.decode()
    return float(r[r.rindex("I:")+2:].split()[0])
# fixed levels, no automatic loudness control: pauses stay quiet
m=mus[:,:N]; m=m*10**(((-19 if P.get('kurz') else -23)-lufs(m))/20); k=fx[:,:N]*(.34 if P.get('kurz') else .20)
out=(m+k)*np.minimum(1,(D-np.arange(N)/SR)/(.15 if P.get('kurz') else .8))
rms=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1); print(n,"music",rms(m),"keys/messages",rms(k),"peak",rms(np.array([abs(k).max()])),"total LUFS",lufs(out),"peak",round(abs(out).max(),2))
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-ar","44100",str(B/f"{n}.wav")],input=out.T.astype(np.float32).tobytes(),check=True)
