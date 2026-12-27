import numpy as np
from PIL import Image
import avion as A, rendu as R
L = A.complet(modules=("TBM960_AILE_GAUCHE",), garde=A.dehors); S = R.Scene(L, nom="zail"); K = R.cam((520, 16, -165), (246, 7.5, -143.5), .016); W, H = 900, 900; T = []
for d in ([R.SORTIE, R.TEX], [R.NOIR, R.TEX]): im, X = R.rendu(S, K, W, H, R.Tex(d), fond=(.95, .95, .95)); T.append(im)
Image.fromarray(np.concatenate(T, 1)).save(A.TRAVAIL + "/zoom_ail.png"); tri, u, v, dist = X[0]; r = (T[0][..., 0].astype(int) > 1.8 * T[0][..., 1]) & (T[0][..., 0] > 90); yy, xx = np.nonzero(r); import collections
c = collections.Counter((L.groupes[L.g[t]]["noeud"], L.groupes[L.g[t]]["mat"], L.groupes[L.g[t]]["alb"]) for t in tri[yy, xx] if t >= 0); print(c.most_common(8))
q = (xx < 330); t = tri[yy[q], xx[q]]; print("petits points :", collections.Counter((L.groupes[L.g[k]]["noeud"], L.groupes[L.g[k]]["mat"]) for k in t).most_common(5)); 
if q.any(): print(np.round(L.P[np.unique(t)][:4], 2), np.round(L.UV[np.unique(t)][:4] * 4096, 1))
S.ferme()
