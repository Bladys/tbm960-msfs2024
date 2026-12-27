# regle la tension des arrondis et la place des quatre mots par comparaison avec la planche (essai, hors livraison)
import sys, numpy as np
sys.path.insert(0, sys.argv[2]); from PIL import Image
import dessins_gb23_marquages as D
x0, y0, x1, y1 = D.LOGO_CADRE; J, B = np.array([255, 206, 2.0]), np.array([21, 47, 100.0]); k = 2
a = Image.open(sys.argv[1]).convert("RGB").crop(tuple(int(v) for v in D.LOGO_CADRE)); a = np.asarray(a.resize((a.width * k, a.height * k), Image.LANCZOS), np.float32); ma = np.clip(((a - J) @ (B - J)) / ((B - J) @ (B - J)), 0, 1)
def rend(f, cadre):
    u0, v0, u1, v1 = cadre; t = D.Toile(u1 - u0, v1 - v0, 25.4 * k, o=(u0, v0)); f(t); m = np.asarray(t.image().convert("RGBA"), np.float32)[..., 3] / 255; z = ma[round((v0 - y0) * k):round((v0 - y0) * k) + m.shape[0], round((u0 - x0) * k):round((u0 - x0) * k) + m.shape[1]]; return np.abs(z - m[:z.shape[0], :z.shape[1]]).mean()
for c in np.arange(.60, .86, .02): D.K_G = c; print("K_G %.2f  %.5f" % (c, rend(lambda t: t.forme(D.grand_g(), D.BLEU), (1280, 181, 1792, 545))), end=" | ")
print()
def m(t): F, C = D.mot(); t.forme(F, D.BLEU, C)
for c in np.arange(.60, .86, .02): D.K_L = c; print("K_L %.2f  %.5f" % (c, rend(m, (1118, 610, 1954, 735))), end=" | ")
print()
for a0, b0, mot in ((1162.0, 1335.0, "AIRCRAFT"), (1356.3, 1504.5, "GROUND"), (1526.0, 1689.0, "SUPPORT"), (1710.5, 1910.0, "EQUIPMENT")):
    best = None
    for y in (793.8, 794.2, 794.6, 795.0):
        for h in (29.8, 30.3, 30.8, 31.3):
            for p in np.arange(-3, 3.1, 1.0):
                for q in np.arange(-3, 3.1, 1.0):
                    for e in (0.0,):
                        v = rend(lambda t: t.cale(a0 + p, b0 + q, y, mot, h, D.BLEU, fonte="ARIALNB.TTF", espace=e), (a0 - 9, 772, b0 + 9, 816)); best = min(best or (9,), (v, y, h, a0 + p, b0 + q, e))
    print(mot, best, flush=True)
