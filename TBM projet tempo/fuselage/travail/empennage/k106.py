# k106.py : camera de la vue de dessus tenue par les points du plan de symetrie et les bouts du plan ; les lignes du plan horizontal sont ensuite lues en ecart
import numpy as np, sys
import k105 as K
from k105 import *
K.BF=np.load("ref/k105bf.npy")
BOUTS=[("bord gauche Y55",14.3,55.),("bord gauche Y80",16.9,80.),("bord droit Y42",379.3,42.),("bord droit Y70",380.2,70.)]
def rb(w):
    e=[]
    for n,X,Y in BOUTS:
        s=1 if X<200 else -1; a=np.linspace(-359.5,-388.5,30); xb=98.15-np.clip(-363.6-a,0,None)*.065; ym=M.milieu_plan(np.minimum(xb,97.9),a); q=pr(w,np.stack([s*xb,ym,a],-1)); e.append(np.interp(Y,q[:,1],q[:,0])-X)
    return np.array(e)
LIBRE=[]   # corrections libres des lignes : (nom, decalage a, pente a)
def res2(w,sl=1.):
    R,p=K.res(w,1); L=[]
    for n,s,X,d,sg in R:
        L.append((d-0)/(sl*sg))
    return np.r_[np.concatenate(L),(p/.7).ravel() if 1 else 0,rb(w)/.6,w[7]/2.,(w[0]-np.log(8))/1.5,w[8]/300,w[9]/300]
w0=np.load("cam105.npy"); best=None
for sl in (30.,):
    for dz in (0,-.1,.1):
        w1=w0.copy(); w1[1:4]+=dz*np.array([1,0,0]); q=least_squares(lambda w:res2(w,sl),w1,x_scale=np.r_[.1,.02,.02,.02,60,150,60,.5,100,100],max_nfev=6000)
        if best is None or q.cost<best.cost: best=q
w=best.x; np.save("cam106.npy",w); R,p=K.res(w,1); print("cout %.2f f %.0f pos %s prof %.1f pp %s"%(best.cost,np.exp(w[0])*1000,w[4:7].round(0),w[7],w[8:].round(0)))
for n,s,X,d,sg in R:
    k=np.array_split(np.arange(len(X)),6); print("%-7s cote %+d  ecart photo-modele (px, + = plus en arriere) "%(n,s)," ".join("%5.0f:%+.2f"%(X[i].mean(),np.median(d[i])) for i in k))
for t,q in zip(PTS,p): print("%-20s modele-photo %+.2f %+.2f"%(t[0],*q))
print("bouts",dict(zip([b[0] for b in BOUTS],rb(w).round(2))))
if len(sys.argv)>1:
    for f in (2500,3500,5000,7000,12000):
        for sl in (30.,3.):
            w1=w.copy(); w1[4:7]=np.array([0,20,-375])+(w[4:7]-np.array([0,20,-375]))*f/(np.exp(w[0])*1000); w1[0]=np.log(f/1000); idx=[1,2,3,4,5,6,7,8,9]
            def g(z,o=w1): o=o.copy(); o[idx]=z; return res2(o,sl)
            q=least_squares(g,w1[idx],x_scale=np.r_[.02,.02,.02,60,150,60,.5,100,100],max_nfev=4000); o=w1.copy(); o[idx]=q.x; R,p=K.res(o,1)
            print("f %5d sl %2d cout %7.2f prof %+.1f pp %s | "%(f,sl,q.cost,o[7],o[8:].round(0))+" ".join("%s%+d %s"%(n[:2],s,"/".join("%+.1f"%np.median(d[i]) for i in np.array_split(np.arange(len(X)),3))) for n,s,X,d,sg in R)); print("        points",np.abs(p).max(1).round(1),"bouts",rb(o).round(1))
