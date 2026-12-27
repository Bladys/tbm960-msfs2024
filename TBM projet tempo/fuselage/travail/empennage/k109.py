# k109.py : camera de la vue de dessus du 960 sans se servir de la fente ; decalages libres de la fente ; -> cam109.npy et camera g06 de cams.json
import numpy as np, sys, json
import k105 as K
from k105 import *
from k106 import rb, BOUTS
import io
K.BF=np.load("ref/k105bf.npy")
def res3(w,poids=None):
    R,p=K.res(w,1); L=[]; q=poids or {}
    for n,s,X,d,sg in R:
        if n=="fente": continue
        L.append(d/q.get(n,{"boudin":.8,"bf":1.2}[n])/np.sqrt(len(d)/6))
    return np.r_[np.concatenate(L),(p/1.2).ravel(),rb(w)/.7,w[7]/1.5,(w[0]-np.log(3.5))/.6,w[8]/250,w[9]/250]
if __name__=="__main__":
    best=None; w0=np.load("cam106.npy")
    for f in (2500,4000,7000):
        w1=w0.copy(); w1[4:7]=np.array([0,20,-375])+(w0[4:7]-np.array([0,20,-375]))*f/(np.exp(w0[0])*1000); w1[0]=np.log(f/1000)
        q=least_squares(res3,w1,x_scale=np.r_[.1,.02,.02,.02,60,150,60,.5,100,100],max_nfev=4000); print("f0",f,"cout %.2f"%q.cost,"f %.0f"%(np.exp(q.x[0])*1000))
        if best is None or q.cost<best.cost: best=q
    w=best.x; np.save("cam109.npy",w); R,p=K.res(w,1); print("f %.0f pos %s prof %.1f pp %s"%(np.exp(w[0])*1000,w[4:7].round(0),w[7],w[8:].round(0)))
    for n,s,X,d,sg in R:
        k=np.array_split(np.arange(len(X)),6); print("%-7s cote %+d  ecart photo-modele (px, + = plus en arriere) "%(n,s)," ".join("%5.0f:%+.2f"%(X[i].mean(),np.median(d[i])) for i in k))
    for t,q in zip(PTS,p): print("%-20s modele-photo %+.2f %+.2f"%(t[0],*q))
    print("bouts",dict(zip([b[0] for b in BOUTS],rb(w).round(2))))
    J=json.load(open("cams.json")); J["cameras"]["g06"]=dict(f=float(np.exp(w[0])*1000),R=Rot.from_rotvec(w[1:4]).as_matrix().tolist(),pos=w[4:7].tolist(),k1=0,w=1524,h=1052,pp=[float(w[8]),float(w[9])])
    print(json.dumps({k:J["cameras"]["g06"][k] for k in ("f","pos","pp")})); json.dump(J,open("cams.json","w"))
