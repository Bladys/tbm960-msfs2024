# aopa_980_1 : repere affine aile droite (points en pixels du recadrage aopa980_1_droite.jpg, x2.8333, origine 3150,1150)
import numpy as np
P1=np.array([915,948.]); P2=np.array([1172,943.]); P3=np.array([380,388.])
# P1 pied avant de la cloison, P2 pied arriere, P3 bord de fuite au joint du winglet
xa1=(145.1,-140.1); xa2=(145.1,-178.9); xa3=(239.5,-178.5)
A=np.array([[*xa1,1],[*xa2,1],[*xa3,1]]); U=np.array([P1,P2,P3])
M=np.linalg.solve(A,U)     # (x,a,1)->pixels
def inv(p):
    R=M[:2].T; return np.linalg.solve(R,np.array(p,float)-M[2])
for n,p in {"bouchon carburant":(492,578),"spoiler ext":(655,630),"encoche debut":(970,850),"encoche fin":(985,857),"fin du trait clair":(1015,878),
            "languette BA (plaque blanche)":(573,817),"decharge aileron":(512,470),"decharge volet":(815,670)}.items():
    x,a=inv(p); print(f"{n:32s} |x|={x:6.1f} in ({x*0.0254:5.3f} m)  a={a:7.1f}")
mm=np.linalg.norm(M[0])/25.4; print("echelle envergure px/mm",mm)
