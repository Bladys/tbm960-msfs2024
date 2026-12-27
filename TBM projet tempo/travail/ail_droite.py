import numpy as np, runpy
from scipy.optimize import least_squares, brentq
m=runpy.run_path(r"H:\TBM 980\TBM 960\TBM projet tempo\travail\ail_angles.py",run_name="x")
at,arm,proj,ray,C=m["at"],m["arm"],m["proj"],m["ray"],m["C"]
# lignes observees a droite (x : avant, arriere)
obs={4640:(1962.7,1967.2),4830:(1937.7,1941.3),4900:(1928.3,1932.0),4930:(1924.6,1928.0)}
def lin(Y,a_int,a_ext,y_int=3.776,y_ext=4.989):
    return a_int+(Y-y_int)/(y_ext-y_int)*(a_ext-a_int)
print("== aile droite : hauteur des deux lignes sur les bras du plan")
for x,(v0,v1) in obs.items():
    # Y inconnu : iterer
    Y=4.4
    for _ in range(20):
        q0=at((x,v0),0,arm(lin(Y,-167.6,-165.5))); Y=q0[1]
    Y1=4.4
    for _ in range(20):
        q1=at((x,v1),0,arm(lin(Y1,-170.7,-168.6))); Y1=q1[1]
    print(f"x={x}: avant bras {q0[0]:.3f} Y {q0[1]:.3f} Z {q0[2]:.4f} | arriere bras {q1[0]:.3f} Y {q1[1]:.3f} Z {q1[2]:.4f} | pente {np.degrees(np.arctan2(q0[2]-q1[2],q1[0]-q0[0])):.1f} deg")
# reperes d'envergure sur l'aile droite (ligne arriere)
def Yarr(x,v):
    Y=4.4
    for _ in range(30): q=at((x,v),0,arm(lin(Y,-170.7,-168.6))); Y=q[1]
    return Y
for n,x,v in (("encoche int bord int",4603,1972),("encoche int bord ext",4620.5,1969.5),("ouverture ext bord int",4845.5,1939),("ouverture ext bord ext",4855,1938),("bout ext aerofrein",4941,1926.5),("pointe du logement",4956,1927.5)):
    print(f"D {n:26s} Y={Yarr(x,v):.3f}")
# aile gauche : reperes d'envergure de l'aerofrein leve (sur le bord avant, bras ~ bord avant du logement)
def Yav(x,v):
    Y=-4.4
    for _ in range(30): q=at((x,v),0,arm(lin(-Y,-167.6,-165.5))); Y=q[1]
    return Y
for n,x,v in (("bout ext",1057.5,1987),("griffe ext bord ext",1161.5,2000),("montant noir milieu",1171,2008),("griffe ext bord int",1182,2003),("tiret noir bord ext",1313,2009),("tiret noir bord int",1336,2011),
              ("ferrure int bord ext",1457.5,2020),("ferrure int bord int",1475,2021),("tambour bord int",1486,2036),("point noir",1499,2039),("bout int",1585.5,2028)):
    print(f"G {n:26s} Y={Yav(x,v):.3f}")
# bande fixe de l'aileron droit : positions le long du bord de fuite
A=at((5081.5,1993.5),1,5.10); B=at((5407.5,1938.5),1,6.07)
def ysur(x):
    f=lambda t:proj(A+t*(B-A))[0,0]-x
    t=brentq(f,-.5,1.5); return (A+t*(B-A))[1]
for n,x in (("bande base int",5219),("bande base ext",5285),("bande bout int",5227),("bande bout ext",5291),("meche statique",5315.6)):
    print(f"D {n:26s} Y={ysur(x):.3f}")
A2=at((962,2008),1,-5.10); B2=at((513,1969),1,-6.07)
def ysur2(x):
    f=lambda t:proj(A2+t*(B2-A2))[0,0]-x
    t=brentq(f,-.5,1.5); return (A2+t*(B2-A2))[1]
for n,x in (("meche statique",655.9),("decoupe bord ext",922),("decoupe bord int",950),("point noir",961)):
    print(f"G aileron {n:18s} Y={ysur2(x):.3f}")
