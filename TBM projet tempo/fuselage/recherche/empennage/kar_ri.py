import numpy as np, importlib.util, io, contextlib
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
s=importlib.util.spec_from_file_location("b","ba_ri.py"); b=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
L=[(2420,2768.7),(2438,2783),(2460,2795.8),(2499.8,2810.3),(2539.8,2821),(2580,2829.7),(2619.7,2835.7),(2680.2,2842.5),(2719,2844.2),(2760,2844.2),(2800,2842.5),(2840,2837),(2900,2829),(2949.5,2817),(3000.4,2805),(3059.7,2791),(3120.2,2774.7),(3183,2757.5),(3240,2741.5),(3301,2725.4),(3347,2712.5),(3400.3,2695.6),(3440.3,2680.3),(3480.2,2661),(3494.7,2654.4)]
R=[(2578.5,2959),(2619.7,2956.8),(2680,2949.8),(2720,2943.5),(2750.4,2937.4),(2800,2929),(2832.7,2924.8),(2860,2922),(2900,2920),(2941,2918),(3000.4,2917.6),(3059.7,2916.6),(3099.6,2914.7),(3139.6,2912.3),(3183,2908.6),(3240,2902.3),(3277.6,2896.5),(3308.3,2889.3),(3360,2877),(3400,2869),(3440,2862),(3480,2853.7),(3519,2845),(3538,2842)]
Ru=np.array(R); fR=PchipInterpolator(Ru[:,0],Ru[:,1])
cam=b.cam
def solve(uv):
    P,d=b.ray(uv)
    def g(y):  # y>0 : half offset
        t=(-y-P[1])/d[1]; Q=P+t*d; q=b.proj(cam,np.array([[Q[0],y,Q[2]]]))[0]
        if q[0]<Ru[0,0]-60 or q[0]>Ru[-1,0]+60: return np.nan,Q,q
        return q[1]-float(fR(np.clip(q[0],Ru[0,0],Ru[-1,0]))),Q,q
    ys=np.linspace(.02,.85,84); v=[g(y)[0] for y in ys]; out=[]
    for i in range(len(ys)-1):
        if np.isfinite(v[i]) and np.isfinite(v[i+1]) and v[i]*v[i+1]<0:
            y=brentq(lambda t:g(t)[0],ys[i],ys[i+1]); _,Q,q=g(y); out.append((Q[0],y,Q[2],q[0]))
    return out
print("karman inner edge on the belly (arm, |y|, z)")
for uv in L:
    for o in solve(uv): print("  L%s -> arm %.3f |y| %.3f z %.3f  (right u %.0f)"%(uv,*o))
def yp(uv,y): return b.aty(uv,y)
print("upper edge left karman, y=-0.677 fus side")
for uv in ((3200,2585),(3260,2586.6),(3301,2588.6),(3360,2595.6),(3400,2600.4),(3440,2606.7),(3480,2616),(3505.6,2625.4),(3512.9,2640),(3494.7,2654.4)): print("  ",uv,"arm %.3f y %.3f z %.3f"%tuple(yp(uv,-.665)))
print("project right tip", b.proj(cam,np.array([[7.0,.65,1.13],[6.9,.6,1.05],[7.0,.6,1.10]])))
