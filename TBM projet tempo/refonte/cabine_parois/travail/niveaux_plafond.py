import sys, numpy as np
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1]+"/..")
import surface_fuselage as S
ipl=lambda x,p: np.interp(x,*np.array(sorted(p)).T)
def y_toit(x,a,d):
    x,a=np.broadcast_arrays(np.atleast_1d(np.asarray(x,float)),np.asarray(a,float)); u=x.copy()
    for _ in range(6): P=np.asarray(S.toit(u,a,d)); u=u+x-P[:,0]
    return np.asarray(S.toit(u,a,d))[:,1]
def d_soute(y,a):
    s=np.clip((np.asarray(y,float)-10)/5,0,1); return -2.3-.85*s*s*(3-2*s)*ipl(a,[(-271,0),(-262,.65),(-252,1),(-240,1)])
XB=lambda a: ipl(a,[(-262.6,8.0),(-240,8.15),(-231,8.4),(-217,9.0),(-192,9.42),(-170.9,9.42)])
YB=lambda a: ipl(a,[(-262.6,28.7),(-240,29.60),(-231,29.98),(-217,30.45),(-200,31.08),(-184,31.60),(-171,31.85)])
for a in (-171,-184,-200,-217,-231,-239,-241,-242.4,-245,-250,-255,-260,-262.6):
    xb=float(XB(a)); ds=float(d_soute(30,a)); r=[float(y_toit(np.array([x]),np.array([float(a)]),d)[0]) for x,d in ((xb,-2.6),(0,-2.6),(xb,ds),(0,ds),(xb,-.6),(0,-.6))]
    print("a %7.1f xb %.2f  yb %.2f axe %.2f | garniture bord %.2f axe %.2f | soute d %.2f bord %.2f axe %.2f | d-.6 bord %.2f axe %.2f"%(a,xb,YB(a),YB(a)+1.08*(xb/9.42)**2,r[0],r[1],ds,r[2],r[3],r[4],r[5]))
