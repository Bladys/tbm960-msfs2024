exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
trous_()
for S in np.arange(74,92,2.):
    q,w,_=au([S]); print(S,qv(K.point(q-2.5*w,-2.5))[0].round(2),end=" ")
print()
def coupe(S,h,c):
    P.PM_H,P.PM_C=h,c; q,w,_=au([S]); o=[]
    for d in np.arange(-2.95,-1.05,.05):
        e=-np.arange(.3,4.2,.01); g=f_haut(K.point(q+e[:,None]*w,d)); i=np.nonzero((g[:-1]<0)&(g[1:]>=0))[0]; o.append(round(float(e[i[-1]]),2) if len(i) else None)
    return o
print([round(float(d),2) for d in np.arange(-2.95,-1.05,.05)])
import sys
for S in (float(x) for x in "80 82 84 88".split()):
    for h,c in ((0,0),(.22,.08)): print(S,h,c,coupe(S,h,c))
