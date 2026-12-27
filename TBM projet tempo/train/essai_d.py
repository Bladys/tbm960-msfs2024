import cotes_photos as Q, numpy as np, math
from scipy.optimize import least_squares
np.set_printoptions(precision=1,suppress=True)
for cle in "GD":
    d=Q.PH[cle]
    for nomt,enleve in (("nez seul",("sol pr","sol pr2","axe av","sol av")),("sans levre",("levre nez","levre joint")),("sans joints haut",("joint av haut","joint ar haut","capot av haut")),("sans roues pr",("sol pr","sol pr2"))):
        d2=dict(d); d2["obs"]={k:v for k,v in d["obs"].items() if k not in enleve}
        best=None
        for f in (3,5,8,12):
            for D in (300,500,900):
                for a0 in (-100,0,80):
                    p0=[f,d["sg"]*D,10,a0,0,0,0,-46.3,-53.65,-47.4,-53.65,0]
                    r=least_squares(Q.res,p0,args=(d2,),x_scale=[1,300,20,60,.1,.1,.1,1,1,1,1,1],loss="soft_l1",f_scale=2.0,max_nfev=300)
                    if best is None or r.cost<best.cost: best=r
        p=best.x; print("==",cle,nomt,"f %.0f cam %s rot %s k1 %.3f cout %.1f a_axe %.2f"%(p[0]*1000,np.round(p[1:4]),np.round(np.degrees(p[4:7]),1),p[11]/10,best.cost,p[7]))
        cam=Q.Cam(p,d["centre"],d["sg"]); q=Q.points3d(d["sg"],p); print("   ",{n:tuple(np.round(cam(q[n])-np.array(m),1)) for n,m in d["obs"].items()})
