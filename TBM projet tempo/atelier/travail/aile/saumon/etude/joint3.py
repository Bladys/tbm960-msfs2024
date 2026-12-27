# joint exterieur de la glace : leve dans N2PD et F-HAHF, points releves sur les agrandissements sup_droite et sup_hdroite
import sys, io, contextlib, math
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
from scipy.optimize import least_squares
x=np.load(sys.argv[2]+"/cinq.npy"); cN,cH=x[:7],x[19:26]
N=np.array([(280,75),(370,105),(450,145),(520,190),(560,225),(600,290),(622,345),(629,385),(627,420),(612,470),(590,520),(555,580),(500,640),(440,700),(380,750),(300,805),(200,870),(100,925),(0,965)],float)/2.373+[1380,420]
Hh=np.array([(350,210),(420,235),(480,275),(530,330),(560,390),(570,440),(565,490),(545,550),(510,610),(460,670),(400,725),(340,770),(270,815),(210,845)],float)/7.658+[2480,1160]
g=np.linspace(-7.5,7.5,301)
def leve(cc,W,p):
    b=None
    for q0 in np.arange(241,247,.5):
        X=pt(np.full(301,q0),g); Nn=nm(np.full(301,q0),g); vis=((cc[3:6]-X)*Nn).sum(1)>0; d=np.linalg.norm(proj(cc,X,W)-p,axis=1)+1e6*~vis; k=d.argmin()
        if b is None or d[k]<b[0]: b=(d[k],q0,g[k])
    r=least_squares(lambda a: proj(cc,pt(np.array([a[0]]),np.array([a[1]])),W)[0]-p,[b[1],b[2]]); return (*r.x,np.abs(r.fun).max())
A=np.array([leve(cN,(1920,1280),p) for p in N]); B=np.array([leve(cH,WH,p) for p in Hh])
print("N2PD",A.round(2).tolist()); print("F-HAHF",B.round(2).tolist())
a=A[np.argsort(A[:,1])]; b=B[np.argsort(B[:,1])]
for v in (-6,-5,-4,-3,-2.4,-1.8,-1.2,-.8,-.4,0,.4,.8,1.2,1.8,2.5,3.5,4.5,5.5): print("v %.1f"%v,"N %.2f"%np.interp(v,a[:,1],a[:,0]),"H %.2f"%np.interp(v,b[:,1],b[:,0]))
