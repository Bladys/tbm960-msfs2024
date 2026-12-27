import sys; sys.argv=['x','riat_cam2.npy']; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from riatpts import *
from scipy.ndimage import map_coordinates
raw=np.asarray(Image.open(E+'photos/riat19_orig.jpg').convert('L'),float)
B=dict(a=(2105.5,2183,1700,1743),b=(2019,2098,1789,1833),c=(None,2274,1865,1906),d=(2100,2177,1955,1994),e=(2282,2359,2026,2066),h=(2176,2252,2106,2147),i=(2363,2438,2171,2212),j=(2241,2308,2238,2275),k=(2297,2367,2355,2395),l=(2460,2536,2349,2389),m=(2345,2412,2460,2496),n=(2392,2458,2558,2592),o=(2440,2507,2653,2689))
T=np.linspace(0,2*np.pi,361)
def cercle(p,t=T):
    a0,y0,da,dy=p; ar=a0+da/2*np.cos(t); y=y0+dy/2*np.sin(t); z=[zinf(a,b,z0,fg) for a,b in zip(ar,y)]; return proj(cam,np.c_[ar,-y,z])
def ajuste(b):
    u0,u1,v0,v1=b; um=(u0+u1)/2 if u0 else u1-38; q=surf((um,(v0+v1)/2)); rond=u0 is None
    def f(p):
        P=[p[0],p[1],p[2],p[2] if rond else p[3]]; c=cercle(P,T[::6]); r=[c[:,0].max()-u1,c[:,1].min()-v0,c[:,1].max()-v1]
        if not rond: r.insert(0,c[:,0].min()-u0)
        return r
    s=least_squares(f,[q[0],abs(q[1]),.2,.2][:3 if rond else 4],x_scale=.1); p=list(s.x)+([s.x[2]] if rond else []); return np.array(p)
def compte(p):
    """deroule l'anneau : meilleur rayon (contraste max), puis frequence dominante"""
    best=None
    for k in np.arange(.94,1.07,.01):
        t=np.linspace(0,2*np.pi,721)[:-1]; c=cercle([p[0],p[1],p[2]*k,p[3]*k],t); v=map_coordinates(raw,[c[:,1],c[:,0]],order=3); w=np.convolve(np.r_[v[-40:],v,v[:40]],np.ones(41)/41,'same')[40:-40]; s=v-w; F=abs(np.fft.rfft(s))[14:61]; j=int(F.argmax())+14; e=F.max()/np.median(F)
        if best is None or F.max()>best[2]: best=(k,j,F.max(),e,np.argsort(-F)[:3]+14)
    return best
if __name__=='__main__':
    R={}
    for k,b in B.items():
        p=ajuste(b); n=compte(p); y=p[1]; R[k]=p.tolist(); print('%s centre bras %.3f |y| %.3f ; diam bras %.3f envergure %.3f ; fraction corde %.3f ; vis: %d (rapport %.1f, candidats %s, k %.2f)'%(k,p[0],y,p[2],p[3],(p[0]-A.LE(y))/A.c(y),n[1],n[3],n[4],n[0]))
    json.dump(R,open(OUT+'riat_panneaux.json','w'))
