import numpy as np
from scipy.optimize import least_squares
arm=lambda y:2.997+(y-612)/227.9
C={1:arm(1099.3),2:arm(1238.7),3:arm(1379),4:arm(1519.3)}
print("window centre arms",{k:round(v,3) for k,v in C.items()})
PG={1:(3074.3,3198.7),2:(2806.5,2923.6),3:(2553.7,2663.1),4:(2320.5,2421.6)}
HF={1:(3268.8,3370.4),2:(3054.3,3149.6),3:(2853.3,2941.6),4:(2673.8,2749.4)}
def run(lab,P,joint,items,f=None,cx=3000.):
    xs=[];sg=[];ce=[]
    for k,(r,fr) in P.items(): xs+=[r,fr]; sg+=[+1,-1]; ce+=[C[k],C[k]]
    xs=np.array(xs);sg=np.array(sg);ce=np.array(ce)
    def m(p,a): return (p[0]*a+p[1])/(p[2]*a+1)
    for usej in (False,True):
        def res(p):
            r=list(m(p,ce+sg*p[3]/2)-xs)
            if usej: r.append(m(p,2.997)-joint)
            return r
        s=least_squares(res,[-400,6000,0.06,0.27],x_scale=[100,1000,0.01,0.05]); p=s.x
        inv=lambda x:(p[1]-x)/(p[2]*x-p[0])
        print("==",lab,"joint used" if usej else "windows only","w=%.3f"%p[3],"res",np.round(s.fun,1),"joint->",round(inv(joint),3))
        for n,x in items: print("   %-26s %7.1f -> arm %.3f"%(n,x,inv(x)))
        A=abs(p[0]-cx*p[2]); 
        if f:
            psi=np.arctan2(p[2]*f,A); Z0=np.sin(psi)/p[2]
            sv=lambda a:f/(Z0*(1+p[2]*a)); print("   psi=%.1f deg  dist at arm 5.7: %.2f m ; vertical px/m at 5.75: %.1f at 3.25: %.1f"%(np.degrees(psi),Z0*(1+p[2]*5.7),sv(5.75),sv(3.25)))
            return_sv=sv
        else:
            print("   relative depth: 1+p2*a at 5.75 / at 3.25 =",(1+p[2]*5.75)/(1+p[2]*3.25))
run("N961PG",PG,4222.8,[("exit rear 1790",2771.8),("exit front 1790",2976.5),("exit rear 1840",2768.4),("exit front 1840",2973.8),("panel front 2070",4194.3),("panel rear 2030",3868),("plate rear",4022),("plate front",4230),("cowl front",4750)])
run("F-HAHF",HF,4197.5,[("exit rear 1814",3027.4),("exit front 1814",3191.1),("exit rear 1860",3022.8),("exit front 1860",3187.1),("panel front 2040",4174.2),("panel rear 2030",3992),("plate rear",4040),("plate front",4215),("cowl front",4646)],f=4761.)
