import os, json, wave, numpy as np
from PIL import Image
Wk='work/'; face=json.load(open(Wk+'face.json'))['boxes']; N=len(os.listdir(Wk+'frames_in')); E=json.load(open(Wk+'edl.json'))['edl']; G=json.load(open(Wk+'groups.json'))
mot=np.zeros(N); prev=None
for i in range(N):
    x,y,w,h=face[min(i//3,len(face)-1)]
    a=np.asarray(Image.open(Wk+f'frames_in/f{i+1:05d}.jpg').convert('L').crop((int(x+.2*w),int(y+.62*h),int(x+.8*w),int(y+.98*h))).resize((48,24)),np.float32)
    if prev is not None: mot[i]=np.abs(a-prev).mean()
    prev=a
ms=np.convolve(mot,np.ones(3)/3,'same')
with wave.open(Wk+'voice_final.wav') as w: sr=w.getframerate(); v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
hop=sr//30; env=np.array([np.sqrt((v[i*hop:(i+1)*hop]**2).mean()+1e-12) for i in range(N)]); es=np.convolve(env,np.ones(3)/3,'same')
z=lambda a:(a-a.mean())/(a.std()+1e-9)
def corr(lag,a,b):
    if lag>=0: return np.mean(z(a[lag:])*z(b[:len(b)-lag]))
    return np.mean(z(a[:lag])*z(b[-lag:]))
tot=[(lag,corr(lag,es,ms)) for lag in range(-24,25)]; best=max(tot,key=lambda t:t[1])
print(f"[corrélation globale] décalage résiduel : {best[0]*33.3:+.0f} ms (corr {best[1]:.2f}) ; corrélation à 0 ms : {dict(tot)[0]:.2f}")
def s2o(s):
    for e in E:
        if e['src_in']-1e-6<=s<=e['src_in']+e['dur']+1e-6: return e['t_out']+(s-e['src_in'])
res=[]
for a,b in G:
    o=s2o(a)
    if o is None or o<1.2: continue
    i0=int(o*30)
    if i0<40 or i0+25>=N: continue
    seg=es[i0-6:i0+12]; ia=i0-6+int(np.argmax(seg>0.25*seg.max()))
    base=ms[i0-30:i0-12]; thm=np.median(base)+3*(np.median(np.abs(base-np.median(base)))+1e-3)+0.4
    im_=None
    for k in range(ia-18,ia+9):
        if ms[k]>thm and ms[k+1]>thm: im_=k; break
    if im_ is not None: res.append((ia-im_)*33.3)
d=np.array(res); print(f"[attaques] {len(d)} amorces ; décalage résiduel voix−lèvres : médiane {np.median(d):+.0f} ms, quartiles {np.percentile(d,25):+.0f} / {np.percentile(d,75):+.0f}")
