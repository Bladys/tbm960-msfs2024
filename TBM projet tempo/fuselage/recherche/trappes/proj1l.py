import numpy as np
from scipy.optimize import least_squares
arm=lambda y:2.997+(y-612)/227.9
C={1:arm(1098.8),2:arm(1238.9),5:arm(1417.4)}
print({k:round(v,3) for k,v in C.items()})
def run(lab,P,joint,items,wfix=None):
    ks=list(P)
    x=np.array([v for k in ks for v in P[k]],float); ce=np.array([C[k] for k in ks for _ in (0,1)]); sg=np.array([-1,1]*len(ks))
    m=lambda p,a:(p[0]*a+p[1])/(p[2]*a+1)
    out=[]
    for usej in (False,True):
        def res(p):
            r=list(m(p,ce+sg*p[3]/2)-x)
            if usej: r.append(m(p,2.997)-joint)
            return r
        s=least_squares(res,[400,1000,0.02,0.27],x_scale=[100,1000,0.01,0.05]); p=s.x
        inv=lambda X:(p[1]-X)/(p[2]*X-p[0])
        print("==",lab,"joint used" if usej else "windows only","w=%.3f"%p[3],"res",np.round(s.fun,1),"joint-> %.3f"%inv(joint), "depth ratio 5.75/3.25 %.3f"%((1+p[2]*5.75)/(1+p[2]*3.25)))
        for n,X in items: print("   %-28s %7.1f -> arm %.3f"%(n,X,inv(X)))
    return p
KT={1:(3802.5,3938.5),2:(4087.8,4209.0),5:(4403.2,4507.0)}
run("N330KT",KT,2610.6,[("bag front y2230",2653.3),("bag rear y2230",2927.5),("bag front y2160",2655.2),("bag rear y2160",2929.3),("hinge fwd end",2696.4),("hinge aft end",2881.5),
   ("latch F fwd",2662),("latch F aft",2699),("key lock",2844),("latch R fwd",2864.6),("latch R aft",2896.4),("gpu placard l",2455),("gpu placard r",2545),("yellow dot",2622),("pictogram",2558),("cowl screw",2592)])
