import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import essai_formes as E, sangles as G
from noyau import *
from mailles import Noeud
print("boucle", G.BOUCLE, G.BOUCLE_N)
n = Noeud("sangles"); k = 0
for s, ts in G.toutes():
    P, B = s.panneaux(ts); print(s.nom, "longueur %.0f" % s.L, len(ts))
    for p in P: n.panneau(p, bavard=False)
    for b in B: n.bouchon(*b)
d = n.fini(); n.controle(); f = d["f"]; t = np.vstack([f[:, :3], f[f[:, 3] >= 0][:, [0, 2, 3]]]); nn = np.vstack([d["n"][:, :3], d["n"][f[:, 3] >= 0][:, [0, 2, 3]]])
L = E.L + [(d["v"], t, nn, (120, 122, 126))]
from PIL import Image
I = [vue(L, e, c, haut=(0, 1, 0) if k < 3 else (0, 0, 1), f=ff, L=700, H=760) for k, (e, c, ff) in enumerate((((700, 700, 1100), (0, 60, 60), 2.6), ((250, 330, 600), (0, -70, 60), 3.2), ((1500, 100, 100), (0, 60, 30), 2.6), ((0, 1400, 130), (0, -100, 129), 3.6)))]; w = Image.new("RGB", (1400, 1520), "white")
for i, im in enumerate(I): w.paste(im, (700 * (i % 2), 760 * (i // 2)))
w.save(E.O + "sangles1.jpg", quality=92)
