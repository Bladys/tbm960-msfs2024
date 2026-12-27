# controle independant : photo BAS 2066622 (aile GAUCHE TBM 700 N101NX) -> RIAT 2019 (aile gauche 700A) -> plan
import numpy as np
from scipy.optimize import least_squares
n=np.array([(457,457.5),(751,439),(1043.5,422.5),(610,579.5),(897,571.5)],float)
r=np.array([(2145,1722.5),(2236,1886),(2322,2046.5),(2058.5,1811.5),(2139,1975)],float)
def Hm(p,X):
    X=np.atleast_2d(X); w=p[6]*X[:,0]+p[7]*X[:,1]+1
    return np.c_[(p[0]*X[:,0]+p[1]*X[:,1]+p[2])/w,(p[3]*X[:,0]+p[4]*X[:,1]+p[5])/w]
def ajuste(sel,dn=0):
    N=n+dn; M=np.c_[N[sel],np.ones(len(sel))]; k=np.linalg.lstsq(M,r[sel],rcond=None)[0]
    return least_squares(lambda p:(Hm(p,N[sel])-r[sel]).ravel(),np.r_[k[:,0],k[:,1],0,0],x_scale=np.r_[1,1,1e3,1,1,1e3,1e-3,1e-3]).x
src=np.array([[100,287],[1000,208],[1318,672]],float); dst=np.array([[239.5,-133.9],[239.5,-178.4],[200.8,-182.0]],float)
A=np.linalg.solve(np.c_[src,np.ones(3)],dst)
def plan(uv): q=(np.atleast_2d(uv)-np.array([1800,1380]))*2; return np.c_[q,np.ones(len(q))]@A
te=lambda x:-178.4+(239.5-x)/(239.5-200.8)*(-182.0+178.4)
rng=np.random.default_rng(1); al=list(range(5)); p0=ajuste(al); print("residus px RIAT",np.round(Hm(p0,n)-r,1).tolist())
sols=[ajuste(al,rng.normal(0,0.7,n.shape)) for _ in range(60)]
for k,v in {"alesage charniere ext.":(67.8,334),"bout arriere de l'oeil":(62,328),"levre sup. bout saumon":(92,339),"peau inf. bout saumon":(72,375),"cloison 1 pied":(244,361),"cloison 2 pied":(392,350),"boulon 1":(525,293),"boulon 2":(527.5,310),"boulon 3":(530.5,327),"boulon 4 semelle":(517.5,333),"bout arriere ferrure":(518.5,262),
  "trou rond 4 vis (centre)":(323.5,435.5),"bord trou rond int.":(337,435),"bord trou rond ext.":(311,435.5),"trou bouche rond noir avant":(513.5,351.5)}.items():
    L=np.array([plan(Hm(p,v))[0] for p in sols]); m=plan(Hm(p0,v))[0]; e=L.std(0)
    print("%-28s |x| %.3f m (%.1f in) a %.2f in  ecart-type (%.2f, %.2f) in  devant BF %.0f mm"%(k,m[0]*0.0254,m[0],m[1],e[0],e[1],(m[1]-te(m[0]))*25.4))
