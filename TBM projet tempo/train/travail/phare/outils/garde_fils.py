# garde de la gaine et des fils a la fonderie, le long de leur axe
import sys
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src"); sys.dont_write_bytecode=True
import numpy as np, math, cotes_train as K, pieces_train_corps as C, pieces_train_phare as P, formes
f=C.champ_corps(); D=lambda q: np.asarray(f(np.atleast_2d(np.asarray(q,float))))
L=[]; vrai=formes.balaye
def espion(Q,r,*a,**k): L.append((np.array(Q),r if np.isscalar(r) else max(r),a)); return vrai(Q,r,*a,**k)
P.balaye=espion; P.fils()
for Q,r,a in L:
    T=np.vstack([Q[i]+(Q[i+1]-Q[i])*t for i in range(len(Q)-1) for t in np.linspace(0,1,6)]); d=D(T)-r; print("rayon %.3f, %d points, %s : garde mini %.3f en %s"%(r,len(Q),a[1:2],d.min(),np.round(T[d.argmin()],2)))
    if r>.07 and len(Q)>4: print("   le long de la gaine :"," ".join("y%.1f:%+.2f"%(q[1],e) for q,e in zip(T[::9],d[::9])))
