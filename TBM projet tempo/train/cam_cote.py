# Calage de la vue de cote de N960TL (ixo90b.jpg) sur les cotes connues du nez, puis mesure du train avant.
import sys,types,math,json
import numpy as np
from scipy.optimize import least_squares
sys.dont_write_bytecode=True
SRC="H:/TBM 980/TBM 960/source"; sys.path.insert(0,SRC)
import cotes as C, cotes_moteur as K
tip=[v for v in dir(C) if "CONE" in v]; print({v:getattr(C,v) for v in tip if not callable(getattr(C,v)) and np.size(getattr(C,v))<4})
A=-3.85
dem=lambda s:float(K.demi_largeur(s)); hau=lambda s:float(K.hauteur(s)); cre=lambda s:float(K.creux(s))
# lateral de la peau a la hauteur du bas des portes : pris dans la table des coupes (E1)
P5=lambda X,Y:(100+X/5,270+Y/5); P6=lambda X,Y:(380+X/6,290+Y/6); P13=lambda X,Y:(210+X/13,405+Y/13)
TIP=float(getattr(C,"A_CONE_AV",getattr(C,"A_POINTE",0)) or 0)
if not TIP: TIP=float(sys.argv[1])
Pn1=lambda X,Y:(95+X/12,335+Y/12); Pn2=lambda X,Y:(190+X/12,330+Y/12)
pts=[("pointe",(0,0,TIP),Pn1(125,463),.7),
("bord av capot flanc",(10.12,0,A-.25),Pn1(684,455),.7),
("levre, nez flanc",(9.85,-16.0,A-2.15),Pn1(706,800),.7),
("levre, joint flanc",(11.18,-15.9,A-4.25),Pn1(757,800),.7),
("joint av haut",(0,hau(32),A-32.0),Pn2(243,206),.7),
("joint av bas de porte",(20.25,-6.12,A-31.3),Pn2(208,640),.7),
("joint ar haut",(0,hau(69.5),A-69.5),Pn2(1122,125),.7),
("joint ar bas de porte",(25.62,-7.28,A-69.3),Pn2(1074,655),.7),
("dessous sous joint av",(0,-cre(31.6),A-31.6),Pn2(208,1018),1.5),
("roue droite centre",(-73.6,-45.4,None),P6(500,970),1.5),
("roue gauche sol",(76.3,-53.65,None),P6(375,1140),1.5),
("roue avant sol",(0,-53.65,None),P13(300,912),1.5)]
def rot(r):
    t=np.linalg.norm(r); 
    if t<1e-12: return np.eye(3)
    k=r/t; Kx=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(t)*Kx+(1-math.cos(t))*Kx@Kx
# base : on regarde vers -x (depuis la gauche de l'avion), nez (+a) a gauche de l'image
R0=np.array([[0,0,-1.0],[0,-1,0],[-1,0,0]])       # lignes : droite image, bas image, profondeur
def proj(p,q):
    f,cx,cy,cz=p[0]*1000,*p[1:4]; R=rot(np.array(p[4:7]))@R0; v=R@(np.asarray(q,float)-np.array([cx,cy,cz])); return np.array([500+f*v[0]/v[2],333.5+f*v[1]/v[2]])
def res(p,sig=True):
    out=[]
    for n,q,m,s in pts:
        q=list(q); 
        if q[2] is None: q[2]=p[7]-(114.76 if 'avant' not in n else 0)
        d=proj(p,q)-m; out+=list(d/s if sig else d)
    return np.array(out)
best=None
for f in (1.2,1.8,2.5,3.5):
    for D in (700,1000,1400):
        p0=[f,D,-6,-140,0,0,0,-46.3]; r=least_squares(res,p0,x_scale=[1,300,10,100,.1,.1,.1,3],loss="soft_l1",f_scale=.7)
        if best is None or r.cost<best.cost: best=r
p=best.x; print("focale %.0f px, camera x %.0f y %.1f a %.0f in ; rotation %s ; cout %.2f"%(p[0]*1000,p[1],p[2],p[3],np.round(np.degrees(p[4:7]),2),best.cost)); print("axe roue avant (contact) a = %.2f"%p[7])
d=res(p,False).reshape(-1,2)
for (n,*_),e in zip(pts,d): print("  %-24s %6.2f %6.2f px"%(n,*e))
J=best.jac; cov=np.linalg.pinv(J.T@J); print("ecart type a_axe %.2f in"%(math.sqrt(cov[7,7])*.5))
json.dump(list(p),open(sys.argv[2],"w"))
# lecture : point de l'image -> (y,a) dans un plan x = donne
def dans_plan(p,m,x):
    f,c=p[0]*1000,np.array(p[1:4]); R=rot(np.array(p[4:7]))@R0; d=R.T@np.array([(m[0]-500)/f,(m[1]-333.5)/f,1.0]); t=(x-c[0])/d[0]; return c+t*d
def v(n,m,x): q=dans_plan(p,m,x); print("  %-46s x %6.2f : y %7.2f  a %7.2f"%(n,x,q[1],q[2])); return q
print("mesures")
ax=v("bout de l'axe (face du demi-train)",P13(268,757),5.03)
for X,n in ((130,"pneu bord avant"),(470,"pneu bord arriere")): v(n,P13(X,752),0)
v("pneu haut",P13(300,585),0); v("pneu bas",P13(300,912),0)
t=v("bras : milieu en bas (300,690)",P13(300,690),4.5); u=v("bras : milieu en haut (338,560)",P13(338,560),4.0)
v("bras haut (345,535)",P13(345,535),3.3); v("piston, bas (372,500)",P13(372,500),0); v("piston, haut (395,455)",P13(395,455),0)
v("galet arriere (517,440)",P13(517,440),2.14); v("sommet du bras de galet (490,335)",P13(490,335),1.5)
v("genou du compas (210,432)",P13(210,432),-1.3); v("genou du compas (210,432)",P13(210,432),1.1)
for x in (6,8,10,12):
    v("porte G avant bas",P13(258,318),x); v("porte G avant haut",P13(258,165),x); v("porte G arriere bas",P13(1308,343),x); v("porte G arriere haut",P13(1308,185),x)
for x in (-6,-8,-10,-12):
    v("porte D arriere bas",P13(1345,340),x); v("porte D arriere haut",P13(1345,200),x)
