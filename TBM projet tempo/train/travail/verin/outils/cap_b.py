import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import numpy as np, pieces_train_verin as P, cotes_train as K
H=np.linalg.inv(K.T2H)
for nom,o,d,r in (("A",P.A0,P.DA,P.RA),("B",P.B0,P.DB,P.RB),("C",P.C0,P.DC,P.RC)):
    x=np.cross(d,(0,1,0)); x/=np.linalg.norm(x); y=np.cross(d,x); print(nom,"origine T",np.round((H@np.r_[o,1])[:3],2),"direction T",np.round(H[:3,:3]@d,3),"longueur",{"A":P.LA,"B":P.LB,"C":P.LC}[nom])
    for s in np.arange(1.5,3.6,.1):
        best=9
        for rr in (r,r+.05):
            C=np.array([o+d*s+rr*(np.cos(t)*x+np.sin(t)*y) for t in np.linspace(0,2*np.pi,90)]); T=C@H[:3,:3].T+H[:3,3]; m=(T[:,1]>26.42)&(T[:,1]<30.28); q=np.hypot(T[:,0]-7.2,T[:,2]+.75)
            if m.any(): best=min(best,q[m].min())
        print("  s %.1f  plus pres de l'axe de la douille %.2f"%(s,best),end="")
    print()
