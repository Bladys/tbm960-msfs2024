# -*- coding: utf-8 -*-
"""Teinte de la levre et du pied de rampe le long du bord libre, sur les agrandissements de 3l95vt : R - B a chaque (a, part de la largeur de la levre)."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_cam2 import *
from PIL import Image
import json, numpy as np
R=json.load(open("recale.json")); W_="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"
q=lambda c,u,v,a: pjc(pt3(c,u,v,-45.05-a,DEG[c]),x)[0]
IM={"base":np.asarray(Image.open(W_+"vues/3l95vt.jpg").convert("RGB")).astype(float)}
for n in R:
    try: IM[n]=np.asarray(Image.open(W_+"aopa/%s.jpg"%n).convert("RGB")).astype(float)
    except Exception as e: pass
def coul(p,n):
    r=dict(s=1.0,dx=0.0,dy=0.0) if n=="base" else R[n]; X=(p[0]-r["dx"])/r["s"]; Y=(p[1]-r["dy"])/r["s"]; I=IM[n]; i,j=int(round(Y)),int(round(X))
    if not(2<=i<I.shape[0]-2 and 2<=j<I.shape[1]-2): return None
    return I[i-1:i+2,j-1:j+2].reshape(-1,3).mean(0)
xch=lambda a:5.95+.75*(-45.05-a)/42.25
x1=lambda a:float(np.interp(-a,[46.1,53.0,63.0,71.0],[1.06,.93,.86,.69])); x2=lambda a:float(np.interp(-a,[46.9,51.0,57.0,63.0,80.7,82.45],[1.47,1.45,1.57,1.70,1.74,1.10]))
for c,n in ((1,"12_ie3knv"),(-1,"base")):
    print("porte","G" if c>0 else "D",n)
    for a in (-46.5,-47.5,-48.5,-49.5,-50.5,-51.5,-52.5,-54,-56,-58,-60,-63,-66,-70):
        L=[]
        for t in (-.9,-.5,.08,.25,.4,.55,.7,.85,.95):
            if t<0: u=xch(a)-x1(a)-(x2(a)-x1(a))*(-t); v=.14+(.72-.14)*(-t)
            else: u=xch(a)-x1(a)+(x1(a)-.03)*t; v=.14
            p=q(c,u,v,a); k=coul(p,n); L.append("%s"%("hors" if k is None else "%3d/%+3d"%(k.mean(),k[0]-k[2])))
        p=q(c,xch(a)-.03,.14,a); print("  a %.1f  bord libre px (%.0f,%.0f) img z (%.0f,%.0f) | rampe %s | levre %s"%(a,*p,(p[0]-780)*3.2,(p[1]-320)*3.2," ".join(L[:2])," ".join(L[2:])))
