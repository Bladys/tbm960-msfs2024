# ecrit les contours du module en (q, v) pour les calculs de camera (a lancer dans Blender)
import sys, json, os
a = sys.argv[sys.argv.index("--") + 1:]; sys.path[:0] = [a[0], a[1]]
import pieces_aile_saumon as M, numpy as np
json.dump(dict(FEN=np.asarray(M.FEN).tolist(), COUV=np.asarray(M.COUV).tolist(), VB=M.VIS_BORD, VG=M.VIS_GLACE), open(a[2], "w")); print("DUMP ok", len(M.FEN), len(M.COUV))
