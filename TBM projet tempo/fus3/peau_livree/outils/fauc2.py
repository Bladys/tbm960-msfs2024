import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/peau_livree/outils"); sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_fus/travail_arriere_contre")
from camp import *
import ba_g05_l as G
np.set_printoptions(precision=2,suppress=True,linewidth=200)
CG=np.load(W+"relecture_fus/travail_arriere_contre/cam_g05.npy"); M=np.array([[-.9306,39.8203],[-39.8203,-.9306]])
def versH(q): q=np.atleast_2d(q); ya=q[:,[0,2]]@M.T; return np.c_[-q[:,1]/.0254,ya[:,0]-58.68,ya[:,1]+47.80]
def touche(o,D):
    """premiere intersection du rayon avec la peau de reference (toutes sections, x signe)"""
    c0=float((np.array([0,0,-240.0])-o)@D); t=np.linspace(max(10,c0-160),c0+160,2600); X=o+D*t[:,None]; ok=(X[:,2]<-74)&(X[:,2]>-403.9); a=np.clip(X[:,2],-403.9,-74); yc=S.YC(a); r=np.hypot(X[:,0],X[:,1]-yc); m=ok&(r<40); g=np.ones(len(t)); g[m]=r[m]-S.rayon(np.arctan2(np.abs(X[m,0]),X[m,1]-yc[m]),a[m]); k=np.nonzero(g<0)[0]
    if not len(k): return np.full(3,np.nan)
    lo,hi=t[k[0]-1],t[k[0]]
    for _ in range(26):
        m=(lo+hi)/2; x=o+D*m; yc=float(S.YC(x[2])); v=np.hypot(x[0],x[1]-yc)-float(S.rayon(np.arctan2(abs(x[0]),x[1]-yc),x[2])); lo,hi=(m,hi) if v>0 else (lo,m)
    return o+D*(lo+hi)/2
def ray(uv):
    o,d=G.ray(CG,uv); A=versH(o)[0]; B=versH(o+d)[0]; D=B-A; return A,D/np.linalg.norm(D)
for k,L in dict(croisement=[(978,607)],arriere=[(981.2,607.9),(1000,609.8),(1020,611.2),(1040,613.1),(1060,617.5),(1077.5,620.3),(1095,621.3)],avant=[(990,613.5),(1000,617.0),(1010,619.4),(1020,622.5),(1030,626),(1040,628.1),(1060,630.9),(1075,631.3)],faucille_haut=[(912,565.5),(931,579),(945,588.5),(960,597.5),(970,603)],faucille_bas=[(900,576.5),(913,585),(925,592.5),(940,600),(960,605)]).items():
    print(k); print(np.array([touche(*ray(p)) for p in L]))
print("F-HAHF decale de (2.3, 3.2) px")
d=np.array([2.3,3.2])
ar=np.array([(2363,1282.8),(2370,1283.6),(2385,1285.6),(2400,1287.7),(2420,1290.3),(2440,1292.9),(2455,1294.9)])-d; av=np.array([(2366,1285.3),(2374,1288.6),(2382,1292.6),(2390,1297.0),(2398,1301.8),(2404,1305.8),(2407,1308.0)])-d
print("arriere\n",sur_peau("fhahf554",ar)); print("avant\n",sur_peau("fhahf554",av))
