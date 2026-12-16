import numpy as np,pickle,wave
from scipy.signal import butter,sosfilt,resample_poly
S,CAPS,D=pickle.load(open('t.pkl','rb'));T0={k:a for k,a,_,_ in S};sr=44100;N=int(D*sr);rg=np.random.default_rng(2)
cp=lambda s:next(a for a,_,q in CAPS if q.startswith(s))
v=resample_poly(np.load('v.npy'),2,1)[:N];v=np.pad(v,(0,N-len(v)));v=sosfilt(butter(2,75,'high',fs=sr,output='sos'),v)
F=np.zeros((N,2));Mu=np.zeros((N,2))
T=lambda d:np.arange(int(d*sr))/sr
def add(B,t,x,g=1,pan=0):
    a=int(t*sr)
    if a>=N:return
    x=x[:N-a];B[a:a+len(x),0]+=x*g*(1-max(pan,0));B[a:a+len(x),1]+=x*g*(1+min(pan,0))
def flt(x,f,k='low'): return sosfilt(butter(2,f,k,fs=sr,output='sos'),x)
def env(x,a,b): n=len(x);return x*np.minimum(1,np.arange(n)/(a*sr))*np.minimum(1,(n-np.arange(n))/(b*sr))
osc=lambda f:np.sin(2*np.pi*np.cumsum(f)/sr)
def eng(d,f0,f1):
    t=T(d);f=f0+(f1-f0)*(t/d)**.6;p=2*np.pi*np.cumsum(f)/sr;x=sum(np.sin(k*p+k)/k for k in range(1,12))*(1+.5*np.sin(p/2));return flt(np.tanh(x*1.3)+.25*rg.normal(size=len(t)),1500)
def noise(d,lo,hi): return flt(rg.normal(size=int(d*sr)),[lo,hi],'band')
def whoosh(d): x=noise(d,300,3500);t=T(d);return x*np.exp(-((t-d*.5)/(d*.2))**2)
def hit(f=70): t=T(.5);return osc(f+90*np.exp(-t*30))*np.exp(-t*9)+noise(.5,200,1800)*np.exp(-t*40)*.8
def clang(f): t=T(.7);return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*q)*w for r,q,w in((1,7,.6),(2.76,9,.5),(5.4,14,.35),(8.9,22,.2)))+noise(.7,1500,7000)*np.exp(-t*70)*.8
def stamp(): t=T(.9);return hit(60)*1+0 if 0 else np.r_[hit(62),np.zeros(len(t)-int(.5*sr))]+sum(np.sin(2*np.pi*f*t) for f in(880,1318.5))*np.exp(-t*6)*.18
def squeal(d): t=T(d);f=1150+120*np.sin(t*31)-250*t/d;return env((osc(f)+.6*osc(f*1.51))*.5+noise(d,900,3200)*.5,.02,.15)
# music: low strings, pulse, plucks
def pad(t0,d,notes,g,lp=700):
    t=T(d+.8);x=sum(sum(np.sin(2*np.pi*f*h*(1+dt)*t+h)/h for h in range(1,7))*.5 for f in notes for dt in(-.002,.0025));add(Mu,t0,env(flt(x,lp),.35,.8),g/len(notes))
Am=(110,130.8,164.8);F_=(87.3,130.8,174.6);Dm=(73.4,146.8,174.6);E=(82.4,123.5,164.8);C_=(130.8,196,261.6,329.6);G=(98,196,246.9,293.7)
kt=T0['kopf'];tg=T0['gas'];tw=T0['west'];tl=T0['lampe'];tp=T0['plan']
t=0;ch=[Am,F_,Dm,E];i=0
while t<tg-.05:
    d=min(2.4,tg-t);pad(t,d,ch[i%4],.17);i+=1;t+=2.4
pad(tg,kt-tg+.2,(82.4,87.3,123.5),.28,1500);pad(kt,tw-kt,(55,82.4),.16,400)
pad(tw,1.5,C_,.2,1400);pad(tw+1.5,T0['gitter']-tw-1.5,G,.2,1400);pad(T0['gitter'],D-T0['gitter']-.8,Am,.18)
b=60/100/2;k=0;t=0
pl=[220,261.6,329.6,261.6,440,329.6,261.6,329.6]
while t<T0['gitter']+3:
    quiet=kt<=t<tw
    x=T(.3)
    if not quiet:
        if k%2==0: add(Mu,t,osc(52+40*np.exp(-x*40))*np.exp(-x*14),.30 if k%4==0 else .18)
        f=pl[k%8]*(1 if t<tw or t>T0['gitter'] else 1.1892);add(Mu,t,flt((np.sign(np.sin(2*np.pi*f*x))*.3+np.sin(2*np.pi*f*x))*np.exp(-x*15),1800),.085,(-.3 if k%2 else .3))
        if T0['nacht']<t<kt: add(Mu,t,noise(.05,5000,12000)*np.exp(-T(.05)*80),.16);add(Mu,t+b/2,noise(.05,5000,12000)*np.exp(-T(.05)*80),.08)
    t+=b;k+=1
x=T(1.3);
for q in(0,.62): pass
for q in np.arange(kt+.35,tw-.2,.62): y=T(.4);add(Mu,q,osc(48+30*np.exp(-y*35))*np.exp(-y*11),.6);add(Mu,q+.17,osc(44+26*np.exp(-y*35))*np.exp(-y*13),.4)
# effects
add(F,0,hit(55),.75);add(F,0,env(eng(2.2,48,50),.05,.3),.07)
for q in np.arange(.05,tl,.55): y=T(.3);add(F,q,osc(50+20*np.exp(-y*30))*np.exp(-y*16),.5);add(F,q+.16,osc(46+18*np.exp(-y*30))*np.exp(-y*18),.32)
add(F,cp('fliegt'),whoosh(.4),.35)
yy=T(.12);add(F,tl+.05,noise(.12,1500,6000)*np.exp(-yy*60),.5,.4)
for z in range(5): add(F,tl+.25+z*.45,noise(.18,250,2500)*np.exp(-T(.18)*22),.35,.5-z*.08)
add(F,cp('DDR-Grenze'),hit(48),.55)
add(F,tp,env(eng(.9,80,52),.03,.3),.13);add(F,tp+.6,whoosh(.35),.4);add(F,tp+.75,stamp(),.55)

for z in range(7): add(F,T0['roller']+.2+z*.045,noise(.02,2000,6000)*np.exp(-T(.02)*200),.4)
add(F,T0['m95']+.05,stamp(),.75);add(F,T0['auto'],env(eng(.8,120,55),.02,.3),.15);add(F,T0['auto']+.5,squeal(.2),.10)
add(F,T0['ab']+.1,clang(620),.16);add(F,T0['ab']+.15,whoosh(.6),.55);x=noise(.8,2500,9000);add(F,T0['ab']+.88,env(x*np.exp(-T(.8)*2),.02,.2),.22)
add(F,T0['m90']+.05,stamp(),.75);bm=cp('Ihre Mutter');add(F,bm-.1,whoosh(.4),.5)
for z in range(13): add(F,bm+1.2+z*.125,noise(.07,300,1600)*np.exp(-T(.07)*60)+osc(np.full(int(.07*sr),190+rg.uniform(-30,30)))*np.exp(-T(.07)*55)*.6,.28,rg.uniform(-.4,.4))
add(F,T0['kugeln']+.05,hit(45),.6);add(F,T0['kugeln']+.75,clang(1400),.10);add(F,T0['kugeln']+.86,clang(1100),.12)
add(F,T0['nacht'],env(eng(1.4,50,46),.15,.3),.10);add(F,cp('Der Grenzer'),hit(50),.5)
add(F,tg+.25,env(eng(1.1,60,235),.03,.12),.17);add(F,tg+.3,squeal(.6),.07)
yy=T(.45);add(F,kt-.05,osc(2300+90*np.sin(2*np.pi*28*yy))*np.minimum(1,yy*60)*np.exp(-yy*3),.10,.4)
add(F,kt,env(eng(1.4,235,150),.02,.5),.14);add(F,T0['luft']-.28,whoosh(.5),.7);add(F,T0['luft']-.06,stamp(),.3)
add(F,tw,squeal(.4),.13);add(F,tw+.4,hit(80),.4);add(F,cp('heiraten.'),sum(np.sin(2*np.pi*f*y) for f in(1046.5,1318.5,1568))*np.exp(-y*4),.07)
g0=cp('Gitterst')-.95
for k in range(11): add(F,g0+1.5*(k/11*.8+.13),clang(430+35*(k%4)),.03+.002*k,(k-5)/9)
add(F,g0+1.5,hit(42),1.0);add(F,g0+1.5,clang(300),.2)
e=np.convolve(np.abs(v),np.ones(4410)/4410,'same');du=1-.45*np.clip(e/.08,0,1)
Z=v[:,None]*.95+Mu*du[:,None]*.75+F*(1-.3*np.clip(e/.08,0,1))[:,None]*.8
n=int(.25*sr);Z[-n:]*=np.linspace(1,0,n)[:,None]
Z=np.tanh(Z);Z*=.92/abs(Z).max();w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((Z*32767).astype('<i2').tobytes())
rms=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9);print('voice',rms(v*.95),'music',rms(Mu*du[:,None]*.75),'fx',rms(F*.8))
