import sys; sys.dont_write_bytecode = True
SF = sys.argv[1]; import os; sys.path.insert(0, os.path.dirname(SF)); sys.path.insert(0, SF)
import numpy as np, articulation_fus as AF
A = lambda M, p: np.round((M @ np.array([*p, 1.0]))[:3], 2).tolist(); D = lambda M, d: np.round(M[:3, :3] @ np.array(d, float), 2).tolist()
for t in (.5, 1):
    M = AF.etat(soute=t, gpu=t, issue=t, pilote=t, cabine=t)
    print("soute", t, "charniere", A(M["PORTE_SOUTE"], (22, 7.4, -84)), "milieu", A(M["PORTE_SOUTE"], (24.5, -3, -84)), "bas", A(M["PORTE_SOUTE"], (25.6, -13.8, -83.5)), "dedans vers", D(M["PORTE_SOUTE"], (-1, 0, 0)))
    print("gpu", t, "milieu", A(M["GPU_TRAPPE"], (18.5, -20.6, -69.3)), "bas", A(M["GPU_TRAPPE"], (16.5, -23, -69.3)), "haut", A(M["GPU_TRAPPE"], (20.0, -18.2, -69.3)), "dedans vers", D(M["GPU_TRAPPE"], (-.8, .6, 0)))
    print("issue", t, "milieu", A(M["ISSUE"], (-22, 17, -182.9)), "haut", A(M["ISSUE"], (-17, 29, -182.9)), "bas", A(M["ISSUE"], (-24.6, 6.4, -182.9)), "dedans vers", D(M["ISSUE"], (1, 0, 0)))
    print("mp haut", t, A(M["MP_HAUT"], (21, -8, -121.2)), "bas", A(M["MP_BAS"], (21, -5, -121.2)))
