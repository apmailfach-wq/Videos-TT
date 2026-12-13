import wave, numpy as np, sys
SR=44100
def rd(fn):
    w=wave.open(fn); n=w.getnchannels(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return a.reshape(-1,n) if n>1 else a
K=1.12
VF=rd('vf.wav'); VD=rd('vd.wav'); M=rd('../anim5/a5.wav'); N=len(M)
L=[([(0.11,1.01),(1.63,3.34)],0.05,0),([(3.94,4.36),(4.81,6.14)],2.65,1),([(10.28,11.61)],4.5,0),
([(15.64,16.84)],7.7,0),([(17.34,18.17)],8.85,0),([(18.54,19.02),(19.44,20.54)],9.65,0),([(21.37,24.21)],11.4,0),
([(25.02,26.23)],15.0,0),([(27.2,28.21),(28.59,29.75)],16.7,0),([(30.45,31.67),(32.08,33.22)],19.0,0),
([(34.09,34.51),(34.88,35.76),(36.25,39.38)],22.2,0),([(41.73,43.02),(43.38,44.71),(45.07,46.44)],27.0,0),
([(47.35,48.89),(49.27,50.51)],31.0,0),([(51.38,51.81),(52.17,54.73)],33.8,0),([(55.45,55.96),(56.32,57.46)],36.95,0),
([(58.34,60.64),(61.13,62.87)],40.0,0),([(63.5,65.32)],43.75,1),([(66.15,66.62),(67.13,68.28)],46.1,0)]
vo=np.zeros(N,np.float32); act=np.zeros(N,np.float32); pad=0.05; prev=0
for chunks,t0,dev in L:
    src=VD if dev else VF; pos=max(t0,prev+0.06)
    for a,b in chunks:
        i0=int((a/K-pad)*SR); i1=int((b/K+pad)*SR); seg=src[i0:i1].copy()
        f=int(0.01*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
        j=int(pos*SR); seg=seg[:max(0,N-j)]; vo[j:j+len(seg)]+=seg*(1.3 if dev else 1.0); act[j:j+len(seg)]=1
        pos+=len(seg)/SR+0.1
    prev=pos-0.1; print(round(t0,2),'->',round(prev,2))
# smooth ducking
w=int(0.15*SR); k=np.ones(w)/w; act=np.convolve(act,k,'same')
duck=1-0.55*np.clip(act,0,1)
vo*=0.32/np.sqrt((vo[vo!=0]**2).mean())*0.5
mix=M*duck[:,None]*0.8+vo[:,None]
fl=int(0.15*SR); mix[-fl:]*=np.linspace(1,0,fl)[:,None]
mix=np.tanh(mix*1.1)/np.tanh(1.1); mix*=0.9/np.abs(mix).max()
o=wave.open('a5vo.wav','w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype(np.int16).tobytes()); o.close()
