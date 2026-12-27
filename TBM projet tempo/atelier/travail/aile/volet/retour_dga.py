# -*- coding: utf-8 -*-
"""pixels de la photo DGA -> point de la peau d'extrados du volet (sorti a 34 deg), rendu en (x, a) au repos et (s, h, t) du rail voisin"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from calage_dga import *
c=np.load(O+"cam_dga.npz")["c"]
def rayon_px(u,v):
    f=np.exp(c[6]); x,y=(u-W/2-c[7])/f,(v-H/2-c[8])/f; a,b=x,y
    for _ in range(8): g=1+c[9]*(a*a+b*b); a,b=x/g,y/g
    d=np.array([a,b,1.])@Ro.from_rotvec(c[3:6]).as_matrix(); return c[:3],d/np.linalg.norm(d)
def sur_volet(u,v,deg=34.,face="h",d=0.0):
    """intersection du rayon avec la peau du volet (prolongee) : point au repos"""
    C,D=rayon_px(u,v); M=np.linalg.inv(G.tourne_volet(deg)); C=G.applique(M,C); D=M[:3,:3]@D; t=400.
    # recherche : y - y_peau(x,a) = 0
    def g(t):
        p=C+t*D; x=min(max(p[0],29.7),203.); return p[1]-(G.y_haut if face=="h" else G.y_bas)(x,p[2])-d
    lo,hi=250.,1100.; ts=np.linspace(lo,hi,400); vv=[]
    for t in ts: vv.append(g(t))
    vv=np.array(vv); k=np.nonzero(vv[:-1]*vv[1:]<0)[0]
    if not len(k): return None
    a,b=ts[k[0]],ts[k[0]+1]
    for _ in range(50):
        m=.5*(a+b)
        if g(a)*g(m)<=0: b=m
        else: a=m
    return C+a*D
if __name__=="__main__":
    E={"encoche bord int debut":(736,1531),"encoche coin":(753.6,1568),"encoche arr int":(753.6,1571),"encoche arr ext":(737,1572),"bout coin av ext":(739,1575),"BF coin ext":(757.5,1636),"trait fin haut":(758,1574),"trait fin bas":(777,1624),"vis 1":(738.4,1589),"vis 2":(748.4,1613.6)}
    I={"nez coin a":(1678.7,1200.7),"nez coin b":(1687,1204),"nez coin c":(1696,1214.5),"nez coin d":(1711.6,1234.5),"encoche coin":(1712.5,1237.4),"encoche arr fin":(1721,1234.5),"arrondi 1":(1727,1240),"arrondi 2":(1731.5,1247.5),"BF coin int":(1754.5,1306),"BF ailleurs":(1651,1339)}
    for R,E_ in ((G.RAIL_E,E),(G.RAIL_I,I)):
        for n,(u,v) in E_.items():
            p=sur_volet(u,v)
            if p is None: print(n,"pas d'intersection"); continue
            s=R.sht(p); print("%-24s px (%.1f,%.1f)  x %.2f a %.2f   s %.0f h %.0f t %.0f   BF a %.2f"%(n,u,v,p[0],p[2],*s,G.a_bf(p[0])))
