# Iguala color y luminosidad de los renders Berilio Pro y Panoramic al de la Full Panoramic (aplicado una vez en v20; no volver a ejecutar sobre las imágenes ya corregidas)
import numpy as np
from PIL import Image
D='/home/user/gimpadel-estrategia/web/assets/img/'
def srgb2lin(c): c=c/255.0; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def lin2srgb(c): c=np.clip(c,0,1); return np.where(c<=0.0031308,c*12.92,1.055*c**(1/2.4)-0.055)*255
M=np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]]);Mi=np.linalg.inv(M)
W=np.array([0.95047,1.0,1.08883])
def f(t): return np.where(t>0.008856,np.cbrt(t),7.787*t+16/116)
def fi(t): return np.where(t>0.206893,t**3,(t-16/116)/7.787)
def rgb2lab(a):
    x=srgb2lin(a)@M.T/W; fx,fy,fz=f(x[...,0]),f(x[...,1]),f(x[...,2])
    return np.stack([116*fy-16,500*(fx-fy),200*(fy-fz)],-1)
def lab2rgb(l):
    fy=(l[...,0]+16)/116; fx=fy+l[...,1]/500; fz=fy-l[...,2]/200
    x=np.stack([fi(fx),fi(fy),fi(fz)],-1)*W
    return lin2srgb(x@Mi.T)
def wmask(a): return np.clip((238-a.mean(2))/45,0,1)
ref=np.asarray(Image.open(D+'berilio-full-panoramic-1200.webp').convert('RGB')).astype(float)
rl=rgb2lab(ref); rw=wmask(ref)
def chw(l): return np.clip((np.hypot(l[...,1],l[...,2])-14)/12,0,1)  # 1 = pista azul, 0 = estructura gris
rc=chw(rl); R={k:(rl[m].mean(0),rl[m].std(0)) for k,m in (('c',(rw>0.6)&(rc>0.8)),('g',(rw>0.6)&(rc<0.2)))}
for slug in ['berilio-pro','berilio-panoramic']:
    src=Image.open(D+slug+'-1200.webp'); alpha=src.getchannel('A') if src.mode=='RGBA' else None
    a=np.asarray(src.convert('RGB')).astype(float); l=rgb2lab(a); w=wmask(a); m=w>0.6
    c=chw(l); t=np.zeros_like(l)
    for k,mk in (('c',m&(c>0.8)),('g',m&(c<0.2))):
        mu,sd=l[mk].mean(0),l[mk].std(0); rmu,rsd=R[k]
        tk=(l-mu)/sd*rsd+rmu
        wk=c if k=='c' else 1-c
        t+=tk*wk[...,None]
        print(slug,k,mu.round(1),'->',rmu.round(1))
    out=lab2rgb(t)*w[...,None]+a*(1-w[...,None])
    im=Image.fromarray(np.clip(out,0,255).round().astype(np.uint8),'RGB')
    if alpha: im.putalpha(alpha)
    im.save(f'/tmp/claude-0/s/714859776558/scratchpad/colorfix/{slug}.png')
