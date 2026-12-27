import sys, numpy as np
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1]+"/..")
import surface_fuselage as S
exec(open(sys.argv[2],encoding="utf8").read().split("XB=lambda")[0].split("import surface_fuselage as S")[1])
plan_p = lambda a: 32.58 + .0347 * (np.asarray(a, float) + 132.55)
plan_c = lambda a: ipl(a, [(-262.5, 29.21), (-240, 30.02), (-222, 30.95), (-215, 31.19), (-190, 31.70), (-170, 32.25), (-158, 32.45), (-146, 32.30)])
P_CAB = [(0, 0), (.35, -.111), (.70, -.443), (.93, -.783), (.975, -.848), (.993, -.79), (1.0, -.555), (1.003, 9)]
P_POS = [(0, -1.0), (.30, -1.0), (.62, -1.0), (.925, -1.0), (.965, -1.12), (1.0, -1.40), (1.03, -1.95), (1.055, -2.42)]
x_pan = lambda a: ipl(a, [(-270, 8.95), (-160, 9.0), (-150, 11.2), (-140, 12.5), (-131.5, 13.4), (-126, 13.9), (-100, 13.9)])
_mel=lambda a:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(a,float)+158)/12,0,1))
def y_plaf(x,a):
    x,a=np.broadcast_arrays(np.asarray(x,float),np.asarray(a,float)); u=np.abs(x)/np.asarray(x_pan(a)); P,t=plan_p(a),_mel(a)
    return (plan_c(a)+ipl(u,P_CAB[:7]))*(1-t)+np.minimum(P,np.asarray(S.toit(x,a,ipl(u,P_POS)))[:,1])*t
for a in (-171,-165,-160,-155,-152,-150.5,-148.6,-146.9,-144,-140,-136,-133):
    X=np.array([0,4,8,9.42,10.3,11.2,12.1,13.]); A=np.full(8,float(a)); xe=float(np.abs(np.asarray(S.toit(np.array([float(x_pan(a))]),np.array([float(a)]),-2.6))[0,0]))
    print("a %7.1f"%a, "garni -2.6:",np.round(y_toit(X,A,-2.6),2)," -2.95:",np.round(y_toit(X[3:],A[3:],-2.95),2),"| plafond 070:",np.round(y_plaf(X,A),2),"| bord garniture 070 x reel %.2f"%xe)
