# axe_frein.py : inclinaison de l'axe du PARK BRAKE, lue sur les generatrices du cylindre (photo E), puis face avant du socle
import sys; sys.dont_write_bytecode=True; sys.path[:0]=[".","../src"]
import numpy as np, ortho as O
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares
from lobe import inv
ph=O.photo("E").astype(float).mean(2); P0=O.H_de("bas",np.array([-319.3]),np.array([-41.5]),0.0)[0]; c0=inv(O.C["E"][:3])
px=lambda V:O.proj(O.C["E"],O.Pinv(P0+np.c_[-np.atleast_2d(V)[:,0],np.atleast_2d(V)[:,1],-np.atleast_2d(V)[:,2]]/25.4))
cam=np.array([-(c0[0]-P0[0]),c0[1]-P0[1],-(c0[2]-P0[2])])*25.4; print("camera E dans le repere du bouton (mm)",cam.round(0))
def bord(X,Y0,Y1,signe):                                  # colonne X (px photo) : passage le plus raide entre Y0 et Y1 ; signe +1 : sombre -> clair vers le bas
    y=np.arange(Y0,Y1,.1); v=gaussian_filter(map_coordinates(ph,[y-.5,np.full_like(y,X-.5)],order=1),6); g=np.gradient(v)*signe; i=int(np.argmax(g)); return y[i],g[i]
C=lambda X,Y:(2125+X/7,2500+Y/7)
bas=[]; haut=[]
for X in range(800,1041,20): x,_=C(X,0); y,g=bord(x,2500+1000/7,2500+1110/7,1); bas.append((x,y,g))
for X in range(965,1101,12): x,_=C(X,0); y,g=bord(x,2500+215/7,2500+275/7,-1); haut.append((x,y,g))
bas=np.array(bas); haut=np.array(haut)
for n,a in (("bas",bas),("haut",haut)): p=np.polyfit(a[:,0],a[:,1],1); r=a[:,1]-np.polyval(p,a[:,0]); print(n,"pente image %.4f"%p[0],"ecarts px",r.round(2),"raideur",a[:,2].round(1)[:4])
def tangente(yA,tau,r,cote):                               # generatrice de silhouette du cylindre d'axe (0,yA,0)+t(0,sin,cos)
    a=np.array([0,np.sin(tau),np.cos(tau)]); o=np.array([0,yA,0]); d=cam-o; h=d-(d@a)*a; L=np.linalg.norm(h); h/=L; k=np.cross(a,h); th=np.arccos(r/L); N=[np.cos(th)*h+s*np.sin(th)*k for s in (1,-1)]; n=max(N,key=lambda v:v[1]*cote); return o+r*n,a
def ecart(yA,tau,r,cote,pts):
    q,a=tangente(yA,tau,r,cote); p=px(np.array([q+8*a,q+18*a])); d=p[1]-p[0]; n=np.array([-d[1],d[0]])/np.linalg.norm(d); return (pts[:,:2]-p[0])@n
f=lambda w:np.r_[ecart(w[0],w[1],w[2],-1,bas),ecart(w[0],w[1],w[2],1,haut)]
s=least_squares(f,[2,.05,9.75],loss="soft_l1"); print("cylindre : hauteur de l'axe a z'=0 %.2f mm, inclinaison %.2f deg, rayon %.2f ; ecart moyen %.2f px"%(s.x[0],np.degrees(s.x[1]),s.x[2],np.abs(f(s.x)).mean()))
for t in (0,2,3,4,5,6,7): g=least_squares(lambda w:f([w[0],np.radians(t),w[1]]),[2,9.75]); print("  inclinaison imposee %d : axe %.2f rayon %.2f ecart moyen %.2f px (%.2f mm)"%(t,*g.x,np.abs(g.fun).mean(),np.abs(g.fun).mean()/5.8))
