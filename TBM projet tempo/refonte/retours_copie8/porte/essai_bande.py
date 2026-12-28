import sys; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import numpy as np, pieces6_porte as M
m,D=M.plaque(); T=m.V; print(m.V.shape,len(m.F),T.min(0).round(2),T.max(0).round(2)); [print(d["nom"],np.round(d["o"],2),np.round(d["n"],2),np.round(d["x"],2)) for d in D]
np.savez("refonte/retours_copie8/porte/bande.npz",V=m.V,N=m.N,F=m.F,T=m.T.astype(str))
