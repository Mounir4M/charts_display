import os, sys, json, wave, numpy as np
from PIL import Image
Wk='work/'; face=json.load(open(Wk+'face.json'))['boxes']; N=len(os.listdir(Wk+'frames_in'))
op=np.zeros(N)
for i in range(N):
    x,y,w,h=face[min(i//3,len(face)-1)]
    im=np.asarray(Image.open(Wk+f'frames_in/f{i+1:05d}.jpg').convert('L').crop((int(x+.22*w),int(y+.66*h),int(x+.78*w),int(y+.95*h))).resize((64,32)),np.float32)
    # ouverture : part de pixels nettement plus sombres que la médiane locale (intérieur de la bouche / ombre des lèvres)
    op[i]=(im<np.median(im)*0.55).mean()
with wave.open(Wk+'voice_final.wav') as w: sr=w.getframerate(); v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
hop=sr//30; env=np.array([np.sqrt((v[i*hop:(i+1)*hop]**2).mean()+1e-12) for i in range(N)])
z=lambda a:(a-a.mean())/(a.std()+1e-9)
es=np.convolve(env,np.ones(5)/5,'same'); os_=np.convolve(op,np.ones(5)/5,'same')
def corr(lag,a,b):
    if lag>=0: return np.mean(z(a[lag:])*z(b[:len(b)-lag]))
    return np.mean(z(a[:lag])*z(b[-lag:]))
tot=[(lag,corr(lag,es,os_)) for lag in range(-24,25)]; best=max(tot,key=lambda t:t[1])
print("courbe (images:corr) :"," ".join(f"{l:+d}:{c:.2f}" for l,c in tot[14:36]))
print(f"→ pic à {best[0]*33.3:+.0f} ms (corr {best[1]:.2f}) ; corrélation à 0 ms {dict(tot)[0]:.2f}")
for k in range(4):
    s=k*N//4; e=(k+1)*N//4; r=[(lag,corr(lag,es[s:e],os_[s:e])) for lag in range(-24,25)]; b=max(r,key=lambda t:t[1]); print(f"  quart {k+1}: {b[0]*33.3:+4.0f} ms (corr {b[1]:.2f})")
