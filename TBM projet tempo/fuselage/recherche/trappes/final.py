import numpy as np
from scipy.optimize import least_squares
# window centre arms: mean of official top render and manual top view, relative to MAC leading edge = 4.392 m ; cowl joint 3.000
def fit(P,C,joint,J=3.000):
    ks=list(P); x=np.array([v for k in ks for v in P[k]],float); ce=np.array([C[k] for k in ks for _ in (0,1)])
    first=np.array([v for k in ks for v in P[k]]); s0=np.sign(P[ks[0]][1]-P[ks[0]][0])
    left=(P[ks[-1]][0]>P[ks[0]][0])  # x grows aft
    sg=np.array([-1,1]*len(ks)) if left else np.array([1,-1]*len(ks))
    m=lambda p,a:(p[0]*a+p[1])/(p[2]*a+1)
    res=lambda p:list(m(p,ce+sg*p[3]/2)-x)+[m(p,J)-joint]
    s=least_squares(res,[400 if left else -400,1000 if left else 6000,0.05,0.27],x_scale=[100,1000,0.01,0.05])
    p=s.x; return p,(lambda X:(p[1]-X)/(p[2]*X-p[0])),s.fun
CR={1:5.140,2:5.754,3:6.369,4:6.984}; CL={1:5.140,2:5.754,5:6.537}
PG={1:(3074.3,3198.7),2:(2806.5,2923.6),3:(2553.7,2663.1),4:(2320.5,2421.6)}
HF={1:(3268.8,3370.4),2:(3054.3,3149.6),3:(2853.3,2941.6),4:(2673.8,2749.4)}
KT={1:(3802.5,3938.5),2:(4087.8,4209.0),5:(4403.2,4507.0)}
p,i,r=fit(PG,CR,4222.0); print("PG w=%.3f"%p[3],np.round(r,1))
for n,a,b in (("exit",2771.8,2976.5),("window2",2806.5,2923.6),("fwd panel",3966,4191),("belly plate R",4021,4232),("cowl latch rear",4260,4324),("cowl latch mid",4478,4489),("cowl latch front",4646.5,4714),("cowl front joint",4751,4751),("elt?",0,0)):
    print("  %-18s %.3f %.3f  w=%.3f"%(n,i(a),i(b),abs(i(a)-i(b))))
p,i,r=fit(HF,CR,4198.0); print("HF w=%.3f"%p[3],np.round(r,1))
for n,a,b in (("exit",3027.4,3191.1),("window2",3054.3,3149.6),("fwd panel",3992,4174.6),("belly plate R",4040,4218),("cowl latch rear",3880+648/1.85,3880+746/1.85),("cowl latch mid",3880+985/1.85,3880+1002/1.85),("cowl latch front",3880+1253/1.85,3880+1360/1.85),("cowl front joint",4648.6,4648.6)):
    print("  %-18s %.3f %.3f  w=%.3f"%(n,i(a),i(b),abs(i(a)-i(b))))
p,i,r=fit(KT,CL,2611.0); print("KT w=%.3f"%p[3],np.round(r,1))
for n,a,b in (("bag door 2190",2654.5,2928.7),("hinge",2696.4,2881.5),("cowl latch rear",2473.8,2561.5),("cowl latch front",1850,1950),("blister",2400.5,2440),("cowl front joint",1791.7,1791.7),("yellow dot",2622,2622),("plate L",3300+0,3300+0)):
    print("  %-18s %.3f %.3f  w=%.3f"%(n,i(a),i(b),abs(i(a)-i(b))))
# screws of the right panel, F-HAHF (zoom offset 3880,1780 scale 1.85)
top=[(239,332),(278,321),(320,320),(361,319),(403,318),(445,317),(486,319),(519,343)]
print("top screws HF arms",[round(fit(HF,CR,4198.0)[1](3880+x/1.85),3) for x,y in top])
left=[(213,366),(209,408),(210,452),(212,495),(214,539),(217,583),(219,626)]
print("rear col y",[round(1780+y/1.85,1) for x,y in left],"pitch px",np.round(np.diff([y/1.85 for x,y in left]),1))
print("----- EB237554")
E={1:(1705.9,1794.6),2:(1900.0,1986.3),5:(2143.4,2227.8)}
p,i,r=fit(E,CL,1042.8); print("E w=%.3f"%p[3],np.round(r,1),p)
z=lambda x:abs((p[0]-p[1]*p[2])/(p[2]*i(x)+1)**2)
for n,a,b in (("bag door mid",1060.2,1189.5),("cabin door front",2041,2041),("button",2469.3,2469.3),("static port",2894,2894),("dark spot low",2865,2865),("gpu placard",990,1023.6),("gpu latch",1006,1006),("cowl screw",1034.5,1034.5),("pictogram",1053.6,1053.6),("pilot door rear",1480+1330/2.05,1480+1330/2.05),("baggage latch F",900+468/2.8,900+518/2.8),("baggage latch R",900+702/2.8,900+780/2.8)):
    print("  %-18s %.3f %.3f  w=%.3f  scale %.0f"%(n,i(a),i(b),abs(i(a)-i(b)),z(a)))
print("N330KT rear")
p,i,r=fit(KT,CL,2611.0)
for n,a in (("cabin door front",4304),("cabin door rear",4681),("rect light",4702),("round dot",4656.6),("static port",5108)):
    print("  %-18s %.3f"%(n,i(a)))
