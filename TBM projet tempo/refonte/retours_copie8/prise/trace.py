# trace.py : recale le trace de l'utilisateur (28/12, 15 h 38) sur la photo F-HAHF, separe rouge et vert
import numpy as np; from PIL import Image; from scipy.signal import fftconvolve
a=Image.open("refonte/retours_copie8/photos/c9_p6_trace_prise.jpg").convert("RGB"); print(a.size); A=np.asarray(a).astype(float); hy=1520; A=A[:hy]
R,G,B=A[...,0],A[...,1],A[...,2]; rouge=(R>170)&(G<120)&(B<125)&(R-G>70); vert=(G>150)&(G-B>50)&(G-R>15); print("rouge",rouge.sum(),"vert",vert.sum())
F=Image.open("refonte/porte6/refs/01_fhahf_porte_ouverte_tranche_cadre.jpg").convert("L"); s0=1449/3374; f=F.resize((1449,int(F.height*s0)),Image.LANCZOS); X0,Y0=330,520; f=np.asarray(f).astype(float)[Y0:900,X0:640]
from scipy.ndimage import binary_dilation, gaussian_filter
m0=~binary_dilation(rouge|vert,iterations=6); g0=A.mean(2)
best=(-9,)
for ech in np.arange(.10,.22,.0025):
    w,h=int(1171*ech),int(hy*ech)
    if h>f.shape[0] or w>f.shape[1]: continue
    t=np.asarray(Image.fromarray(g0.astype(np.uint8)).resize((w,h),Image.BOX)).astype(float); m=np.asarray(Image.fromarray((m0*255).astype(np.uint8)).resize((w,h),Image.BOX))>250; t=t*m; n=m.sum(); mt=t.sum()/n; t0=(t-mt)*m
    c=lambda x,k: fftconvolve(x,k[::-1,::-1],mode="valid"); num=c(f,t0); s1=c(f,m*1.); s2=c(f*f,m*1.); var=np.maximum(s2-s1*s1/n,1); r=num/np.sqrt(var*(t0**2).sum()); i=np.unravel_index(r.argmax(),r.shape)
    if r[i]>best[0]: best=(r[i],ech,i[1]+X0,i[0]+Y0)
print("correlation %.4f echelle %.4f decalage %d %d"%best); np.savez("refonte/retours_copie8/prise/trace.npz",rouge=np.argwhere(rouge)[:,::-1],vert=np.argwhere(vert)[:,::-1],T=np.array(best[1:]))
