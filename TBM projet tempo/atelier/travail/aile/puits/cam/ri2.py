import numpy as np
from scipy.optimize import least_squares, brentq
from ri1 import load, pair
LE=lambda y: 4.327+.02777*(y-.84)
TE=lambda y: 6.072-.0920*(y-.823)
F=np.array([-.02,.038,.15,.273,.568,.80,1.0]); G=np.array([1.035,1.013,.985,.965,.952,.966,.990])
from scipy.interpolate import PchipInterpolator
gz=PchipInterpolator(F,G)
DIH=.1222
def zlow(a,y,bend=0.0):
    y=abs(y); f=(a-LE(y))/(TE(y)-LE(y)); k=(TE(y)-LE(y))/(TE(.757)-LE(.757))
    z0=1.04+(gz(np.clip(f,-.02,1.02))-1.04)*k
    return z0+DIH*(y-.757)+bend*(y-.757)**2
def hit(b,uv,side=-1,dz=0.0,bend=0.0):
    P,d=b.ray(uv); P=np.array(P,float); d=np.array(d,float)
    def f(y):
        t=(side*y-P[1])/d[1]; Q=P+t*d; return Q[2]-(zlow(Q[0],y,bend)+dz)
    ys=np.linspace(.2,6.4,125); v=[f(y) for y in ys]
    for i in range(len(ys)-1):
        if v[i]*v[i+1]<0:
            y=brentq(f,ys[i],ys[i+1]); t=(side*y-P[1])/d[1]; return P+t*d
    return np.full(3,np.nan)
if __name__=="__main__":
    b=load("cam_ba_ri")
    pts=[("LE root (boot corner)",(2437,2738)),("door outer edge fwd corner",(2480,2459)),("door outer edge mid",(2560,2452.5)),("door outer edge aft corner start",(2630,2447)),
     ("fwd outboard corner rounding",(2465,2470)),("aft outboard corner end",(2660,2462)),
     ("hinge-like line fwd",(2472,2477)),("hinge-like line aft",(2655,2465)),
     ("fwd edge S 1",(2475,2488)),("fwd edge S 2",(2500,2501)),("fwd edge S 3",(2540,2516)),("fwd edge S 4",(2560,2530)),("fwd edge S 5",(2570,2541)),("fwd edge S 6",(2577,2557)),("fwd edge S 7",(2580,2568)),("fwd edge S 8",(2583,2600)),("fwd edge S 9",(2590,2632)),("inboard fwd corner of door",(2596,2650)),
     ("door inboard edge mid",(2670,2644)),("door inboard aft corner",(2745,2637)),
     ("transverse seam 1 fwd",(2572,2541)),("transverse seam 1 aft",(2694,2530)),("transverse seam 2 fwd",(2580,2566)),("transverse seam 2 aft",(2710,2553)),
     ("door aft edge 1",(2666,2480)),("door aft edge 2",(2680,2505)),("door aft edge kink",(2696,2532)),("door aft edge 3",(2710,2553)),("door aft edge 4",(2725,2590)),("door aft edge 5",(2731,2608)),
     ("skin aft edge 1",(2664,2465)),("skin aft edge 2",(2685,2497)),("skin aft edge 3",(2705,2523)),("skin aft edge 4",(2722,2549)),("skin aft edge 5",(2738,2590)),("skin aft edge step corner",(2750,2608)),
     ("pocket aft outboard start",(2750,2640)),("pocket aft 2",(2768,2656)),("pocket aft extreme",(2777,2677)),("pocket aft 4",(2773,2697)),("pocket aft 5",(2757,2716)),("pocket inboard aft",(2730,2728)),("pocket inboard extreme",(2690,2732)),("pocket inboard fwd",(2660,2732)),("pocket fwd inboard",(2620,2719)),("pocket fwd 2",(2590,2700)),("pocket fwd 3",(2570,2680)),("pocket fwd extreme",(2565.5,2664)),("pocket fwd outboard",(2572,2645)),("pocket fwd outboard top",(2586,2634)),
     ("fork end/axle hole",(2663,2701)),("bar outboard fwd",(2638,2648)),("bar outboard aft",(2667,2646)),("bar inboard fwd",(2650,2700)),("bar inboard aft",(2678,2703)),
     ("drain near root LE",(2537,2729)),("its red mark",(2531,2715)),("drain outboard of gear",(2627,2427)),("its red mark",(2619,2412)),
     ("seam aft of well 1",(2752,2608)),("seam aft 2",(2790,2670)),("seam aft 3",(2812,2706)),("seam fwd 1",(2583,2700)),("seam fwd 2",(2600,2740)),
     ("root seam 1",(2520,2744)),("root seam 2",(2600,2742)),("root seam 3",(2660,2741)),("root seam 4",(2740,2735)),("root seam 5",(2805,2730)),
     ("flap gap fwd edge inboard",(2885,2694)),("flap gap aft edge inboard",(2916,2690)),("flap TE inboard",(3112,2690)),
     ("inboard fairing front tip",(2793,2720)),
     ("panel A c",(2477,2671)),("panel B c",(2427,2575)),("panel C c",(2376,2479)),("panel aft row c",(2500,2370)),
     ]
    print("%-36s %8s %8s %8s | %7s %7s | frac chord"%("left wing, on lower skin","arm","|y|","z","a in","x in"))
    for n,uv in pts:
        q=hit(b,uv); a,y,z=q[0],-q[1],q[2]
        print("%-36s %8.3f %8.3f %8.3f | %7.1f %7.1f | %.3f"%(n,a,y,z,43.25-a/.0254,y/.0254,(a-LE(y))/(TE(y)-LE(y))))
    # karman red spot: on belly fairing, unknown y; use z ~0.95 plane
    for z in (.93,.95,.97):
        P,d=b.ray((2703,2752)); t=(z-P[2])/d[2]; print('red spot z',z,np.round(P+t*d,3))
