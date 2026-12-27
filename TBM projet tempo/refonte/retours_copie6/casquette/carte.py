import re,numpy as np
s=open("maille.py",encoding="utf-8").read(); i=s.index("# ------------------------------------------------------------------ la bosse"); exec(s[:i])
from PIL import Image
o=[]
for c in (1,-1):
    M=mur(c); t=np.linspace(10,50,320); j=np.linspace(14,56,300); P=base(np.repeat(t,len(j)),np.tile(j,len(t))); d,_=dist(P,M,np.c_[np.repeat(t,len(j)),np.tile(j,len(t))]); g=(P[:,1]>16.5)
    x0,a0=20.0,-119.6; im=np.full((600,600,3),40,np.uint8); u=((P[:,0]-x0)*230).astype(int); v=((P[:,2]-a0)*230).astype(int); k=g&(u>=1)&(u<599)&(v>=1)&(v<599); col=np.where(d[:,None]<0,[200,60,60],np.where(d[:,None]<OUV,[60,200,60],np.where(d[:,None]<4.5,[90,90,220],[180,180,180]))).astype(np.uint8)
    for du in (-1,0,1):
        for dv in (-1,0,1): im[599-(v[k]+dv).clip(0,599),(u[k]+du).clip(0,599)]=col[k]
    o.append(im)
Image.fromarray(np.hstack(o)).save("carte.png")
