import sys; from perce2 import *
from vieux import ech
def table(noms, sgn=1, bins=None, n=12000):
    X=np.concatenate([place(np.r_[z[k+"|v"], ech(z[k+"|v"],z[k+"|t"],n)][::2]) for k in noms]); return X
if __name__=="__main__":
    X=table(["PP_CADRE"]); np.save("env_cadre.npy",X); eb=[-.6,-.4,-.2,-.05,.05,.15,.25,.35,.45,.55,.65,.75,.85]
    print("PP_CADRE d min par U et e"); print("U      "+" ".join("%6.2f"%e for e in eb[:-1]))
    for u0 in np.arange(0,7,.1):
        g=(X[:,0]>=u0)&(X[:,0]<u0+.1); l=[]
        for a,b in zip(eb[:-1],eb[1:]): h=g&(X[:,1]>=a)&(X[:,1]<b); l.append("%6.2f"%X[h,2].min() if h.any() else "   .  ")
        print("%.1f    "%u0+" ".join(l))
