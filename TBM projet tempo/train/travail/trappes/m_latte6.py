# -*- coding: utf-8 -*-
"""Latte et joint des deux portes : (u, v) de chaque ligne lue sur les agrandissements de 3l95vt, camera reajustee."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_cam2 import *
from scipy.optimize import least_squares
R=json.load(open("recale.json")); T1=lambda n,P,o=(0,0),z=1: [((o[0]+p[0]/z)*R[n]["s"]+R[n]["dx"],(o[1]+p[1]/z)*R[n]["s"]+R[n]["dy"]) for p in P]
D=lambda P: T1("09_70ynwe",P,(80,370),3); G=lambda P: T1("10_abylut",P,(530,380),3)
q=lambda c,u,v,a: pjc(pt3(c,u,v,-45.05-a,DEG[c]),x)[0]
def ligne_uv(c,pts,u=None,v=None):
    A=np.linspace(-47,-66,39); f=lambda z: (z[0] if u is None else u, z[-1] if v is None else v)
    def r(z):
        uu,vv=f(z); Q=np.array([q(c,uu,vv,a) for a in A]); out=[]
        for p in np.array(pts):
            d=[]
            for a0,a1 in zip(Q[:-1],Q[1:]):
                e=a1-a0; t=np.clip((p-a0)@e/(e@e),0,1); w=p-a0-t*e; d.append((np.linalg.norm(w),np.sign(e[0]*(p-a0)[1]-e[1]*(p-a0)[0])))
            m=min(d); out.append(m[0]*m[1])
        return np.array(out)
    s=least_squares(r,[.3,.4] if u is None and v is None else [.4],diff_step=1e-3); return f(s.x),r(s.x)
def ab(c,p,u=None,v=None):
    """(a, u) d'un point dont on connait v, ou (a, v) si on connait u"""
    s=least_squares(lambda z:q(c,z[0] if u is None else u,z[0] if v is None else v,z[1])-p,[.4,-50.],diff_step=1e-3); return s.x
print("portes",DEG)
DR=dict(joint_dehors=D([(345,170),(440,350),(540,540),(640,720),(740,890),(800,980)]),pli_latte=D([(350,240),(430,490),(500,620)]),bord_bas=D([(515,740),(590,880),(700,1040),(835,1225)]),crete=D([(500,740),(545,900),(610,1250)]))
GA=dict(joint_dehors=G([(300,50),(285,120),(250,300),(228,480),(205,650),(165,900),(130,1080),(100,1250),(75,1400),(45,1580)]),pli_latte=G([(380,130),(350,300),(332,410)]),trait_vertical=G([(185,1050),(192,1300),(198,1560)]),crete=G([(240,600),(245,1000),(252,1400),(256,1560)]))
for c,n,dd in ((-1,"DROITE",DR),(1,"GAUCHE",GA)):
    print(n)
    for k in ("joint_dehors","pli_latte","bord_bas"):
        if k in dd:
            (u,v),r=ligne_uv(c,dd[k]); print("  %-13s libre u %.3f v %.3f  residus %s"%(k,u,v,np.round(r,1)))
            for uu in ((.115,.2) if k=="joint_dehors" else (.27,.35) if k=="pli_latte" else (.57,.86,1.56)): (_,v),r=ligne_uv(c,dd[k],u=uu); print("  %-13s u impose %.3f -> v %.3f  residus %s"%("",uu,v,np.round(r,1)))
print("DROITE vis latte 1, 2 : (u, a) si v=.32 :",[np.round(ab(-1,np.array(p),v=.32),2) for p in D([(310,425),(402,602)])]," si v=.25 :",[np.round(ab(-1,np.array(p),v=.25),2) for p in D([(310,425),(402,602)])])
print("GAUCHE vis latte 1 : si v=.32",np.round(ab(1,np.array(G([(395,265)])[0]),v=.32),2)," v=.25",np.round(ab(1,np.array(G([(395,265)])[0]),v=.25),2))
print("DROITE bout du tube, centre : si u=.115 (v, a) ",np.round(ab(-1,np.array(D([(280,172)])[0]),u=.115),2),"| GAUCHE",np.round(ab(1,np.array(G([(368,15)])[0]),u=.115),2))
print("DROITE vis dorees 2, 3 si v=.24 :",[np.round(ab(-1,np.array(p),v=.24),2) for p in D([(175,232),(253,372)])],"| GAUCHE",[np.round(ab(1,np.array(p),v=.24),2) for p in G([(445,55),(413,210)])])
print("DROITE bout avant de la latte, haut (u=.24)",np.round(ab(-1,np.array(D([(355,235)])[0]),u=.24),2)," bas",np.round(ab(-1,np.array(D([(265,255)])[0]),u=.35),2),"| GAUCHE haut",np.round(ab(1,np.array(G([(300,90)])[0]),u=.24),2)," bas",np.round(ab(1,np.array(G([(400,95)])[0]),u=.35),2))
