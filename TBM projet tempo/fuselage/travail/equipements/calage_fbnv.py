"""Calage de D-FBNV (TBM 940, vu de dessous a droite)."""
from calage import *
P = []; nom = []; w = []
def p(X, u, n, k=1.0): P.append((np.asarray(X, float).reshape(3), u)); nom.append(n); w.append(k)
v1 = lambda x, y: (930 + x / 1.8, 1040 + y / 1.8); v2 = lambda x, y: (2640 + x / 3, 1290 + y / 3)
p((-14.81, 7.39, -312.10), v1(144, 299), "statique"); p(flanc(-303.1, 18.7), v1(301, 153), "tri av"); p(flanc(-305.9, 18.7), v1(268, 150), "tri ar"); p(flanc(-304.6, 16.8), v1(282, 173), "tri bas")
a, y = F._HD["R4"]; p(flanc(a - 5.35, y), v1(1268, 235), "R4 ar"); p(flanc(a + 5.35, y), v1(1427, 230), "R4 av"); p(flanc(a, y + 6.25), v1(1358, 153), "R4 haut"); p(flanc(a, y - 6.35), v1(1335, 319), "R4 bas")
a, y = F._HD["R3"]; a += .4; p(flanc(a - 5.35, y), v1(1630, 265), "R3 ar"); p(flanc(a, y + 6.25), v1(1720, 185), "R3 haut"); p(flanc(a, y - 6.35), v1(1700, 350), "R3 bas")
q = F._PAN["panneau_droit"][2]
for k, u, n, kk in ((0, (932, 358), "pan av haut", 1), (1, (525, 317.5), "pan ar haut", 1), (2, (467, 795), "pan ar bas", .5), (3, (876, 818), "pan av bas", .5)): p(flanc(*q[k]), v2(*u), n, kk)
if __name__ == "__main__":
    from PIL import ExifTags; ex = Image.open(R0 + "recherche/antennes/img/z_dfbnv1.jpg")._getexif() or {}; print({ExifTags.TAGS.get(k, k): v for k, v in ex.items() if ExifTags.TAGS.get(k, k) in ("FocalLength", "Model", "LensModel", "FocalLengthIn35mmFilm", "ExifImageWidth")})
    # un point de F-HAHF reporte : deux attaches claires du capot bas
    c22 = json.load(open("cam_hf22.json")); CAM["hf22"] = c22
    for u22, ub, n in (((3900 + 682 / 2.2, 1830 + 684 / 2.2), v2(948, 751), "attache 1"), ((3900 + 721 / 2.2, 1830 + 925 / 2.2), v2(926, 992), "attache 2")):
        O, D = rayon("hf22", u22); X = sur_peau(O, D); print(n, X.round(2)); p(X, ub, n, .6)
    best = None; R = []
    for d in ((-1500, -900, -150), (-2500, -1200, 0), (-1000, -500, -100), (-2500, -800, -500), (-1800, -1500, 200), (-4000, -2000, 0)):
        for f0 in (8000, 14000, 24000):
            try: c, e = cale(P, 4032, 2688, f0, d, (-20, 0, -190), poids=w)
            except Exception as ex: continue
            r = np.sqrt((e ** 2).sum(1).mean()); R.append((round(r, 2), round(c["f"]), np.round(c["pos"]).tolist())); best = (r, c, e) if best is None or r < best[0] else best
    print(sorted(R)[:6]); r, c, e = best; print("f %.0f pos %s k1 %.4f eqm %.2f px" % (c["f"], np.round(c["pos"], 1), c["k1"], r))
    for n, d in zip(nom, e): print("%-14s %6.1f %6.1f" % (n, *d))
    json.dump(c, open("cam_fbnv.json", "w"))
