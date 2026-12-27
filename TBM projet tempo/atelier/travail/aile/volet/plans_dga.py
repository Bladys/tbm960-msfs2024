# -*- coding: utf-8 -*-
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from pose_dga import *
def sur_plan(u,v,R,t,deg=34.):
    C,D=rayon_px(u,v); M=np.linalg.inv(G.tourne_volet(deg)); C=G.applique(M,C); D=M[:3,:3]@D; o=R.pt(0,0,t); k=((o-C)@G.U_VOLET)/(D@G.U_VOLET); p=C+k*D; return p,R.sht(p)
PE,QE=section_plan(G.RAIL_E,22.); PI_,QI=section_plan(G.RAIL_I,-32.)
def bords(q,s):
    h=q[:len(q)//2]; i=np.arange(len(q)); top=q[:60]; bot=q[62:]; o=np.argsort(top[:,0]); o2=np.argsort(bot[:,0]); return np.interp(s,top[o,0],top[o,1]),np.interp(s,bot[o2,0],bot[o2,1])
print("plaque exterieure, plan t = 22")
for n,(u,v) in {"vis 1":(738.5,1589.3),"vis 2":(748.3,1613.5),"bas a":(722,1575),"bas b":(728,1587),"bas c":(740,1604.5),"bas d":(750,1620),"bas e":(755.5,1634),"haut a":(736.5,1573),"haut b":(746,1599),"haut c":(752,1615.5)}.items():
    p,q=sur_plan(u,v,G.RAIL_E,22.); a,b=bords(QE,q[0]); print("%-7s s %.0f h %.0f   extrados %.0f intrados %.0f  -> %.0f mm sous l'extrados, %.0f au-dessus de l'intrados"%(n,q[0],q[1],a,b,a-q[1],q[1]-b))
print("bout interieur, peau d'extrados (s, t)")
for u,v in ((1712.3,1236.5),(1716,1234.8),(1719,1234.3),(1723,1236.5),(1727,1241),(1732,1248),(1738,1259),(1745,1277),(1750,1291),(1755,1304)):
    p=sur_volet(u,v); q=G.RAIL_I.sht(p); print("  px (%.0f,%.0f) s %.0f t %.0f  x au repos %.2f"%(u,v,q[0],q[2],p[0]))
print("bord interieur de l'echancrure ext (le long du nez) : intersection avec le nez calcule")
# nez : surface menee ; on cherche le t dont la courbe de nez passe par le pixel
def t_nez(u,v,R,ts):
    best=None
    for t in ts:
        P,q=section_plan(R,t,81,10); uv=px(P[6:80]); d=np.hypot(uv[:,0]-u,uv[:,1]-v); k=int(d.argmin())
        if best is None or d[k]<best[0]: best=(d[k],t,q[6+k,0],q[6+k,1])
    return best
for u,v in ((736,1532),(741,1541),(745,1549),(749,1557),(753,1565)): print("  ext px",(u,v),"-> d %.1f px t %.0f s %.0f h %.0f"%t_nez(u,v,G.RAIL_E,np.arange(-75,-20,3.)))
for u,v in ((1679,1200.7),(1687,1204),(1691,1208),(1696,1214.5),(1704,1224.5),(1711,1234)): print("  int px",(u,v),"-> d %.1f px t %.0f s %.0f h %.0f"%t_nez(u,v,G.RAIL_I,np.arange(0,110,4.)))
