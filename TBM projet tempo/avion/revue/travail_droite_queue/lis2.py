import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from bord import *
A_=tex("TBM960_EMPENNAGE","ALBD"); N_=tex("TBM960_EMPENNAGE","NORM"); O_=tex("TBM960_EMPENNAGE","COMP"); print("tailles",A_.shape,N_.shape,O_.shape)
def uvs(y,a):
    x,q=touche(y,a,1,.3); uv=np.zeros((len(y),2))
    for i,t in enumerate(q):
        if t>=0:
            p0,p1,p2=P[t]; d=(p1[1]-p0[1])*(p2[2]-p0[2])-(p1[2]-p0[2])*(p2[1]-p0[1]); u=((y[i]-p0[1])*(p2[2]-p0[2])-(a[i]-p0[2])*(p2[1]-p0[1]))/d; v=((p1[1]-p0[1])*(a[i]-p0[2])-(p1[2]-p0[2])*(y[i]-p0[1]))/d; uv[i]=M.UV[F[t]].T@np.array([1-u-v,u,v])
    return x,q,uv
# bord exact en deux points, puis droite
def bord(yy):
    a0=-324.6-(yy-55.0)*.9375; a=np.arange(a0+4,a0-4,-.01); x,q,uv=uvs(np.full(len(a),yy),a); n=lire(A_,uv)[:,:3].max(1)<.2; j=np.nonzero(n[:-1]&~n[1:])[0]; return a[j[-1]]
a1,a2=bord(57.0),bord(65.0); ys=np.arange(57,65,.1); ab=a1+(a2-a1)*(ys-57)/8
for d in (.03,.08,.15,.25):
    x,q,uv=uvs(ys,ab+d*1.46); n=lire(N_,uv); o=lire(O_,uv); print("a %.2f po du bord : NORM x"%d,np.round(n[:,0],2).tolist()[:80:2]); print("   NORM y",np.round(n[:,1],2).tolist()[:80:2]); print("   rugosite",np.round(o[:,1],2).tolist()[:80:2])
print("uv du bord",np.round(uvs(ys[[0,-1]],(ab+.05)[[0,-1]])[2],4).tolist())
