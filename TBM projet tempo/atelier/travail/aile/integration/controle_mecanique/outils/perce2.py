# comme perce.py, mais plusieurs vues libres d'un coup, image rouge des dos, et ce que le jeu montrerait à la place (première face avant derrière)
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import collections
A = sys.argv[sys.argv.index("--") + 1:]; COTE = A[1]; OUT = A[2]; LISTE = A[3]; os.makedirs(OUT, exist_ok=True)
P = lit(A[0], COTE, avion=os.path.join(chemin.DOSSIER, "references", "avion.blend")); L_ = {}
for l in open(LISTE, encoding="utf8"):
    l = l.strip()
    if l and not l.startswith("#"): c = [z.strip() for z in l.split("|")] + [""] * 6; L_.setdefault(c[4], []).append(c)
for et, vs in L_.items():
    pose(P, **K.lit(et)); T, I, L, V, F = reunit(P); N, AR = normales(V, F)
    for c in vs:
        nom = c[0]; ce, di = ([float(x) for x in c[k].split(",")] for k in (1, 2)); large = float(c[3]); W = int(c[5] or 480); foc = float(c[6]) * 36 / large if len(c) > 6 and c[6] else 85
        z = Vector(di).normalized(); x = Vector((0, 1, 0)).cross(z); x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0)); y = z.cross(x); C = Vector(ce) + z * large * foc / 36; H = int(W * .75); img = np.zeros((H, W, 3), np.uint8); dos = collections.Counter(); ou = {}; der = {}; ciel = 0; tot = 0
        for py in range(H):
            for px in range(W):
                u, w = (px + .5) / W - .5, (py + .5) / W - .375; d = (x * u * 36 / foc - y * w * 36 / foc - z).normalized(); h, nn, i, s = T.ray_cast(C, d)
                if h is None: img[py, px] = (150, 190, 230); continue
                f = abs(Vector(N[i]).dot(d)); g = int(60 + 180 * f)
                if P[I[i]]["os"] == "(avion)": img[py, px] = (g // 2, g // 2, g // 2); continue
                tot += 1
                if Vector(N[i]).dot(d) > 0:
                    n0 = P[I[i]]["nom"]; dos[n0] += 1; ou.setdefault(n0, []).append(tuple(h)); o = h + d * 1e-4; vu = None
                    for _ in range(12):
                        h2, n2, i2, s2 = T.ray_cast(o, d)
                        if h2 is None: break
                        if Vector(N[i2]).dot(d) < 0: vu = P[I[i2]]["nom"]; break
                        o = h2 + d * 1e-4
                    der.setdefault(n0, collections.Counter())[vu or "CIEL"] += 1; img[py, px] = (255, 0, 0) if vu else (255, 0, 255)
                else:
                    k = (I[i] * 7919) % 97; img[py, px] = (int(g * (.75 + .25 * ((k * 13) % 10) / 10)), int(g * (.75 + .25 * ((k * 7) % 10) / 10)), int(g * (.75 + .25 * ((k * 3) % 10) / 10)))
        np.save(os.path.join(OUT, nom + ".npy"), img)
        print("VUE %-14s etat %-22s %6d px, dos %d : %s" % (nom, et or "repos", tot, sum(dos.values()), " ; ".join("%s %d px, milieu %s, derriere %s" % (a, b, np.median(np.array(ou[a]), 0).round(2).tolist(), dict(der[a].most_common(3))) for a, b in dos.most_common(6))), flush=True)
