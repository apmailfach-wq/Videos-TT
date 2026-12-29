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
def piano(m,d=4.5):
    x=np.arange(int(d*SR))/SR; f=hz(m); y=0
    for k in range(1,9):
        fk=f*k*np.sqrt(1+.0004*k*k); y=y+np.exp(-.55*(k-1))*np.sin(2*np.pi*fk*x+k)*(.7*np.exp(-x*(1.1+.45*k))+.3*np.exp(-x*(.45+.2*k)))
    y=y*np.minimum(1,x/.006)*np.minimum(1,(d-x)/.4); h=filt(rng.normal(size=2600),150,900)*np.exp(-np.arange(2600)/500); y[:2600]+=h*.12; return y*.3
def pizz(m,d=.7):
    x=np.arange(int(d*SR))/SR; f=hz(m); return .4*sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*(7+5*k))/k**1.2 for k in range(1,7))*np.minimum(1,x/.002)
still=lambda t:any(a-.15<=t<b-.05 for a,b in P["still"]); ton=P["ton"]; E=P["ende"]
def end(ch):
    for i,m in enumerate(ch): add(mus,piano(m,6),E+.35+i*.16,.6,(i-2)*.2)
if ton in("traurig","liebe"):
    if ton=="traurig": bar=3.6; CH=[(45,57,60,64,71),(41,53,57,60,67),(48,55,60,64,71),(43,55,59,62,69)]; MEL=[76,72,71,74]; last=(41,53,60,64,69)
    else: bar=3.0; CH=[(50,57,62,66,69),(49,57,61,64,69),(47,54,59,62,69),(43,55,59,62,66)]; MEL=[78,76,74,71]; last=(43,55,62,66,69)
    t=.1;i=0
    while t<E-.6:
        c=CH[i%4]; pat=[0,1,2,3,4,3] if ton=="traurig" else [0,1,2,3,4,3,2,3]
        for k,j in enumerate(pat):
            u=t+k*bar/len(pat)+rng.normal()*.012
            if not still(u) and u<E-.3: add(mus,piano(c[j]),u,(.62 if k==0 else .34)+rng.random()*.08,(j-2)*.22)
        u=t+bar*.5
        if i%2 and not still(u) and u<E-.5: add(mus,piano(MEL[i//2%4]),u,.36,.25)
        t+=bar;i+=1
    for a,b in P["still"]:
        if b<1e8: add(mus,piano(CH[1][0]),b,.6); add(mus,piano(CH[1][2]+12),b+.06,.45,.3); add(mus,piano(CH[1][4]+12),b+.5,.4,-.3)
    end(last)
else:
    st=60/106/2; R=[48,43,45,41]; C=[(60,64,67),(59,62,67),(60,64,69),(57,60,65)]; k=0;t=.1
    M=[None,72,None,76,74,None,72,None, None,71,None,74,79,None,None,74, None,72,76,None,81,None,79,76, 77,None,76,None,74,72,None,None]
    while t<E-.2:
        b=k//8%4
        if not still(t):
            if k%4==0: add(mus,pizz(R[b]-(5 if k%8==4 else 0),1),t,1.1)
            if k%4==2: [add(mus,pizz(m),t,.33,(j-1)*.3) for j,m in enumerate(C[b])]
            m=M[k%32]
            if m: add(mus,pizz(m,.9),t,.5,.15)
        k+=1;t=.1+k*st+(st*.12 if k%2 else 0)
    for i,m in enumerate((48,60,64,67,72)): add(mus,pizz(m,1.2),E+.35+i*.07,.8,(i-2)*.2)
# small room reverb
L=int(2.6*SR); ir=rng.normal(size=(2,L))*np.exp(-np.arange(L)/SR*(2.6 if ton!="lustig" else 6)); S=mus.shape[1]+L
wet=np.stack([np.fft.irfft(np.fft.rfft(mus[c],S)*np.fft.rfft(filt(ir[c],200,4500),S),S)[:mus.shape[1]] for c in(0,1)]); mus=mus+wet*(.028 if ton!="lustig" else .012)
# keys
base=[filt(rng.normal(size=1500),1200,6500)*np.exp(-np.arange(1500)/(70+20*i)) for i in range(5)]
body=lambda f:np.sin(2*np.pi*f*np.arange(1500)/SR)*np.exp(-np.arange(1500)/220)
lt=-1
for t,ch in P["keys"]:
    if t-lt<.028: continue
    lt=t; g=.5+rng.random()*.25; add(fx,base[rng.integers(5)]*.22+body(170 if ch==' ' else 260 if ch!='<' else 215)*.16,t,g*(1 if ch!='<' else .8),rng.random()*.3-.15)
x=np.arange(int(.32*SR))/SR
for t in P["sends"]: add(fx,filt(rng.normal(size=len(x)),700,3500)*np.sin(np.pi*x/.32)**2*.12+np.sin(2*np.pi*(420*x+900*x*x))*np.exp(-x*12)*.22,t,1)
y=np.arange(int(.6*SR))/SR
for m in P["msgs"]:
    if m["von"]: add(fx,(np.sin(2*np.pi*784*y)*np.exp(-y*14)+np.sin(2*np.pi*1175*np.maximum(0,y-.09))*np.exp(-np.maximum(0,y-.09)*11)*(y>.09))*.2,m["t"],1)
# room tone
T=mus.shape[1]; amb=np.stack([filt(rng.normal(size=T),300,5200) for _ in(0,1)])*(.020 if ton=="traurig" else .0035)
if ton=="traurig":
    for t in np.sort(rng.random(int(D*26))*D): d=filt(rng.normal(size=700),900+rng.random()*1500,5000)*np.exp(-np.arange(700)/60); add(fx,d,t,.05+rng.random()*.10,rng.random()*1.6-.8)
out=(mus*.42+fx*.75+amb)[:,:N]; f=np.minimum(1,(D-np.arange(N)/SR)/.8); out*=f
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","loudnorm=I=-16:TP=-1.5:LRA=11","-ar","44100",str(B/f"{n}.wav")],input=out.T.astype(np.float32).tobytes(),check=True)
