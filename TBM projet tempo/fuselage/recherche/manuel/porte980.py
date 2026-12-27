import warnings; warnings.filterwarnings('ignore')
from chaines import chains
import numpy as np
def rdp(P,e):
    P=np.array(P,float)
    if len(P)<3: return P
    a,b=P[0],P[-1]; d=b-a; n=np.hypot(*d)
    r=np.abs(np.cross(d,P-a))/n if n>1e-9 else np.hypot(*(P-a).T)
    i=int(r.argmax())
    if r[i]>e: return np.r_[rdp(P[:i+1],e)[:-1],rdp(P[i:],e)]
    return np.array([a,b])
def out(page,clip,fx,fz,mn,name,eps=0.35):
    print('==',name)
    for w,f,s in sorted(chains(page,clip,0.25),key=lambda a:(-a[0],min(p[0] for p in a[2]))):
        xs=[p[0] for p in s]; ys=[p[1] for p in s]
        if max(max(xs)-min(xs),max(ys)-min(ys))<mn: continue
        if f and max(f)<.2: continue
        q=rdp(s,eps)
        print('gras' if w>.5 else 'fin ',len(q),' '.join(f'({fx(a):.3f},{fz(b):+.3f})' for a,b in q))
# porte cabine: x = distance derriere le bord avant (largeur 1,08), h = distance sous le haut avant
L,R=160+61/8,160+1371/8; T=248+62/8
k=1.08/(R-L); print('porte cabine mm/pt',k*1000,'hauteur totale',k*((1586-62)/8))
out(645,(160,248,340,452),lambda a:(R-a)*k,lambda b:-(b-T)*k,4,'porte cabine (m; x derriere bord avant, z sous le haut)')
