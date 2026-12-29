import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8',cpu_threads=4)
for n in sys.argv[1:]:
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',n+'.mp3','-ac','1','-ar','16000','-f','s16le','-']),np.int16).astype('float32')/32768
    s,_=m.transcribe(a,language='de',word_timestamps=True)
    w=[(x.word.strip(),round(float(x.start),2),round(float(x.end),2)) for g in s for x in g.words]
    json.dump(w,open(n+'.json','w'),ensure_ascii=False)
    print(n,' '.join(f'{x[0]}@{x[1]}' for x in w))
