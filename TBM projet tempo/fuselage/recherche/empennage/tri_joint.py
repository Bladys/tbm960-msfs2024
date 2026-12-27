import io, contextlib, numpy as np, importlib.util
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
def load(n):
    s=importlib.util.spec_from_file_location(n,n+".py"); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
A=load("ba_g11"); B=load("ba_gr"); G=load("ba_gx")
rear=np.array([(831,488.5),(820,497),(810,505.5),(800,513.5),(790,520),(780,527),(768.5,535)],float)
f=PchipInterpolator(rear[::-1,0],rear[::-1,1])
print("rear part of the wing/fairing joint: p.11 (960 left, mirrored) x tender p.9 (850 right)")
for u in ((809.8,587.4),(814.8,588.6),(820,589.6),(824.7,591.1),(830.3,592.5),(835.2,594.1),(841.3,595.8),(846.8,597.4),(852.4,599.1),(857.9,600.9),(863.4,602.5),(868.9,604.6),(871.2,605.5)):
    out=[]
    def g(y):
        q=A.aty(u,-y); p=B.proj(B.cam,[q[0],y,q[2]])[0]
        return p[1]-float(f(p[0])) if 768.5<=p[0]<=831 else np.nan
    ys=np.linspace(.60,1.0,161); v=[g(y) for y in ys]
    for i in range(160):
        if np.isfinite(v[i]) and np.isfinite(v[i+1]) and v[i]*v[i+1]<0:
            y=brentq(g,ys[i],ys[i+1]); q=A.aty(u,-y); out.append("arm %.3f |y| %.3f z %.3f"%(q[0],y,q[2]))
    print("  ",u,out)
def tri(a,b):
    M=np.zeros((3,3)); w=np.zeros(3); R=[]
    for c,u,s in ((A,a,-1),(B,b,1)):
        P,d=c.ray(u); d=d/np.linalg.norm(d); P=P*np.array([1,s,1]); d=d*np.array([1,s,1]); N=np.eye(3)-np.outer(d,d); M+=N; w+=N@P; R.append((P,d))
    X=np.linalg.solve(M,w); return X,1000*max(np.linalg.norm(np.cross(X-P,d)) for P,d in R)
print("points: upper screws of the rear strip, both aircraft")
for n,a,b in (("screw 1",(820.7,565.2),(817,459)),("2",(836.8,565.2),(800,464)),("3",(850.4,565.7),(781.5,469)),("4",(864.1,566.1),(762.5,474)),("5",(870.3,566.8),(755,476)),("6",(883.9,568.9),(730.5,483)),("7",(899.5,570.3),(704,491.5)),("8",(914.8,571.3),(675.5,501)),("TE corner",(871.2,605.5),(768.5,535))):
    X,e=tri(a,b); print("   %-10s arm %.3f |y| %.3f z %.3f miss %.0f mm"%(n,*X,e))
