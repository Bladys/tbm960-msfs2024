# bout.py : position dans H du bout du bourrelet de casquette et du bord de la garniture de paroi, par trois photos calees (E = eb656, V = 03a, D = dash)
import sys; sys.path.insert(0,".")
import ortho as O, numpy as np
from lobe import inv
from scipy.optimize import least_squares
o,U,V,N=O.repere("colonne"); C={k:inv(O.C[k][:3]) for k in "EVD"}
pt=lambda u,v:O.H_de("colonne",np.array([u],float),np.array([v],float),0.0)[0]
def croise(q):
    A=np.zeros((3,3)); b=np.zeros(3)
    for k,(u,v) in q.items(): c=C[k]; d=pt(u,v)-c; d/=np.linalg.norm(d); Pj=np.eye(3)-np.outer(d,d); A+=Pj; b+=Pj@c
    X=np.linalg.solve(A,b); e=[]
    for k,(u,v) in q.items(): c=C[k]; d=pt(u,v)-c; d/=np.linalg.norm(d); w=X-c; e.append(np.linalg.norm(w-d*(w@d))*25.4)
    return X,e
def plan(X): w=(X-o)*25.4; return np.array([w@U,w@V,w@N])
for n,q in (("coin bas exterieur",dict(E=(-573.5,-45),V=(-567,-45),D=(-591.5,-48))),("coin bas interieur",dict(E=(-561,-34),V=(-551,-44))),("coin exterieur E+D",dict(E=(-573.5,-45),D=(-591.5,-48))),("coin exterieur V+D",dict(V=(-567,-45),D=(-591.5,-48)))):
    X,e=croise(q); print(n,"x %.2f y %.2f a %.2f"%(-X[0] if X[0]<0 else X[0],X[1],X[2]),"| u v n",plan(X).round(1),"| ecarts mm",np.round(e,1))
# bord de la garniture : courbe x(y), a(y) telle que ses projections tombent sur les bords releves
B=dict(E=[(-574.2,-50),(-575.8,-62),(-577.0,-75)],V=[(-568.3,-52),(-569.8,-64),(-571.0,-74)],D=[(-592.3,-50),(-593.8,-62),(-594.8,-74)])
def proj(k,X): c=C[k]; d=X-c; s=((o-c)@N)/(d@N); Y=c+s*d; w=(Y-o)*25.4; return w@U,w@V
def res(p,det=False):
    r=[]
    for k in B:
        b=np.array(B[k]); y=np.linspace(9.5,13.0,29); P=np.array([proj(k,np.array([p[0]+p[1]*(t-11),t,p[2]+p[3]*(t-11)])) for t in y]); u=np.interp(b[:,1],P[:,1],P[:,0]); r+=list(u-b[:,0])
    return np.array(r+[p[3]*.5])
for a0 in (-113.0,-114.5):
    s=least_squares(res,[22.8,0,a0,0]); print("bord de garniture a y 11 : x %.2f a %.2f ; pentes %.3f %.3f"%(s.x[0],s.x[2],s.x[1],s.x[3]),"ecarts mm",res(s.x).round(1)[:-1],"n",plan(np.array([s.x[0],11,s.x[2]]))[2].round(1))
