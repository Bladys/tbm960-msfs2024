import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from mes import *
V="3l95vt"
def rotd(P,q):   # roulis de l'image autour du centre de vue
    return P
G=dict(pin=(930,238),
  noir_ext=[(938,340),(940,400),(941.5,450),(942.5,500),(943,550),(942.5,600),(941.5,640)],
  noir_int=[(931,340),(933,400),(936,450),(937,500),(937,550),(936,600),(935,640)],
  coin=(940,655), crete=[(877,420),(877.5,460),(878.5,500),(879,550)], ch=(878,394), cb=(880,580), haut=[(900,369),(910,355),(920,342)])
D=dict(pin=(66,264.5),
  noir_ext=[(74,340),(82,380),(90,420),(98,470),(106,510),(116,550)],
  noir_int=[(81,340),(88,380),(97,430),(105,475),(114,520),(124,560),(134,600),(144,640)],
  coin=(149,672), crete=[(160,430),(165,450),(170,480),(175,500),(181,530),(187,560),(192,585)], ch=(156,415), cb=(195,597), haut=[(140,406),(130,399),(120,390),(110,382),(100,375)])
def P3(c,u,v,b,deg,dx,dy):
    a=-45.05-b; P=ouvre(c,u,v,a,deg); return P+np.array([c*dx,dy,0])
def dligne(p,q0,q1):
    q0,q1,p=map(np.asarray,(q0,q1,p)); d=(q1-q0)/np.linalg.norm(q1-q0); w=p-q0; return d[0]*w[1]-d[1]*w[0]
def res(x,c,M,h_fixe=None,b_fixe=None,roulis=0.0,detail=False):
    deg,dx,dy,h,b2,ut,ub=x
    if h_fixe is not None: h=h_fixe
    if b_fixe is not None: b2=b_fixe
    pj=lambda u,v,b: proj(V,P3(c,u,v,b,deg,dx,dy))[0]
    r=[]; uf=K.x_charniere(-45.05)-.03
    r+=list((pj(0,0,.05)-np.array(M["pin"]))*1.0)
    e0,e1=pj(1.2,0,.0),pj(uf,0,.0); r+=[dligne(p,e0,e1) for p in M["noir_ext"]]
    i0,i1=pj(1.2,.085,.0),pj(uf,.085,.0); r+=[dligne(p,i0,i1) for p in M["noir_int"]]
    r+=list((pj(uf-.05,0.0,.10)-np.array(M["coin"]))*1.0)
    c0,c1=pj(ut,h,b2),pj(ub,h,b2); n0=len(r); r+=[dligne(p,c0,c1) for p in M["crete"]]; r+=list(c0-np.array(M["ch"]))+list(c1-np.array(M["cb"]))
    return np.array(r)
from scipy.optimize import least_squares
for c,M,nm in ((1,G,"gauche"),(-1,D,"droite")):
    h0=.58 if c>0 else .72
    for (hf,bf) in ((None,None),(None,2.17),(h0,2.17),(None,1.6),(None,2.6),(.9,None)):
        s=least_squares(res,[87 if c>0 else 78,0,0,h0,2.17,1.4,4.6],args=(c,M,hf,bf),loss="soft_l1"); x=s.x.copy()
        if hf is not None: x[3]=hf
        if bf is not None: x[4]=bf
        r=res(s.x,c,M,hf,bf); print(nm,"h",hf,"b",bf,"-> angle %.1f dx %.2f dy %.2f h %.2f b2 %.2f ucrete %.2f..%.2f"%tuple(x),"rms %.2f max %.1f"%(np.sqrt((r**2).mean()),abs(r).max()))
