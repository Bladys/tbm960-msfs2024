# axe de charniere externe de l'aileron : photo BAS 2066682 (aile droite TBM 700 N101NX) -> RIAT 2019 (aile gauche 700A) -> plan
import numpy as np
from scipy.optimize import least_squares
n=np.array([(775,509.5),(442.5,492),(123,480.5),(608.5,643.5),(294.5,637),(8.5,632.5)],float)   # centres des trappes rondes, N101NX
r=np.array([(2145,1722.5),(2236,1886),(2322,2046.5),(2058.5,1811.5),(2139,1975),(2213.5,2126)],float) # memes trappes, RIAT
def Hm(p,X):
    X=np.atleast_2d(X); w=p[6]*X[:,0]+p[7]*X[:,1]+1
    return np.c_[(p[0]*X[:,0]+p[1]*X[:,1]+p[2])/w,(p[3]*X[:,0]+p[4]*X[:,1]+p[5])/w]
def ajuste(sel):
    M=np.c_[n[sel],np.ones(len(sel))]; k=np.linalg.lstsq(M,r[sel],rcond=None)[0]
    s=least_squares(lambda p:(Hm(p,n[sel])-r[sel]).ravel(),np.r_[k[:,0],k[:,1],0,0],x_scale=np.r_[1,1,1e3,1,1,1e3,1e-3,1e-3]); return s.x
src=np.array([[100,287],[1000,208],[1318,672]],float); dst=np.array([[239.5,-133.9],[239.5,-178.4],[200.8,-182.0]],float)
A=np.linalg.solve(np.c_[src,np.ones(3)],dst)
def plan(uv):  # px RIAT d'origine -> (x, a) pouces
    q=(np.asarray(uv,float)-np.array([1800,1380]))*2; return np.c_[np.atleast_2d(q),np.ones(len(np.atleast_2d(q)))]@A
te=lambda x:-178.4+(239.5-x)/(239.5-200.8)*(-182.0+178.4)
pts={"alesage de charniere":(1237.5,359),"bout arriere de l'oeil":(1243,351.5),"bord arriere peau inf., bout saumon":(1228,409),"bord arriere peau inf., bout int. baie":(705,384),"bord arriere levre sup., saumon":(1208,361),"bord arriere levre sup., int.":(712,331),"cloison 5.38 pied":(851,384),"cloison 5.71 pied":(1025,394),
"clip 1":(728,377),"clip 2":(747,377),"cale verticale support volet":(690,340)}
al=list(range(6)); sols=[ajuste(al)]+[ajuste([i for i in al if i!=j]) for j in al]
print("residus trappes (px RIAT)",np.round(Hm(sols[0],n)-r,1).tolist())
for k,v in pts.items():
    L=np.array([plan(Hm(p,v))[0] for p in sols]); m=L[0]; e=np.abs(L-m).max(0)
    print("%-40s |x| %.3f m (%.1f in) a %.2f in +-(%.2f, %.2f)  devant le bord de fuite %.0f mm"%(k,m[0]*0.0254,m[0],m[1],e[0],e[1],(m[1]-te(m[0]))*25.4))
# controle : fente avant de l'aileron vue par RIAT
for k,v in {"fente avant bout ext (RIAT)":(2135,1508),"fente avant bout int (RIAT)":(2269,1745)}.items(): print(k,np.round(plan(v)[0],2))
print("---- extremite interieure de la baie d'aileron (ferrure du rail externe de volet)")
def corde_inf(x): # jeu avant inferieur de l'aileron -> bord de fuite, mm (RIAT 2019)
    return 493+(435-493)*(x-200.8)/(239.5-200.8)
for k,v in {"trou sombre arriere":(698.5,293),"boulon 1":(695.5,319),"boulon 2":(694.5,338),"boulon 3":(692.5,357),"boulon 4 sur la semelle":(707.5,363),"bout arriere de la ferrure":(702,283),"face externe de la ferrure":(704,335),
   "clip fer a cheval 1":(727,377),"clip fer a cheval 2":(747,377),"plaque inf. bord avant int.":(665,434),"plaque inf. bord avant ext.":(697,434),"plaque inf. bord arr.":(698,386),"trou oblong plaque":(679,420)}.items():
    L=np.array([plan(Hm(p,v))[0] for p in sols]); m=L[0]; e=np.abs(L-m).max(0); d=(m[1]-te(m[0]))*25.4
    print("%-32s |x| %.3f m (%.1f in) a %.2f in +-(%.2f, %.2f)  devant BF %.0f mm  (%.2f de la corde inferieure)"%(k,m[0]*0.0254,m[0],m[1],e[0],e[1],d,d/corde_inf(m[0])))
m=plan(Hm(sols[0],(1237.5,359)))[0]; print("charniere externe : %.3f de la corde inferieure"%((m[1]-te(m[0]))*25.4/corde_inf(m[0])))
