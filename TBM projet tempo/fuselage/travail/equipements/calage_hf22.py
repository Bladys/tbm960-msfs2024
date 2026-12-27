"""Calage de F-HAHF vu de droite (TBM 960, cn 1409) sur les ouvertures connues de la peau."""
from calage import *
P = []; nom = []; w = []
def p(X, u, n, k=1.0): P.append((np.asarray(X, float).reshape(3), u)); nom.append(n); w.append(k)
v1 = lambda x, y: (2640 + x / 1.95, 1690 + y / 1.95); v2 = lambda x, y: (3900 + x / 2.2, 1830 + y / 2.2); v3 = lambda x, y: (1960 + x / 2.6, 1690 + y / 2.6)
for n, (rx, ry), (fx, fy), (tx, ty), (bx, by), da in (("R4", (64, 290), (221, 280), (165, 167), (125, 410), 0), ("R3", (421, 270), (595, 265), (540, 142), (490, 394), .4), ("R2", (812, 245), (999, 240), (940, 114), (890, 376), 0), ("R1", (1228, 215), (1429, 210), (1365, 82), (1310, 352), 0)):
    a, y = F._HD[n]; a += da; p(flanc(a - 5.35, y), v1(rx, ry), n + " ar"); p(flanc(a + 5.35, y), v1(fx, fy), n + " av"); p(flanc(a, y + 6.25), v1(tx, ty), n + " haut"); p(flanc(a, y - 6.35), v1(bx, by), n + " bas")
q = F._PAN["issue"][2]; p(flanc(*q[3]), v1(1060, 504), "issue av bas", .6); p(flanc(*q[2]), v1(741, 517), "issue ar bas", .6)
q = F._PAN["panneau_droit"][2]
for k, u, n in ((0, (599.9, 253), "pan av haut"), (1, (184.5, 264), "pan ar haut"), (2, (226.2, 782), "pan ar bas"), (3, (618.7, 780), "pan av bas")): p(flanc(*q[k]), v2(*u), n)
p((-25.61, 3.63, -74.34), v2(639, 345), "jaune av"); p((-14.81, 7.39, -312.10), v3(637, 704), "statique"); p(flanc(-303.1, 18.7), v3(768, 440), "tri av"); p(flanc(-305.9, 18.7), v3(728, 440), "tri ar"); p(flanc(-304.6, 16.8), v3(743, 485), "tri bas")
if __name__ == "__main__":
    try:
        from PIL import ExifTags; ex = Image.open(R0 + "pointage/photos/fhahf22.jpg")._getexif() or {}; print({ExifTags.TAGS.get(k, k): v for k, v in ex.items() if ExifTags.TAGS.get(k, k) in ("FocalLength", "Model", "LensModel", "FocalLengthIn35mmFilm")})
    except Exception as e: print("exif", e)
    best = None
    for d in ((-386, 6, 26), (-600, 5, 0), (-300, 5, 60), (-800, 10, 60)):
        for f0 in (4500, 7000, 11000):
            try: c, e = cale(P, 6000, 4000, f0, d, (-20, 0, -170), poids=w)
            except Exception as ex: continue
            r = np.sqrt((e ** 2).sum(1).mean()); best = (r, c, e) if best is None or r < best[0] else best
    r, c, e = best; print("f %.0f pos %s k1 %.4f eqm %.2f px" % (c["f"], np.round(c["pos"], 1), c["k1"], r))
    for n, d in zip(nom, e): print("%-14s %6.1f %6.1f" % (n, *d))
    json.dump(c, open("cam_hf22.json", "w"))
