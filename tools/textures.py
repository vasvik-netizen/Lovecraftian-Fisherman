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
# Skyer: R = store hauger (rang, så terskel = dekning), G = små hauger, B = slør (cirrus). Går rundt i begge retninger.
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
M=1024; cr=np.random.default_rng(21)
def rank(a): return np.argsort(np.argsort(a.ravel(),kind='stable'),kind='stable').reshape(a.shape)/(a.size-1)
def billow(k):
    p=cr.random((k*k,2)); q=np.concatenate([p+[i,j] for i in(-1,0,1) for j in(-1,0,1)])
    d,_=cKDTree(q).query(np.stack(np.mgrid[0:M,0:M],-1).reshape(-1,2)/M,k=1,workers=-1)
    return np.clip(1-(d.reshape(M,M)*k)**2*1.1,0,1)
def spm(b):
    f=np.fft.fftfreq(M)*M; r=np.hypot(*np.meshgrid(f,f)); r[0,0]=1
    s=np.fft.fft2(cr.normal(size=(M,M)))*r**-b; s[0,0]=0; return rank(np.real(np.fft.ifft2(s)))
big=billow(7)*.5+billow(15)*.28+billow(31)*.15+billow(62)*.07
wy,wx=spm(2.2)-.5,spm(2.2)-.5; gy_,gx_=np.mgrid[0:M,0:M]
def warp(a,s): return map_coordinates(a,[gy_+wy*s,gx_+wx*s],order=1,mode='grid-wrap')
R_=rank(gaussian_filter(warp(big,90)*.62+spm(2.6)*.38,1.0,mode='wrap'))
G_=rank(warp(billow(24)*.55+billow(50)*.3+billow(96)*.15,40))
f=np.fft.fftfreq(M)*M; fx,fy=np.meshgrid(f,f); rr=np.hypot(fx*2.2,fy*.42); rr[0,0]=1
B_=rank(warp(np.real(np.fft.ifft2(np.fft.fft2(cr.normal(size=(M,M)))*rr**-1.9)),70))
Image.fromarray((np.dstack([R_,G_,B_])*255).astype('uint8')).save(OUT+'/textures/clouds.png')
