import sys, os, json
ICI = os.path.dirname(os.path.abspath(__file__)); SF = os.path.join(os.path.dirname(os.path.dirname(ICI)), "avion", "src", "fuselage"); sys.path[:0] = [os.path.join(ICI, "v2"), ICI, SF]
import numpy as np
import pieces_fus_cabine_meubles as M
Y = np.arange(-15.6, 10.01, .4); A = np.arange(-246, -149.9, .5)
json.dump(dict(Y=Y.tolist(), A=A.tolist(), g=[[float(M.mur[1](y, a)) for a in A] for y in Y], d=[[-float(M.mur[-1](y, a)) for a in A] for y in Y]), open(sys.argv[-1], "w")); print("grille ecrite")
