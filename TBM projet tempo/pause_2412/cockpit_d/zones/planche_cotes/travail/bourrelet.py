# bourrelet.py : axe et rayon du bourrelet de casquette pres de la colonne gauche, a plusieurs hauteurs : cercle tangent aux rayons des quatre photos calees
import sys; sys.path.insert(0,".")
import ortho as O, numpy as np
from lobe import inv
from scipy.optimize import least_squares
o,U,V,N=O.repere("colonne"); C={k:inv(O.C[k][:3]) for k in "EVDA"}
# bords releves sur le plan de la colonne (u a chaque v) : exterieur (cote paroi) et interieur (cote planche)
B={"E":dict(ext=[(-573.5,-45),(-571.5,-25),(-569.5,-10),(-568,0),(-563,20),(-552,40)],int=[(-561,-34),(-556,-20),(-549.5,0),(-543,20),(-537,40)]),
   "V":dict(ext=[(-567,-45),(-563,-20),(-558.5,0),(-549,20),(-538,31)],int=[(-551,-44),(-547,-20),(-541,0),(-536,20)]),
   "D":dict(ext=[(-591.5,-48),(-599,-35),(-602,-20),(-606,0),(-609,20),(-613,40)]),
   "A":dict(ext=[(-590,-48),(-597,-40),(-600,-20),(-602,0),(-606,10)],int=[(-577,-47),(-574,-20),(-572,0),(-570,10)])}
def coupe(k,q,y):
    """Point ou les rayons de la photo k par la courbe q percent le plan horizontal y : ligne (x, a) pour plusieurs distances ; ici : droite de vue horizontale au point de la courbe dont le rayon passe a la hauteur y pres du bourrelet (n = 25 mm)."""
    q=np.array(q,float); P=O.H_de("colonne",q[:,0],q[:,1],25.0); return q,P
def droites(y):
    L=[]
    for k in B:
        for bord,q in B[k].items():
            q=np.array(q,float); vv=np.linspace(q[:,1].min(),q[:,1].max(),200); i=np.argsort(q[:,1]); uu=np.interp(vv,q[i,1],q[i,0]); P=O.H_de("colonne",uu,vv,0.0); c=C[k]; t=(-114.2-c[2])/(P[:,2]-c[2]); X=c+t[:,None]*(P-c); j=np.argmin(abs(X[:,1]-y))
            if abs(X[j,1]-y)<.12: d=(P[j]-c)[[0,2]]; d/=np.linalg.norm(d); L.append((k,bord,c[[0,2]],d))
    return L
for y in (11.9,12.4,12.9,13.4,14.0,14.5):
    L=droites(y)
    if len(L)<4: print(y,"trop peu",len(L)); continue
    def f(p):
        r=[]
        for k,b,c,d in L: w=p[:2]-c; s=(d[0]*w[1]-d[1]*w[0]); r.append(s*S[(k,b)]-p[2])
        return r
    S={}
    for k,b,c,d in L: w=np.array([22.4,-114.6])-c; S[(k,b)]=0
    # signe : l'exterieur est du cote x grand ; le centre est donc a droite ou a gauche du rayon selon la photo
    for k,b,c,d in L: n=np.array([-d[1],d[0]]); s=np.sign(n[0]) or 1; S[(k,b)]=(-s if b=="ext" else s)
    r=least_squares(f,[22.4,-114.6,.5]); print("y %.1f"%y,"centre x %.2f a %.2f rayon %.2f po"%tuple(r.x),"ecarts mm",{(k+"_"+b):round(float(e*25.4),1) for (k,b,_,_),e in zip(L,r.fun)})
