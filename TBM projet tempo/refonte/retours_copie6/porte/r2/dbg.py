import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_prise as PR, pieces6_fente as PF
s0=PR._soude
def libres(m,t):
    from collections import Counter
    T=m.triangles(); T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; E=Counter(tuple(sorted((a,b))) for f in T.tolist() for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0]))); n0=PR._ordinaire(1)[3]
    ct=PR.contour(); r=[]
    for (a,b),n in E.items():
        if n!=1: continue
        q,h=K.vers_carte(m.V[[a,b]]); l,d=ct.proche(q)
        if abs(d).max()>.4 and (-h).max()<49 and l.min()>1: r.append((a,b,l.round(1).tolist(),(-d).round(2).tolist(),(-h).round(2).tolist()))
    print(t,len(r)); [print("  ",x) for x in r[:14]]
def soude(m,*a,**k): libres(m,"avant"); r=s0(m,*a,**k); libres(r,"apres"); return r
PR._soude=soude; PR.ebrasement(1)
