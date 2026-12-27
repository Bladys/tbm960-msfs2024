# reprise de l'arc de la glissiere externe : bords releves le long de rayons, cercle au moindres carres, trous
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares
P="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_photos/bas_N101NX/rail_externe_RH_T700A5755054001_2150904.jpg"
g=np.asarray(Image.open(P).convert('RGB'),float); L=gaussian_filter(g.mean(-1),1.0)
# le chant de la fente est gris sombre et le tapis noir/gris : on cherche la limite peinture creme -> chant sombre au dessus du bord inferieur, etc.
C0=np.array([752.1,1078.5])
def profil(a,r0,r1):
    t=np.radians(a); r=np.arange(r0,r1,.5); x=C0[0]+r*np.sin(t); y=C0[1]-r*np.cos(t)
    return r,map_coordinates(L,[y,x],order=1)
for a in range(-18,36,6):
    r,p=profil(a,640,830); d=np.gradient(p); 
    i=np.argsort(-abs(d))[:40]; s=[]
    for j in i:
        if all(abs(r[j]-q[0])>6 for q in s): s.append((r[j],round(d[j],1)))
    print(a,[ (float(q[0]),float(q[1])) for q in sorted(s[:7])])
