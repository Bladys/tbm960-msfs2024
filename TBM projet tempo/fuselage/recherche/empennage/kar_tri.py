"""rear part of the wing-body fairing: 3 views, left/right symmetry (right views mirrored)"""
import numpy as np, importlib.util, io, contextlib
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
def load(n):
    s=importlib.util.spec_from_file_location(n,n+".py"); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
G=load("ba_g42"); R=load("ba_ri"); D=load("ba_ds")
def ray(b,uv,mir):
    P,d=b.ray(uv); P=np.array(P,float).copy(); d=np.array(d,float); d=d/np.linalg.norm(d)
    if mir: P[1]*=-1; d=d*np.array([1,-1,1])
    return P,d
def tri(l):
    A=np.zeros((3,3)); B=np.zeros(3)
    for b,uv,m in l: P,d=ray(b,uv,m); M=np.eye(3)-np.outer(d,d); A+=M; B+=M@P
    X=np.linalg.solve(A,B); e=[]
    for b,uv,m in l: P,d=ray(b,uv,m); e.append(1000*float(np.linalg.norm(np.cross(X-P,d))))
    return X,e
g=(G,(876.2,726.7),False); r=(R,(3512.9,2640),False); d=(D,(1628,1463),True)
for n,l in (("g42+RIAT",[g,r]),("g42+D-FBNV",[g,d]),("RIAT+D-FBNV",[r,d]),("all three",[g,r,d])): X,e=tri(l); print("aft tip %-12s arm %.3f y %.3f z %.3f  miss mm %s"%(n,*X,np.round(e,0)))
print("directions:",[np.round(ray(*k)[1],2).tolist() for k in (g,r,d)])
# upper edge: intersect each g42 ray with the RIAT curve
U=np.array([(3200,2585),(3260,2586.6),(3301,2588.6),(3360,2595.6),(3400,2600.4),(3440,2606.7),(3480,2616),(3505.6,2625.4)]); fU=PchipInterpolator(U[:,0],U[:,1])
print("upper edge from g42 + RIAT curve")
for uv in [(791.1,697.7),(808.4,700.7),(825.8,703.6),(843.2,707.1),(849.8,709.3),(855.3,714.2),(865.7,719.8)]:
    def f(y):
        Q=G.aty(uv,y); q=R.proj(R.cam,Q)[0]
        return (q[1]-float(fU(np.clip(q[0],U[0,0],U[-1,0])))) if U[0,0]-40<q[0]<U[-1,0]+40 else np.nan
    ys=np.linspace(-.80,-.35,46); v=[f(y) for y in ys]; ok=False
    for i in range(45):
        if np.isfinite(v[i]) and np.isfinite(v[i+1]) and v[i]*v[i+1]<0:
            y=brentq(f,ys[i],ys[i+1]); print("  ",uv,"arm %.3f y %.3f z %.3f"%tuple(G.aty(uv,y))); ok=True
    if not ok: print("  ",uv,"no crossing", np.round(G.aty(uv,-.66),3))
