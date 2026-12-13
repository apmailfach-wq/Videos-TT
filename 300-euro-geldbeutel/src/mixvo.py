import wave, numpy as np
SR=44100
def rd(fn):
    w=wave.open(fn); n=w.getnchannels(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return a.reshape(-1,n) if n>1 else a
S={'n':(rd('vf.wav'),1.12,1.0),'d':(rd('dvx.wav'),1.0,1.05),'a':(rd('anx.wav'),1.0,1.1)}
M=rd('../anim5/a5b.wav'); N=len(M)
L=[('n',[(0.11,1.01),(1.63,3.34)],0.05),('d',[(0.15,2.35)],2.75),('n',[(10.28,11.61)],5.0),
('n',[(15.64,16.84)],7.7),('n',[(17.34,18.17)],8.85),('d',[(3.4,6.8)],9.75),('a',[(1.3,5.05)],13.3),('d',[(7.55,9.0)],17.1),
('n',[(25.02,26.23)],18.6),('n',[(27.2,28.21),(28.59,29.75)],20.7),('n',[(30.45,31.67),(32.08,33.22)],23.0),
('n',[(34.09,34.51),(34.88,35.76),(36.25,39.38)],26.2),('n',[(41.73,43.02),(43.38,44.71),(45.07,46.44)],31.0),
('n',[(47.35,48.89),(49.27,50.51)],35.0),('n',[(51.38,51.81),(52.17,54.73)],37.8),('n',[(55.45,55.96),(56.32,57.46)],40.95),
('n',[(58.34,60.64),(61.13,62.87)],44.0),('d',[(9.8,12.3)],47.7),('n',[(66.15,66.62),(67.13,68.28)],50.4)]
vo=np.zeros(N,np.float32); act=np.zeros(N,np.float32); pad=0.05; prev=0
for k,chunks,t0 in L:
    src,K,g=S[k]; pos=max(t0,prev+0.06)
    for a,b in chunks:
        i0=max(0,int((a/K-pad)*SR)); i1=int((b/K+pad)*SR); seg=src[i0:i1].copy()
        f=int(0.01*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
        seg*=g*0.3/np.sqrt((src[src!=0]**2).mean())
        j=int(pos*SR); seg=seg[:max(0,N-j)]; vo[j:j+len(seg)]+=seg; act[j:j+len(seg)]=1
        pos+=len(seg)/SR+0.1
    prev=pos-0.1; print(k,t0,'->',round(prev,2))
w=int(0.15*SR); act=np.convolve(act,np.ones(w)/w,'same'); duck=1-0.55*np.clip(act,0,1)
vo*=0.16/np.sqrt((vo[vo!=0]**2).mean())
mix=M*duck[:,None]*0.8+vo[:,None]
fl=int(0.2*SR); mix[-fl:]*=np.linspace(1,0,fl)[:,None]
mix=np.tanh(mix*1.1)/np.tanh(1.1); mix*=0.9/np.abs(mix).max()
o=wave.open('a5vo2.wav','w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype(np.int16).tobytes()); o.close()
