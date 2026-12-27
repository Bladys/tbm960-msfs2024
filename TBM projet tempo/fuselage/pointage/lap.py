import sys, numpy as np
sys.path[:0]=[".","../src"]
from calque import proj, calque
import surface_fuselage as S
L=lambda P,c=1: S.flanc(np.array([p[1] for p in P],float), np.array([p[0] for p in P],float), c)
lap=[(-76.9,-15.0),(-112.9,-15.96),(-275.6,-1.96),(-284.4,-.85),(-306,3.18),(-341.4,9.88),(-360.4,13.49)]
def cadre(ph,X,m=.05):
    p=proj(ph,X); x0,y0=p.min(0); x1,y1=p.max(0); return (int(x0),int(y0),int(x1-x0),int(y1-y0))
for ph,(a0,a1,y0,y1),g in (("usine",(-236,-300,-26,12),1.5),("fhahf554",(-236,-300,-24,12),2.2),("n330kt",(-236,-300,-24,12),2.2)):
    c=L([(a0,y1),(a1,y1),(a1,min(0,y0+14)),(a0,-15)]); W=cadre(ph,c)
    grille=[(L([(a,y) for y in np.arange(-14 if a>-262 else -6,12,2.)]),"#00ffff") for a in range(-240,-300,-10)]
    calque(ph,[(L([(-275.6,-1.96),(-284.4,-.85),(-295,1.1)]),"#ff00ff")]+grille[:0],W,"vues/lap_%s.jpg"%ph,taille=1500,gamma=g)
