import subprocess, sys, json, numpy as np, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter
V=sys.argv[1]; OUT=sys.argv[2]; S=sys.argv[3]; F='/home/user/Videos-TT/fonts/'
W,H,FPS,N=1080,1920,30,1242
def font(n,s): return ImageFont.truetype(F+n,s)
def pill(text,fnt,fg,bg,pad=(34,18)):
    b=fnt.getbbox(text);w,h=b[2]-b[0]+2*pad[0],b[3]-b[1]+2*pad[1]
    im=Image.new('RGBA',(w+20,h+20),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((10,14,10+w,14+h),h//2,fill=(0,0,0,110))
    d.rounded_rectangle((10,10,10+w,10+h),h//2,fill=bg)
    d.text((10+pad[0]-b[0],10+pad[1]-b[1]),text,font=fnt,fill=fg);return im
def outlined(text,fnt,fg,stroke=12,sc=(20,22,40)):
    b=fnt.getbbox(text,stroke_width=stroke);im=Image.new('RGBA',(b[2]-b[0]+20,b[3]-b[1]+30),(0,0,0,0))
    d=ImageDraw.Draw(im);d.text((10-b[0],18-b[1]),text,font=fnt,fill=(0,0,0,120),stroke_width=stroke,stroke_fill=(0,0,0,120))
    d.text((10-b[0],10-b[1]),text,font=fnt,fill=fg,stroke_width=stroke,stroke_fill=sc);return im
def stack(parts,gap=10):
    w=max(p.width for p in parts);h=sum(p.height for p in parts)+gap*(len(parts)-1)
    im=Image.new('RGBA',(w,h),(0,0,0,0));y=0
    for p in parts: im.alpha_composite(p,((w-p.width)//2,y));y+=p.height+gap
    return im
YEL=(255,206,38);WHITE=(255,255,255)
hook=stack([pill('WAHRE GESCHICHTE',font('Unbounded_900Black.ttf',40),WHITE,(226,40,48)),
            outlined('5 cm',font('Unbounded_900Black.ttf',190),YEL,14),
            outlined('bis zur Freiheit',font('Unbounded_900Black.ttf',70),WHITE,10)],gap=6)
ask=stack([outlined('Hättest du dich getraut?',font('Unbounded_900Black.ttf',54),YEL,10),
           pill('Schreib’s in die Kommentare',font('Unbounded_700Bold.ttf',36),(20,22,40),WHITE)],gap=4)
def ease(t): t=min(max(t,0),1); return 1-(1-t)**3
def pop(t):  # overshoot scale
    t=min(max(t,0),1); c=1.9; return 1+ (c+1)*(t-1)**3 + c*(t-1)**2
# overlays: (img, center_y, t_in, t_out)
OV=[(hook,690,0.05,3.75),(ask,500,37.6,99)]
def arm(frame,t):
    if not (11.87<=t<=13.37): return frame
    k=(t-11.87)/1.5; hx=int(533-31*k)+32; hy=int(1500+8*k)
    sx,sy=hx-110,hy-150
    orig=frame.copy(); d=ImageDraw.Draw(frame)
    d.line([(sx,sy),(hx-20,hy)],fill=(20,18,22,255),width=74,joint='curve')
    d.line([(sx,sy),(hx-20,hy)],fill=(181,73,48,255),width=60,joint='curve')
    import numpy as np
    o=np.array(orig);f=np.array(frame)
    coat=(abs(o[...,0].astype(int)-181)<28)&(abs(o[...,1].astype(int)-73)<28)&(abs(o[...,2].astype(int)-48)<28)
    f[coat]=o[coat]                      # sleeve emerges from behind the coat
    y0,y1,x0,x1=hy-55,hy+62,hx-38,hx+75  # hand stays on top
    sub=o[y0:y1,x0:x1].astype(int)
    hand=((abs(sub[...,0]-239)<35)&(abs(sub[...,1]-159)<40))|(sub.sum(-1)<120)
    from scipy.ndimage import binary_dilation
    hand=binary_dilation(hand,iterations=2)
    f[y0:y1,x0:x1][hand]=o[y0:y1,x0:x1][hand]
    return Image.fromarray(f)
def comp(frame,t):
    frame=arm(frame,t)
    for img,cy,ti,to in OV:
        if t<ti or t>to+0.35: continue
        k=(t-ti)/0.32; s=max(pop(k),0.01) if k<1 else 1.0
        a=1.0 if t<=to else 1-(t-to)/0.35
        a*=ease(k*1.6)
        im=img if abs(s-1)<1e-3 else img.resize((max(1,int(img.width*s)),max(1,int(img.height*s))),Image.BICUBIC)
        if a<1: im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
        frame.alpha_composite(im,((W-im.width)//2,cy-im.height//2))
    return frame
# preview mode
if len(sys.argv)>4:
    for t in map(float,sys.argv[4:]):
        raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',V,'-frames:v','1','-f','rawvideo','-pix_fmt','rgba','-'],capture_output=True).stdout
        comp(Image.frombytes('RGBA',(W,H),raw),t).convert('RGB').save(f'{S}/prev_{t}.png')
    sys.exit()
# ---------- SFX ----------
SR=44100
src=subprocess.run(['ffmpeg','-v','error','-i',V,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
A=np.frombuffer(src,np.float32).reshape(-1,2).copy(); L=len(A); fx=np.zeros(L,np.float32)
rng=np.random.default_rng(7)
def add(sig,t,g):
    i=int(t*SR); j=min(L,i+len(sig)); fx[i:j]+=sig[:j-i]*g
def lp(x,a):  # one-pole lowpass, a in (0,1)
    from scipy.signal import lfilter; return lfilter([a],[1,a-1],x).astype(np.float32)
def whoosh(d=0.45):
    n=int(d*SR);x=rng.standard_normal(n).astype(np.float32);tt=np.linspace(0,1,n)
    from scipy.signal import butter,sosfilt
    out=np.zeros(n,np.float32)
    for k in range(0,n,512):  # sweeping bandpass
        f=300+3500*np.sin(np.pi*tt[k])**2; sos=butter(2,[f*0.6,f*1.4],'band',fs=SR,output='sos')
        out[k:k+512]=sosfilt(sos,x[k:k+512])
    return out*np.sin(np.pi*tt)**2
def thump(f0=55,d=0.35):
    n=int(d*SR);tt=np.arange(n)/SR;f=f0*(1+1.5*np.exp(-tt*30))
    return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9)).astype(np.float32)
def tick(f=1800,d=0.12):
    n=int(d*SR);tt=np.arange(n)/SR; return (np.sin(2*np.pi*f*tt)*np.exp(-tt*45)+0.5*np.sin(2*np.pi*f*1.5*tt)*np.exp(-tt*60)).astype(np.float32)
def riser(d):
    n=int(d*SR);tt=np.arange(n)/SR;f=120+900*(tt/d)**2
    from scipy.signal import butter,sosfilt
    noise=sosfilt(butter(2,[800,6000],'band',fs=SR,output='sos'),rng.standard_normal(n)).astype(np.float32)
    return ((0.5*np.sin(2*np.pi*np.cumsum(f)/SR)+0.6*noise)*(tt/d)**2).astype(np.float32)
def impact():
    n=int(1.4*SR);tt=np.arange(n)/SR
    boom=np.sin(2*np.pi*np.cumsum(45*(1+2*np.exp(-tt*20)))/SR)*np.exp(-tt*3.5)
    crack=rng.standard_normal(n)*np.exp(-tt*25)*0.5
    return (boom+crack).astype(np.float32)
cuts=[4.233,6.633,7.733,10.533,13.367,15.033,20.3,25.1,26.467,34.033,36.967]
for c in cuts: add(whoosh(),c-0.25,0.10)
for t in (13.7,19.0): add(tick(),t,0.18)            # 95 cm / 90 cm
for k,t in enumerate(np.arange(26.5,32.0,0.78-0.0)):  # heartbeat speeds up
    pass
t=26.5;gap=0.85
while t<31.9:
    add(thump(55),t,0.28); add(thump(50),t+0.2,0.19); gap=max(0.5,gap*0.93); t+=gap
add(riser(1.8),30.5,0.22)
add(impact(),32.3,0.4)
add(tick(2400),32.35,0.15)
add(whoosh(0.6),37.45,0.10)
mix=A+fx[:,None]
pk=np.abs(mix).max(); 
if pk>0.98: mix*=0.98/pk
wv=wave.open(f'{S}/mix.wav','wb');wv.setnchannels(2);wv.setsampwidth(2);wv.setframerate(SR)
wv.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes());wv.close()
# ---------- video ----------
dec=subprocess.Popen(['ffmpeg','-v','error','-i',V,'-f','rawvideo','-pix_fmt','rgba','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{S}/mix.wav',
  '-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-profile:v','high','-c:a','aac','-b:a','256k',
  '-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-movflags','+faststart','-shortest',OUT],stdin=subprocess.PIPE)
i=0
while True:
    raw=dec.stdout.read(W*H*4)
    if len(raw)<W*H*4: break
    t=i/FPS; fr=Image.frombytes('RGBA',(W,H),raw)
    if 11.8<t<13.4 or any(ti<=t<=to+0.35 for _,_,ti,to in OV): fr=comp(fr,t)
    enc.stdin.write(fr.tobytes()); i+=1
enc.stdin.close(); enc.wait(); print('frames',i)
