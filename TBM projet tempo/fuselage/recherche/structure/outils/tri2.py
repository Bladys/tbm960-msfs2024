# triangulation : point droit vu sur 980_3, son symetrique gauche vu sur 960_01
import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import Cam
from cam2 import Cam2
from scipy.optimize import least_squares
f,C,R,cx,cy,m=pickle.load(open(sys.argv[1]+"/980.pkl","rb")); A=Cam(2*cx,2*cy,m); A.f,A.C,A.R=f,C,R
def charge2(n):
    d=pickle.load(open(sys.argv[1]+"/"+n,"rb")); c=Cam2(d["W"],d["H"],d["m"]); c.__dict__.update(d); return c
def tri(pd,pg,c,x0=(4,.4,1.2)):
    g=lambda q:np.concatenate([A.proj((q[0],-q[1],q[2]))-np.array(pd,float),(c.proj((q[0],q[1],q[2]))-np.array(pg,float))*.45])
    r=least_squares(g,x0); return r.x,np.abs(r.fun).max()
def tri1(pd,pg,c,y,x0=(4,1.2)):
    g=lambda q:np.concatenate([A.proj((q[0],-y,q[1]))-np.array(pd,float),(c.proj((q[0],y,q[1]))-np.array(pg,float))*.45])
    r=least_squares(g,x0); return np.array([r.x[0],y,r.x[1]]),np.abs(r.fun).max()
paires=[
("PB vitre : coin int. bas",(2515,1069.7),(2211,1799)),("PB vitre : coin int. haut",(2327,944),(2385.5,1650)),
("PB vitre : coin ext. haut",(2189.4,1027.3),(2572,1755)),("PB vitre : coin ext. bas",(2298.5,1163.6),(2497,1945)),
("PB vitre : bord bas milieu",(2424,1125),(2352,1880)),
("vitre lat. : coin haut AR",(2075.8,1033.3),(2655,1793)),("vitre lat. : coin haut AV",(2157.6,1037.9),(2626,1793)),("vitre lat. : coin bas AR",(2069.7,1151.5),(2645,1927)),("vitre lat. : pointe bas AV",(2242.4,1212.1),(2542,1995)),
("h1 centre",(1970,1084),(2716,1840)),("h2 centre",(1824,1076),(2795.5,1831)),("hp/h3? non",(0,0),(0,0))]
for nom in ("960b.pkl","960c.pkl"):
    c=charge2(nom); print("=====",nom)
    for n,a,b in paires:
        if a==(0,0): continue
        q,e=tri(a,b,c); print(f"{n:30s} bras {q[0]:.3f} y {q[1]:.3f} Z {q[2]:.3f}  ecart {e:.1f}px")
