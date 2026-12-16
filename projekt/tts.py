import numpy as np,pickle
from piper import PiperVoice,SynthesisConfig
V=PiperVoice.load('voice/vits-piper-de_DE-thorsten-high/de_DE-thorsten-high.onnx')
cfg=SynthesisConfig(length_scale=.97,noise_scale=.6,noise_w_scale=.7)
# shot key, spoken, caption groups, pause after
L=[('hook','Wenn sie jetzt niest, fliegt alles auf.','Wenn sie|jetzt niest,|fliegt alles auf.',.08),
('lampe','Sie liegt im Kofferraum. An der DDR-Grenze.','Sie liegt|im Kofferraum.|An der|DDR-Grenze.',.1),
('plan','Ihr Schwiegersohn hat einen irren Plan.','Ihr Schwiegersohn|hat einen|irren Plan.',.12),
('roller','Er misst den Schlagbaum.','Er misst|den Schlagbaum.',.1),
('m95','Fünfundneunzig Zentimeter.','95 Zentimeter.',.3),
('auto','Dann mietet er einen winzigen Sportwagen.','Dann mietet er|einen winzigen|Sportwagen.',.15),
('ab','Scheibe ab. Luft raus.','Scheibe ab.|Luft raus.',.12),
('m90','Neunzig Zentimeter.','90 Zentimeter.',.35),
('versteck','Seine Verlobte Margarete liegt hinter den Sitzen. Ihre Mutter im Kofferraum, zwischen dreißig Ziegelsteinen.','Seine Verlobte|Margarete liegt|hinter den Sitzen.|Ihre Mutter|im Kofferraum,|zwischen 30|Ziegelsteinen.',.12),
('kugeln','Falls geschossen wird.','Falls geschossen|wird.',.4),
('nacht','Kurz nach Mitternacht. Der Grenzer winkt ihn zur Kontrolle.','Kurz nach|Mitternacht.|Der Grenzer|winkt ihn|zur Kontrolle.',.55),
('gas','Heinz gibt Gas.','Heinz|gibt Gas.',.35),
('kopf','Kopf runter!','Kopf runter!',.75),
('luft','Fünf Zentimeter Luft.','5 Zentimeter|Luft.',.45),
('west','Im Westen sagt er nur: Jetzt können wir heiraten.','Im Westen|sagt er nur:|„Jetzt können wir|heiraten.“',.45),
('gitter','Einen Tag später bekommen alle Schlagbäume der DDR: Gitterstäbe.','Einen Tag später|bekommen alle|Schlagbäume der DDR:|Gitterstäbe.',.9)]
import sherpa_onnx as so,difflib,re
from scipy.signal import resample_poly
dd='voice/sherpa-onnx-whisper-base/base-'
REC=so.OfflineRecognizer.from_whisper(encoder=dd+'encoder.int8.onnx',decoder=dd+'decoder.int8.onnx',tokens=dd+'tokens.txt',language='de',num_threads=2)
nm=lambda z:re.sub('[^a-zäöüß0-9]','',z.lower().replace('30','dreißig').replace('95','fünfundneunzig').replace('90','neunzig').replace('1963','neunzehnhundertdreiundsechzig').replace('cm','zentimeter').replace('ddr','deedeeer'))
FAST=SynthesisConfig(length_scale=.87,noise_scale=.6,noise_w_scale=.7)
def take(s,cf=None):
    cf=cf or cfg
    best=(-1,None,'')
    for k in range(7):
        x=np.concatenate([c.audio_float_array for c in V.synthesize(s,cf)]);st=REC.create_stream();st.accept_waveform(16000,np.r_[np.zeros(4000),resample_poly(x,320,441),np.zeros(6000)].astype('float32'));REC.decode_stream(st)
        q=difflib.SequenceMatcher(None,nm(s),nm(st.result.text)).ratio()
        if q>best[0]: best=(q,x,st.result.text)
        if q>.995: break
    print(round(best[0],2),best[2]);return best[1]
sr=22050;t=.12;out=[np.zeros(int(.12*sr))];S=[];caps=[]
for k,s,cp,p in L:
    x=take(s,FAST if k in('hook','lampe','plan','roller') else None)
    e=np.convolve(np.abs(x),np.ones(400)/400,'same');w=np.where(e>.012)[0];x=x[max(w[0]-300,0):w[-1]+900]
    d=len(x)/sr;g=cp.split('|')
    sp=[q.replace('1963','neunzehnhundertdreiundsechzig').replace('95','fünfundneunzig').replace('90','neunzig').replace('30','dreißig').replace('„','').replace('“','') for q in g]
    wt=np.array([len(q)+1+(5 if q[-1] in '.:,!' and i<len(g)-1 else 0) for i,q in enumerate(sp)],float);b=np.r_[0,np.cumsum(wt)/wt.sum()]*d
    # snap boundaries to real pauses
    for i in range(1,len(g)):
        if sp[i-1][-1] in '.:,!':
            a0,a1=[int((b[i]+o)*sr) for o in(-.35,.35)];ee=np.convolve(np.abs(x),np.ones(1500)/1500,'same')[max(a0,0):a1];b[i]=(max(a0,0)+ee.argmin())/sr
    for i,q in enumerate(g): caps.append((t+b[i],t+b[i+1]+(.12 if i==len(g)-1 else 0),q))
    S.append((k,t,t+d+p,t+d));out+=[x,np.zeros(int(p*sr))];t+=d+p
v=np.concatenate(out);pickle.dump((S,caps,len(v)/sr),open('t.pkl','wb'));np.save('v.npy',v/abs(v).max())
for s in S: print(s[0],round(s[1],2),round(s[2],2))
