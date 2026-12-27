# -*- coding: utf-8 -*-
"""Recale les agrandissements 09_70ynwe et 10_abylut sur 3l95vt (echelle et decalage) par correlation."""
from PIL import Image
import numpy as np, json
B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; T=B+"travail/trappes/"
g=np.array(Image.open(B+"vues/3l95vt.jpg").convert("L"),float)
def ncc(big,t):
    # correlation normalisee par FFT
    H,W=big.shape; h,w=t.shape; tz=t-t.mean(); n=h*w
    F=np.fft.rfft2; S=(H,W); num=np.fft.irfft2(F(big)*np.conj(F(tz,S)),S)
    one=np.conj(F(np.ones((h,w)),S)); m=np.fft.irfft2(F(big)*one,S)/n; v=np.fft.irfft2(F(big**2)*one,S)/n-m**2
    r=num/np.sqrt(np.maximum(v,1e-3)*n*(tz**2).sum()); r=r[:H-h+1,:W-w+1]; k=np.unravel_index(np.argmax(r),r.shape); return r[k],k
R={}
for nom,box in (("09_70ynwe",(0,0,560,930)),("10_abylut",(500,0,1000,920))):
    im=Image.open(B+"aopa/%s.jpg"%nom).convert("L").crop(box); best=(-1,)
    for s in np.arange(.40,.62,.004):
        t=np.array(im.resize((int(im.size[0]*s),int(im.size[1]*s)),Image.LANCZOS),float); r,k=ncc(g,t)
        if r>best[0]: best=(r,s,k)
    r,s,k=best
    for s2 in np.arange(s-.004,s+.0041,.0008):
        t=np.array(im.resize((round(im.size[0]*s2),round(im.size[1]*s2)),Image.LANCZOS),float); r2,k2=ncc(g,t)
        if r2>best[0]: best=(r2,s2,k2)
    r,s,k=best; sx=round(im.size[0]*s)/im.size[0]; sy=round(im.size[1]*s)/im.size[1]; R[nom]=dict(s=float(sx),dx=float(k[1]-box[0]*sx),dy=float(k[0]-box[1]*sy)); print(nom,"corr %.3f"%r,R[nom])
json.dump(R,open(T+"recale.json","w"))
