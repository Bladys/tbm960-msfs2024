"""camera d'une photo du bout d'aile, avec la surface commune : moindres carres sur le bord du boudin, les vis (a priori des faits), les joints, le bloc phare et le bloc nav (rigides)."""
import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, math, json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
import surface_aile as S, cotes_aile as G
np.set_printoptions(precision=2, suppress=True, linewidth=200)
MM=1/25.4
VISP=np.array([(24,5.6),(69,5.6),(113,5.6),(24,77.5),(69,77.5),(113,77.5)],float)          # x depuis la gauche de la face vue de devant, y depuis le haut (mm)
def phare_loc(P): P=np.asarray(P,float); return np.stack([(P[:,0]-68.5)*MM,(41.25-P[:,1])*MM,np.zeros(len(P))],1)      # repere du bloc : X vers la droite de l'image (vu de devant = vers le bout d'aile a gauche), Y haut, Z sortant
NAVP=dict(vh=(.63,.485,.43),vb=(.63,-.485,.43),onglet=(3.78,0,1.62),t1h=(1.90,.324,1.90),t4h=(2.94,.324,1.90),t1=(1.90,0,1.90),t4=(2.94,0,1.90),t1b=(1.90,-.324,1.90),t4b=(2.94,-.324,1.90))
th=math.atan2(1.85-.21,.44)
def inc(s,z): return (1.0+s*math.cos(th)-.06*math.sin(th), z, .21+s*math.sin(th)+.06*math.cos(th))
NAVP.update(p1h=inc(.20,.648),p1b=inc(.20,-.648),s1h=inc(.735,.648),s1b=inc(.735,-.648),s3h=inc(1.495,.324),s3b=inc(1.495,-.324))
def proj(c,X,W): 
    R=Ro.from_rotvec(c[:3]).as_matrix(); q=(X-c[3:6])@R.T; f=math.exp(c[6]); return np.stack([W[0]/2+f*q[:,0]/q[:,2], W[1]/2+f*q[:,1]/q[:,2]],1)       # camera : x droite, y bas, z devant
def regarde(C,cible,roulis=0):
    z=np.asarray(cible,float)-C; z/=np.linalg.norm(z); x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(z,x); return Ro.from_matrix(np.stack([x,y,z])).as_rotvec()
