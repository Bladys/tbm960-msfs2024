import sys, os, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/exterieur/travail"); sys.argv = sys.argv[:1]
import rendu; from rendu import Scene, regarde, rend; from PIL import Image
P = T + "refonte/avion/projet/"; rendu.PROJET = P
S = Scene(["AILE_DROITE"], livree="RAYSTUDIO_N530VX", niveau=0, dossier=P + "model"); L, H = 1200, 700
im, Q, Z = rend(S, regarde((-6.6, 2.0, -9.5), (-5.0, .1, -5.4), .35), L, H); a = np.asarray(im)[..., :3].astype(int); m = (a.min(2) > 200) & (Q >= 0); m[:900, :] &= True
t = np.unique(Q[m]); print("pixels blancs", m.sum(), "triangles", len(t))
from collections import Counter
print(Counter((S.pieces[k]["noeud"], str(S.pieces[k].get("nom", S.pieces[k].get("matiere", "")))) for k in S.M[t]).most_common(8)); print(list(S.pieces[0].keys()))
U = S.U[t].mean(1); print("uv", U[:12].round(4).tolist()); print("pos", S.P[t].mean(1)[:6].round(3).tolist()); np.save(T + "refonte/assemblage/blancs_tri.npy", t)
