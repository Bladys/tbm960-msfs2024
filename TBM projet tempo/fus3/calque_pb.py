import sys, importlib.util, numpy as np
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
src=sys.argv[1]; coul=sys.argv[2]; sortie=sys.argv[3]
sys.path[:0]=[src]
import surface_fuselage as S, cotes_fuselage as F
t=np.linspace(-1.29,1.29,241); seam=S.point(t,S.a_couture(t)); k,C=F.contour("pare_brise_g"); g=k.point(np.r_[C,C[:1]]); k,C=F.contour("pare_brise_d"); d=k.point(np.r_[C,C[:1]]); k,C=F.contour("vitre_droite"); vd=k.point(np.r_[C,C[:1]]); k,C=F.contour("pilote"); pi=k.point(np.r_[C,C[:1]])
a=np.arange(-74,-150,-1.0); ve=S.ventre(np.full(len(a),1e-3),a)
np.savez(sortie,seam=seam,g=g,d=d,vd=vd,pi=pi,ve=ve); print(sortie,len(C))
