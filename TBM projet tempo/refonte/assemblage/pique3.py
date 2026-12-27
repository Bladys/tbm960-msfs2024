import sys, os, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/exterieur/travail"); sys.argv = sys.argv[:1]
import rendu; from rendu import Scene, regarde, rend
from collections import Counter
P = T + "refonte/avion/projet/"; rendu.PROJET = P
S = Scene(["AILE_DROITE"], livree="RAYSTUDIO_N530VX", niveau=0, dossier=P + "model"); K = regarde((-5.6, .9, -5.4), (-5.55, -.05, -4.6), .4); L, H = 750, 500
a = np.asarray(rend(S, K, L, H)[0])[..., :3].astype(int); m = a.min(2) > 235; m[:140] = False; m[250:] = False; m[:, :225] = False; m[:, 350:] = False
I = S.lance(np.ones(len(S.P), bool), K, L, H)[0]; t = np.unique(I[m & (I >= 0)]); print("pixels", m.sum(), "triangles", len(t))
for k, n in Counter(S.M[t]).items():
    p = S.pieces[k]; q = t[S.M[t] == k]; print(p["noeud"], p["mat"], p["alb"], "ru", p["ru"], "me", p["me"], n); print("  uv", S.U[q].reshape(-1, 2).min(0).round(4), S.U[q].reshape(-1, 2).max(0).round(4)); print("  uv1", S.U[q][:3].round(4).tolist()); print("  pos", S.P[q][:2].round(3).tolist())
