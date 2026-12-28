import sys, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
import pieces6_prise as PR
for c in (1,-1):
    S=PR.Creux(c); S.rangs(np.arange(-40,160,1.)); d,t=S.tab; print("cote",c); print(np.c_[d,t.T][::2].round(1))
