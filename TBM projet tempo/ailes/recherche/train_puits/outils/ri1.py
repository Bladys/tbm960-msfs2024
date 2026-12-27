import numpy as np, importlib.util, io, contextlib, os
from scipy.optimize import least_squares
H=os.path.dirname(os.path.abspath(__file__))
def load(n):
    s=importlib.util.spec_from_file_location(n,os.path.join(H,n+".py")); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
def pair(b,n,l,r,g=(5,1.,1.0),pr=True):
    f=lambda q: np.r_[b.proj(b.cam,[[q[0],-q[1],q[2]]])[0]-l, b.proj(b.cam,[[q[0],q[1],q[2]]])[0]-r]
    s=least_squares(f,g)
    if pr: print("  %-38s arm %.3f |y| %.3f z %.3f  resid px %s"%(n,*s.x,np.round(f(s.x),1)))
    return s.x,f(s.x)
if __name__=="__main__":
    b=load("cam_ba_ri")
    print("cam",np.round(b.cam,3))
    # px per metre at the wing
    X=np.array([5.2,-1.2,1.0])
    for d,n in ((np.array([1,0,0.]),'arm'),(np.array([0,1,0.]),'y'),(np.array([0,0,1.]),'z')):
        print(n,np.round(b.proj(b.cam,[X+d*.5])[0]-b.proj(b.cam,[X-d*.5])[0],1))
    P=[("drain outboard of gear (black)",(2627,2427),(3117,3161)),
       ("drain red mark",(2619,2412),(3121,3172)),
       ("pocket inboard end (guess)",(2690,2731),(2920,3007)),
       ("pocket fwd end",(2567,2670),(2808,3030)),
       ("pocket aft end",(2778,2678),(3020,3043)),
       ("panel A near root LE",(2477,2671),(2785,3100)),
       ("panel B",(2427,2575),(2832,3151)),
       ("panel C",(2376,2479),(2896,3208)),
       ("panel aft row 1",(2500,2370),(3057,3203)),
       ("flap gap/inboard fairing outboard corner fwd",(2893,2694),(3113,3021)),
       ("flap gap aft corner",(2915,2690),(3140,3017)),
       ("flap TE inboard corner",(3112,2692),(3318,2999)),
      ]
    for p in P: pair(b,*p)
