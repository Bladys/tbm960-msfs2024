import sys; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
import numpy as np, pieces6_mecanisme as M
for k in M.S_PENE: V=np.asarray(M.logis(M.TR_,k).V); print(k,len(V),V.min(0).round(2),V.max(0).round(2))
