"""Calage de N4MD (TBM 960, cn 1469) vu de droite."""
from calage import *
P = []; nom = []; w = []
def p(X, u, n, k=1.0): P.append((np.asarray(X, float).reshape(3), u)); nom.append(n); w.append(k)
v1 = lambda x, y: (2420 + x / 1.62, 1840 + y / 1.62); v2 = lambda x, y: (3640 + x / 2.2, 1960 + y / 2.2); v3 = lambda x, y: (1760 + x / 2.7, 1860 + y / 2.7)
for n, (rx, ry), (fx, fy), (tx, ty), (bx, by), da in (("R4", (82, 200), (208, 195), (165, 97), (130, 304), 0), ("R3", (376, 195), (517, 190), (465, 86), (425, 299), .4), ("R2", (696, 185), (843, 180), (790, 74), (750, 292), 0), ("R1", (1035, 170), (1190, 165), (1135, 59), (1095, 287), 0)):
    a, y = F._HD[n]; a += da; p(flanc(a - 5.35, y), v1(rx, ry), n + " ar"); p(flanc(a + 5.35, y), v1(fx, fy), n + " av"); p(flanc(a, y + 6.25), v1(tx, ty), n + " haut"); p(flanc(a, y - 6.35), v1(bx, by), n + " bas")
q = F._PAN["issue"][2]; p(flanc(*q[3]), v1(877, 410), "issue av bas", .6); p(flanc(*q[2]), v1(624, 415), "issue ar bas", .6)
q = F._PAN["panneau_droit"][2]
for k, u, n in ((0, (603.3, 349), "pan av haut"), (1, (211.5, 349), "pan ar haut"), (2, (234, 884), "pan ar bas"), (3, (619, 886), "pan av bas")): p(flanc(*q[k]), v2(*u), n)
p((-25.61, 3.63, -74.34), v2(643, 446), "jaune av"); p((-14.81, 7.39, -312.10), v3(660, 585), "statique", .4); p(flanc(-303.1, 18.7), v3(805, 301), "tri av"); p(flanc(-305.9, 18.7), v3(770, 301), "tri ar"); p(flanc(-304.6, 16.8), v3(785, 342), "tri bas")
if __name__ == "__main__":
    from PIL import ExifTags; ex = Image.open(R0 + "pointage/photos/n4md.jpg")._getexif() or {}; print({ExifTags.TAGS.get(k, k): v for k, v in ex.items() if ExifTags.TAGS.get(k, k) in ("FocalLength", "Model", "LensModel")})
    best = None
    for d in ((-386, 6, 26), (-600, 5, 0), (-300, 5, 60), (-400, 10, 100)):
        for f0 in (4500, 7000, 11000):
            try: c, e = cale(P, 6000, 4000, f0, d, (-20, 0, -170), poids=w)
            except Exception as ex: continue
            r = np.sqrt((e ** 2).sum(1).mean()); best = (r, c, e) if best is None or r < best[0] else best
    r, c, e = best; print("f %.0f pos %s k1 %.4f eqm %.2f px" % (c["f"], np.round(c["pos"], 1), c["k1"], r))
    for n, d in zip(nom, e): print("%-14s %6.1f %6.1f" % (n, *d))
    json.dump(c, open("cam_n4md.json", "w"))
