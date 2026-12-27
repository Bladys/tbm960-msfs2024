# -*- coding: utf-8 -*-
"""bord de fuite releve automatiquement (plus fort gradient couleur pres du bord du modele) : ecart photo - modele en pouces, par rayon"""
from bande_ba import *
from scipy.ndimage import gaussian_filter
def corde(r): ex,inn=K.section(r,60); a=ex[0]; f=(ex[-1]+inn[-1])/2; return float(np.hypot(*(f-a)))
def releve(k,num,face,lo=-1.3,hi=.9,r0=10.4,r1=27,ppi=24):
    J,R_,S=deroule(k,num,face,r0,r1,ppi,x0=-2,x1=13); G=gaussian_filter(J.astype(float),(2.0,1.2,0)); D=np.sqrt((np.gradient(G,axis=1)**2).sum(2)); o={}
    for r in np.arange(26,10.4,-1.):
        i=np.abs(R_-r)<.15; c=corde(r); m=(S>c+lo)&(S<c+hi); g=D[i][:,m].mean(0); j=g.argmax(); b=(S>-.6)&(S<.6); h=D[i][:,b].mean(0); jb=h.argmax(); o[r]=(S[m][j]-c,g[j],S[b][jb],h[jb])
    return o
L=[("n330kt",0,'av'),("fhahf554",0,'av'),("n960dh",0,'av'),("n961pg",2,'av'),("n330kt",3,'ar'),("n960dh",3,'ar'),("n961pg",0,'ar'),("fhahf554",3,'ar'),("fhahf651",3,'ar')]
T=[releve(*l) for l in L]
print("ecart du BF (pouces, + = plus large que le modele) [force du contraste]"); print("R    "+"".join("%-17s"%("%s %d%s"%(k[-7:],n,f)) for k,n,f in L))
for r in np.arange(26,10.4,-1.): print("%4.0f "%r+"".join("%+5.2f [%3.0f]       "%(t[r][0],t[r][1]) for t in T))
print("\necart du BA (+ = la pale commence plus loin que le modele)")
for r in np.arange(26,10.4,-1.): print("%4.0f "%r+"".join("%+5.2f [%3.0f]       "%(t[r][2],t[r][3]) for t in T))
