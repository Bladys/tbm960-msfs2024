# d'ou vient l'arc : rangs de la nappe autour de t = -20..5, cote glace
import sys, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
import pieces6_prise as PR; np.set_printoptions(precision=1,suppress=True,linewidth=200)
S=PR.Creux(1); tz=np.arange(-52,173,1.5)
P,U,L,noir,c=S.rangs(tz)
for t in (-40,-30,-22,-16,-10,-4,0):
    i=np.argmin(abs(tz-t)); d=[]; h=[]
    for p in P[:,i]:
        g=np.linspace(0,90,181); q,n,_,_=S.nu(np.full(181,tz[i]),g); v=(p-q); k=np.argmin((v**2).sum(1)); d.append(g[k]); h.append((v[k]@n[k])*25.4)
    print("t",tz[i],"d",np.array(d)[14:],"\n      h",np.array(h)[14:])
