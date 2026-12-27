"""local.py GROUPE [M=nom] x,y,a ... : point de H (avion ferme) -> repere du dessin deploye de la piece (escalier, rampe, marchepied)."""
import sys, numpy as np; sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1] + "/.."); sys.dont_write_bytecode = True
import mouvement_fus as K
g = sys.argv[2]; M = np.eye(4)
if sys.argv[3].startswith("M="): import re; M = np.asarray(getattr(K, sys.argv[3][2:], np.eye(4))); P = sys.argv[4:]
else: P = sys.argv[3:]
F = np.asarray(K.FERME[g]) if g in K.FERME else np.eye(4); I = np.linalg.inv(F @ M)
for p in P: q = np.r_[[float(v) for v in p.split(",")], 1]; print(p, "->", np.round((I @ q)[:3], 3))
