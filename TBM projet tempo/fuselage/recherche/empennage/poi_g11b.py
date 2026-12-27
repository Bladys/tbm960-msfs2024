import io, contextlib, numpy as np, importlib.util
from scipy.optimize import brentq
def load(n):
    s=importlib.util.spec_from_file_location(n,n+".py"); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
A=load("ba_g11")
R=np.array([(4.343,1.07),(4.352,1.111),(4.384,1.161),(4.423,1.192),(4.480,1.215),(4.545,1.235),(4.632,1.246),(4.721,1.250),(4.811,1.254),(4.902,1.244),(4.994,1.231),(5.088,1.216),(5.184,1.202),(5.257,1.190),(5.535,1.161),(5.627,1.129),(5.710,1.097),(5.791,1.069),(5.871,1.048),(5.949,1.025),(6.037,.999),(6.09,.985)])
def zw(a,y): return np.interp(a,R[:,0],R[:,1])+np.tan(np.radians(5.45))*(y-.757)
def hit(u):
    f=lambda y:(lambda q:q[2]-zw(q[0],y))(A.aty(u,-y))
    ys=np.linspace(.60,1.10,101); v=[f(y) for y in ys]
    for i in range(100):
        if v[i]*v[i+1]<=0:
            y=brentq(f,ys[i],ys[i+1]); q=A.aty(u,-y); return y,q
    return None
print("karman outer edge on the wing upper skin, TBM 960 p.11 left: px -> |y|, arm, z")
for u in ((713.2,583.1),(720.1,582.5),(724.5,581.7),(730,580.3),(735,579.5),(744.4,578.1),(752.1,578.5),(760.4,579.2),(768.7,579.8),(776.4,580.6),(780,581),(784.9,582.4),(789.9,583.5),(794.9,584.4),(799.9,585.2),(804.8,586.3),(809.8,587.4),(814.8,588.6),(820,589.6),(824.7,591.1),(830.3,592.5),(835.2,594.1),(841.3,595.8),(846.8,597.4),(852.4,599.1),(857.9,600.9),(863.4,602.5),(868.9,604.6),(871.2,605.5)):
    h=hit(u)
    if h: print("   %6.1f %6.1f  |y| %.3f arm %.3f z %.3f"%(*u,h[0],h[1][0],h[1][2]))
    else: print("   %6.1f %6.1f  none"%u)
print("front: karman nose and leading edge end (|y| .757)")
for u in ((710.7,588.6),(705.2,591.4),(701.3,596.3),(698.5,600.2)):
    q=A.aty(u,-.757); print("   %6.1f %6.1f arm %.3f z %.3f"%(*u,q[0],q[2]))
print("black patch: rear edge of the boot line and rear corner")
for u in ((744.4,578.1),(755,584.5),(766,591.4),(776.4,598),(752,606.5),(760,602.5),(770,600.5),(781,600)):
    h=hit(u)
    if h: print("   %6.1f %6.1f  |y| %.3f arm %.3f z %.3f"%(*u,h[0],h[1][0],h[1][2]))
    else:
        for y in (.9,1.0,1.1): q=A.aty(u,-y); print("   %6.1f %6.1f  y %.2f arm %.3f z %.3f wing %.3f"%(*u,y,q[0],q[2],zw(q[0],y)))
