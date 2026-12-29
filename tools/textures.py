"""Lager støyteksturene. Kjør: python3 tools/textures.py"""
import numpy as np, os
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
OUT=os.path.join(os.path.dirname(__file__),'..','assets')
rng=np.random.default_rng(7)
def spec(n,b):
    f=np.fft.fftfreq(n)*n; r=np.hypot(*np.meshgrid(f,f)); r[0,0]=1
    s=np.fft.fft2(rng.normal(size=(n,n)))*r**-b; s[0,0]=0
    a=np.real(np.fft.ifft2(s)); return np.argsort(np.argsort(a.ravel())).reshape(n,n)/(n*n-1)
N=512
r=np.clip(0.5+(spec(N,1.7)-0.5)*1.0,0,1)
pts=rng.random((150,2)); y,x=np.mgrid[0:N,0:N]/N
d=np.full((N,N,2),9.)
for px,py in pts:
    dx=np.abs(x-px);dx=np.minimum(dx,1-dx);dy=np.abs(y-py);dy=np.minimum(dy,1-dy);q=np.hypot(dx,dy)
    m=q<d[...,0]; d[...,1]=np.where(m,d[...,0],np.minimum(d[...,1],q)); d[...,0]=np.where(m,q,d[...,0])
edge=1-np.clip((d[...,1]-d[...,0])*28,0,1)
g=np.clip(edge*0.65+spec(N,1.2)*0.45,0,1)
stars=np.zeros((N,N)); 
for _ in range(420): stars[rng.integers(N),rng.integers(N)]=rng.uniform(.5,1)
stars=np.clip(gaussian_filter(stars,0.7,mode='wrap')*3.2,0,1)
os.makedirs(OUT+'/textures',exist_ok=True)
Image.fromarray((np.dstack([r,g,stars])*255).astype('uint8')).save(OUT+'/textures/noise.png')
h=spec(256,1.9); gx=(np.roll(h,-1,1)-np.roll(h,1,1)); gy=(np.roll(h,-1,0)-np.roll(h,1,0)); s=0.5/np.percentile(np.abs(gx),98)*0.9
Image.fromarray((np.clip(np.dstack([gx*s+.5,gy*s+.5,np.ones_like(gx)]),0,1)*255).astype('uint8')).save(OUT+'/textures/ripple.png')
im=Image.new('RGB',(256,256),(10,20,24)); D=ImageDraw.Draw(im)
for i in range(130): D.line([(0,i),(256,i)],fill=(18+i//4,40+i//3,46+i//3))
D.ellipse((86,60,170,144),fill=(214,205,170)); D.ellipse((112,86,144,118),fill=(12,18,22)); D.ellipse((124,92,131,112),fill=(214,120,40))
D.polygon([(50,176),(206,176),(182,206),(76,206)],fill=(36,58,44)); D.line([(128,176),(128,140)],fill=(36,30,24),width=5)
for i in range(206,256): D.line([(0,i),(256,i)],fill=(6,14+(255-i)//4,18+(255-i)//4))
im.save(OUT+'/icon.png')
