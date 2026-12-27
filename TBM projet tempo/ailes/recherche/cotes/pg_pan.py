import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, aile_off as A
from camera import Cam, arm
C=Cam('n961pg'); print('pos camera (po)',np.round(C.pos,1),'f',C.f)
G=.0254
# intrados officiel dans le repere H : conversion "empennage" : y = 39.8203 z - .9306 bras - 58.68 ; a = -39.8203 bras - .9306 z + 47.80
YY=np.linspace(.65,6.08,28); 
def grille(z0,fl):
    pts=[]
    for y in YY:
        _,(al,zl)=A.section(y,6.5,2.0,z0,n=81); zl=zl+fl*(y/6.0805)**2; pts.append(np.c_[al,zl])
    return pts
def inter(uv,z0,fl,n=60):
    P=grille(z0,fl); d=C.dir([uv])[0]; o=C.pos; best=None
    # marche le long du rayon : cherche f = hauteur rayon - hauteur intrados = 0
    from scipy.optimize import brentq
    def h(t):
        p=o+d*t; y=abs(p[0])*G; b=(47.80-.9306*1.2-p[2])/39.8203; z=(p[1]+.9306*b+58.68)/39.8203; b=(47.80-.9306*z-p[2])/39.8203; z=(p[1]+.9306*b+58.68)/39.8203
        i=np.clip(np.searchsorted(YY,y)-1,0,len(YY)-2); w=np.clip((y-YY[i])/(YY[i+1]-YY[i]),-.05,1.05); q=P[i]*(1-w)+P[i+1]*w; o_=np.argsort(q[:,0]); return z-np.interp(b,q[o_,0],q[o_,1],left=np.nan,right=np.nan),b,y,z
    T=np.linspace(60,900,1700); H=np.array([h(t)[0] for t in T]); r=[]
    for k in range(len(T)-1):
        if np.isfinite(H[k]) and np.isfinite(H[k+1]) and H[k]*H[k+1]<0: t=brentq(lambda s:h(s)[0],T[k],T[k+1]); r.append(h(t)[1:])
    return r
if __name__=='__main__':
    for z0,fl in ((.98,0.),(1.0,.0),(1.0,.03)):
        print('z0',z0,'fleche',fl)
        for n,uv in {'vanne BA bas':(2310,2234),'pitot pied':(2077,2258),'anneau pied':(1853,2252),'anneau1 g':(1898,2229),'anneau1 d':(2055,2225),'anneau2 g':(2212,2263),'anneau2 d':(2388,2259),'anneau3 g':(2520,2291),'anneau3 d':(2655,2282)}.items():
            r=inter(uv,z0,fl); print('   %-14s'%n,[tuple(np.round(q,3)) for q in r][:3])
