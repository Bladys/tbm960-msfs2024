# -*- coding: utf-8 -*-
"""apercu.py : voit les noeuds du siege (cuir et quincaillerie) sans Blender. python apercu.py vue1 [vue2...] ; images dans travail/ap_*.jpg"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import sans_blender
import numpy as np, importlib.util, time
from noyau import vue, u
import construire as K, matieres as MA
from PIL import Image
T = K.T
VUES = dict(masque=((-420, 640, -80), (168, 690, -340), 2.6), masque2=((-250, 560, 60), (150, 690, -340), 2.8), rail=((-500, 300, 1300), (0, -300, 0), 2.6), avant=((420, 560, 1250), (0, 60, 60), 2.5), arriere=((-300, 560, -1150), (0, 60, -100), 2.5), allee=((-1300, 260, 260), (0, 10, 60), 2.4), dehors=((1300, 260, 260), (0, 10, 60), 2.4), bas=((-700, -120, 900), (0, -260, 200), 3.0), dessous=((-500, -900, 700), (0, -250, 100), 3.0), boucle=((-120, 260, 420), (0, -90, 90), 3.6), haut=((0, 1300, 300), (0, -100, 120), 2.8))


def lots(N):
    D = {}
    for n in N:
        for l in n.lots:
            for f, no, m in zip(l["f"], l["n"], l["m"]):
                c = MA.F[m][0] if m in MA.F else (200, 0, 200); d = D.setdefault(tuple(c), [[], []])
                for k in range(1, len(f) - 1): d[0].append([l["v"][f[0]], l["v"][f[k]], l["v"][f[k + 1]]]); d[1].append([no[0], no[k], no[k + 1]])
    O = []
    for c, (P, N_) in D.items(): P = np.array(P, float); O.append((P.reshape(-1, 3), np.arange(len(P) * 3).reshape(-1, 3), np.array(N_, float), c))
    return O


def planche(N, vues, f, L=760, H=900, **k):
    X = lots(N); I = [vue(X, *VUES[v][:2] if isinstance(v, str) else v[:2], f=(VUES[v] if isinstance(v, str) else v)[2], L=L, H=H, **k) for v in vues]; n = min(3, len(I)); W = Image.new("RGB", (L * n, H * ((len(I) + n - 1) // n)))
    for i, a in enumerate(I): W.paste(a, (L * (i % n), H * (i // n)))
    W.save(T + f, quality=90); print("ecrit", f, W.size)


if __name__ == "__main__":
    t = time.time(); K.finitions(); N = K.siege() + K.rails() + K.masques()
    for n in N: print("%-22s %5d triangles" % (n.nom, K.tris(n)))
    print("un siege", sum(K.tris(n) for n in N), "%.1f s" % (time.time() - t)); a = sys.argv[1:] or ["avant", "arriere", "allee"]; planche(N, a, "ap_1.jpg"); print("%.1f s" % (time.time() - t))
