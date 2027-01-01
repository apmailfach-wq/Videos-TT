"""Sound for film.js: channel melody, key taps, heartbeat before the decision, message sounds. All instruments are recordings."""
import json, subprocess
from pathlib import Path
import numpy as np
from musik import build, note, hit, filt, SR
B=Path(__file__).resolve().parents[2]/"build/na"; E=json.loads((B/"brueder.json").read_text()); D=E["D"]; N=int(D*SR); rng=np.random.default_rng(4)
mus=build("traurig",[(.05,E["still"]),(E["SA"]+.1,E["POSE"]-.1)],D,E["POSE"]+.15)[:,:N]; fx=np.zeros((2,N))
def add(x,t,g):
    i=int(t*SR); x=np.atleast_2d(x); x=x[:,:N-i]; fx[:,i:i+x.shape[1]]+=x*g
base=[filt(rng.normal(size=1500),700,3200)*np.exp(-np.arange(1500)/(70+20*i)) for i in range(5)]
last=-1
for t in E["keys"]:
    if t-last>.03: last=t; add(base[rng.integers(5)]*.22+np.sin(2*np.pi*240*np.arange(1500)/SR)*np.exp(-np.arange(1500)/220)*.14,t,.42+rng.random()*.15)
for t in (6.95,7.55,8.1): add(hit("bassdrum/soft1.mp3"),t,.55); add(hit("bassdrum/soft1.mp3"),t+.2,.34)
w=np.arange(int(.5*SR))/SR; sw=filt(rng.normal(size=len(w)),400,2200)*np.sin(np.pi*w/.5)**2
for t in (E["SEND"],E["SA"]): add(sw,t,.10)
for t,(a,b) in ((E["ARR"],(79,84)),(E["SA"]+.5,(84,88))):
    for i,k in enumerate((a,b)): add(note("glockenspiel",k,1.2),t+i*.1,.30)
for i in range(5): add(hit("bassdrum/soft1.mp3"),E["GO"]+.15+i*.21,.16)          # steps, then a knock at the door
for i in range(3): add(filt(hit("woodblock/hit1.mp3"),80,1400),E["KN"]+i*.15,.45)
def lufs(x):
    r=subprocess.run(["ffmpeg","-nostats","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","ebur128","-f","null","-"],input=x.T.astype(np.float32).tobytes(),capture_output=True).stderr.decode(); return float(r[r.rindex("I:")+2:].split()[0])
out=mus*10**((-20-lufs(mus))/20)+fx; out*=np.minimum(1,(D-np.arange(N)/SR)/.25); print("LUFS",lufs(out),"peak",round(abs(out).max(),2),"level/s",[int(20*np.log10(np.sqrt((out[:,i:i+SR]**2).mean())+1e-6)) for i in range(0,N-SR//3,SR)])
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-",str(B/"brueder.wav")],input=out.T.astype(np.float32).tobytes(),check=True)
