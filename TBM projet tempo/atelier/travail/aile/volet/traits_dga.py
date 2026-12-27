# -*- coding: utf-8 -*-
"""traits fins de l'extrados du volet : photo DGA redressee dans (s, t) puis moyennee le long de s : profil de luminosite en travers (t), aux deux bouts"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from pose_dga import *
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter,gaussian_filter1d
im=np.asarray(Image.open(SRC).convert("RGB"),float); lum=im.mean(2)
for cote,R,ts,s0,s1 in (("I",G.RAIL_I,np.arange(-58,140,1.0),100,360),("E",G.RAIL_E,np.arange(-140,20,1.0),80,320)):
    ss=np.arange(s0,s1,2.0); tg=np.linspace(ts[0],ts[-1],9); N=[]
    for t in tg:
        P,q=section_plan(R,t); i=np.arange(0,45); j=i[np.argsort(q[i,0])]; N.append(np.stack([np.interp(ss,q[j,0],P[j,c]) for c in range(3)],1))
    N=np.array(N); Z=np.empty((len(ts),len(ss)))
    for a,t in enumerate(ts):
        k=min(int(np.searchsorted(tg,t)-1),len(tg)-2); k=max(k,0); f=(t-tg[k])/(tg[k+1]-tg[k]); p=px(N[k]*(1-f)+N[k+1]*f); Z[a]=map_coordinates(lum,[p[:,1],p[:,0]],order=1)
    L=Z-gaussian_filter(Z,(14,14)); L=np.clip(L,-15,15)
    print(cote,"profil en t du contraste local moyen (negatif = trait sombre), par quarts de s")
    n=len(ss)//4; pr=[gaussian_filter1d(L[:,b*n:(b+1)*n].mean(1),1.2) for b in range(4)]; tot=gaussian_filter1d(L.mean(1),1.2)
    k=np.argsort(tot)[:14]; print("  minima :",[(float(ts[i]),round(float(tot[i]),2)) for i in sorted(k)])
    for b in range(4): i=np.argsort(pr[b])[:6]; print("  s %d-%d :"%(ss[b*n],ss[(b+1)*n-1]),[(float(ts[x]),round(float(pr[b][x]),1)) for x in sorted(i)])
    v=np.clip((L+8)/16,0,1)*255; Image.fromarray(v.astype(np.uint8)).resize((len(ss)*7,len(ts)*5),Image.BICUBIC).save(O+"ref/traits_%s.png"%cote); print("  image : t de %.0f (haut) a %.0f (bas), s de %d a %d"%(ts[0],ts[-1],s0,s1))
