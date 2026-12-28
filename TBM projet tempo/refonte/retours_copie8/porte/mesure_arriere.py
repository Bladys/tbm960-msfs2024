# bord arriere de l'ouverture : points releves sur F-HAHF et N279SF -> abscisse l sur vitre_porte et ecart (mm, + = le vrai est plus vers le dehors de l'ouverture)
import sys, io, contextlib, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
import peau as K, pieces6_prise as PR
def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def pr(w,X): c=(X-w[3:6])@rot(w[:3]).T; return np.stack([w[6]*c[:,0]/c[:,2]+w[7],w[6]*c[:,1]/c[:,2]+w[8]],1)
D="refonte/retours_copie8/porte/"; ct=PR.contour(); L=ct.longueur_mm if not callable(ct.longueur_mm) else ct.longueur_mm(); l=np.arange(0,L,2.); q=ct.a(l); n=ct.normale(l); X,X1=K.point(q),K.point(q+n*(10/25.4)); co=K.C("vitre_porte"); lv,dv=co.proche(q)[:2]
z=1.0179; V=np.load(D+"voy.npy")
FH=np.array([(325,140),(305,210),(290,250),(275,300),(258,390),(243,500),(233,600),(227,700),(225,800),(227,900),(232,1000)],float)*z/1.9+(130,250); NS=np.array([(1440,130),(1420,180),(1400,250),(1382,330),(1370,420),(1364,520),(1360,620),(1358,720),(1360,820),(1362,900)],float); NS=(NS-(1094,0))*z/3.4+(110,10)
har=np.array([[20.8,24.4,-144.4]]); vr={"calefh_0":np.array((283,163))*z/1.9+(130,250),"cale08_0":(np.array((1342,231))-(1094,0))*z/3.4+(110,10)}
for nom,cal,PT in (("F-HAHF","calefh_0",FH),("N279SF","cale08_0",NS)):
    w=np.load(D+cal+".npy"); dec=vr[cal]-pr(w,har)[0]; u=pr(w,X)+dec*np.array([1,1]); d=(pr(w,X1)-pr(w,X))/10; m=np.linalg.norm(d,axis=1); print(nom,"decalage du voyant px",dec.round(1))
    for p in PT: i=np.argmin(((u-p)**2).sum(1)); e=((p-u[i])@d[i])/m[i]**2; print("   l %5.0f  y %.1f a %.1f  ecart %+5.1f mm (px/mm %.2f)"%(lv[i],X[i,1],X[i,2],e,m[i]))
print("longueur vitre_porte",co.longueur_mm if not callable(co.longueur_mm) else co.longueur_mm())
for a in range(560,1240,40): i=np.argmin(abs(lv-a)); print("l %d : y %.1f a %.1f, contour a %.1f mm de vitre_porte"%(a,X[i,1],X[i,2],dv[i]))
