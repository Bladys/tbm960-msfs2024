"""rapport d'aires disque / section (invariant affine) sur la photo produit, puis redressement affine sur un triangle equilateral."""
import numpy as np
from scipy.optimize import least_squares
def aire(P): P=np.array(P,float); x,y=P.T; return abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))/2
def droite(P): P=np.array(P,float); c=P.mean(0); u=np.linalg.svd(P-c)[2][0]; n=np.array([-u[1],u[0]]); return n,n@c
def inter(a,b): return np.linalg.solve(np.array([a[0],b[0]]),np.array([a[1],b[1]]))
def ell(P):
    P=np.array(P,float)
    def f(v): x,y,a,b,t=v; c,s=np.cos(t),np.sin(t); u=(P[:,0]-x)*c+(P[:,1]-y)*s; w=-(P[:,0]-x)*s+(P[:,1]-y)*c; return (np.hypot(u/a,w/b)-1)*(a+b)/2
    r=least_squares(f,[*P.mean(0),24,17,2.0]); return r.x,np.sqrt(np.mean(r.fun**2))
# bloc de droite de la photo produit (px du 458 x 458)
face=[(404,203),(409,199.2),(416,199.2),(418,206),(421,215),(424,227),(427,238),(431,249),(434.5,261),(433,266),(430,270),(420,275),(410,280),(398,286),(385,293),(370,300),(362,303),(357,304),(355,301),(357,295),(362,285),(368,273),(373,263),(384,241),(388,234),(392,226),(397,216),(400,208)]
disque=[(402,239.5),(413,238.3),(419,243),(421,251),(419.5,259),(416,266),(411,273),(404,279),(396,282.5),(388,280.5),(384,274.5),(383,266),(385,258),(390,249),(396,243)]
e,res=ell(disque); Ad=np.pi*abs(e[2]*e[3]); As=aire(face); print("ellipse",e.round(2),"res",res.round(2),"aire disque/section",round(Ad/As,4))
av=droite([(357,295),(362,285),(368,273),(373,263),(384,241),(388,234),(392,226),(397,216),(400,208)]); ar=droite([(418,206),(421,215),(424,227),(427,238),(431,249),(433.5,258)]); ba=droite([(430,270),(420,275),(410,280),(398,286),(385,293),(370,300),(362,303)])
A,B,Cc=inter(av,ar),inter(av,ba),inter(ar,ba); print("sommets vifs",A.round(1),B.round(1),Cc.round(1))
S=1.0; T=np.array([[.5,np.sqrt(3)/2],[0,0],[1,0]]); M=np.linalg.solve(np.c_[np.array([A,B,Cc]),np.ones(3)],T); f=lambda P:np.c_[np.array(P,float),np.ones(len(P))]@M
t=np.linspace(0,2*np.pi,73); c,s=np.cos(e[4]),np.sin(e[4]); E=np.c_[e[0]+e[2]*np.cos(t)*c-e[3]*np.sin(t)*s,e[1]+e[2]*np.cos(t)*s+e[3]*np.sin(t)*c]; G=f(E); g=G[:-1].mean(0); r=np.hypot(*(G-g).T); print("disque redresse : centre (%.3f,%.3f) S, diametre %.3f a %.3f S"%(*g,2*r.min(),2*r.max()))
F=f(face); print("section redressee : largeur %.3f S, hauteur %.3f S"%(np.ptp(F[:,0]),np.ptp(F[:,1])))
print("--- redressement par le disque (ellipse -> cercle), vue affine")
def red(e,P):
    P=np.array(P,float)-e[:2]; c,s=np.cos(e[4]),np.sin(e[4]); u=(P[:,0]*c+P[:,1]*s)/abs(e[2]); w=(-P[:,0]*s+P[:,1]*c)/abs(e[3]); return np.c_[u,w]/2   # unite = diametre du disque
F=red(e,face); V3=red(e,[A,B,Cc]); a,b,c3=V3
L=lambda p,q:np.hypot(*(p-q)); print("cotes vifs /disque : avant %.2f  base %.2f  arriere %.2f"%(L(a,b),L(b,c3),L(a,c3)))
ub=(c3-b)/L(b,c3); nb=np.array([-ub[1],ub[0]]); 
if (a-b)@nb<0: nb=-nb
X=np.c_[(F-b)@ub,(F-b)@nb]; print("section /disque : largeur %.2f hauteur %.2f ; centre du disque a %.2f de la base, %.2f du sommet vif de gauche (base %.2f)"%(np.ptp(X[:,0]),np.ptp(X[:,1]),(-b)@nb,(-b)@ub,L(b,c3)))
for d in (58,60,64): print("  si disque = %d mm : base arrondie %.0f, hauteur %.0f, cote vif %.0f mm"%(d,np.ptp(X[:,0])*d,np.ptp(X[:,1])*d,L(b,c3)*d))
