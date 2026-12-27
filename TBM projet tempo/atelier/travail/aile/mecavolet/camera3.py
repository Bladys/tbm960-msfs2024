"""vrai TBM 960 F-HAHF (EB237554, 3840 px) : camera calee sur les coins des carenages mobiles et sur les joints, puis contours releves ramenes en (s, h) mm dans le plan de quille de chaque rail"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, cotes_aile as G; from scipy.optimize import least_squares; from PIL import Image, ImageDraw; from scipy import ndimage as N
np.set_printoptions(suppress=True, precision=1, linewidth=200)
D = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/"; F = sys.argv[1] if len(sys.argv) > 1 else D + "maille.npz"; Z = np.load(F)
def H(k, P): return np.array([G.RAILS[k].pt(*q) for q in P]) * 25.4
def proj(p, X):
    az, el, ro, e, u, v, k = p; d = np.array([np.cos(el) * np.cos(az), np.sin(el), np.cos(el) * np.sin(az)]); r = np.array([np.sin(az), 0, -np.cos(az)]); up = np.cross(d, r); up = up if up[1] > 0 else -up
    Y = X - O; w = 1 / (1 - (Y @ d) * k * 1e-6); x = (Y @ r) * w; y = (Y @ up) * w; c, s = np.cos(ro), np.sin(ro); return np.stack([u + e * (c * x - s * y), v - e * (s * x + c * y)], 1)
TQ = dict(E=5.0, C=3.0, I=14.0)      # plan de quille (t) de chaque carenage
MOB = dict(E=[(2104.2, 1304.2), (2123.3, 1305.8), (2156.7, 1307.3), (2190, 1307.2), (2223.3, 1306.3), (2230, 1303.3), (2240, 1290), (2248.3, 1275)], C=[(1992.8, 1351.0), (2024, 1351.9), (2053, 1351.7), (2082, 1350.7), (2102.3, 1350), (2111, 1347.8), (2121.2, 1334.8), (2128.7, 1318.8)], I=[(1922.3, 1380.6), (1960, 1382.3), (1982.5, 1382.3), (2007.5, 1381.5), (2028.8, 1380), (2032.5, 1377.5), (2040, 1365), (2045, 1354)])
FIX = dict(E=[(1960, 1265), (1971.7, 1270.8), (1980, 1275), (1990, 1279.2), (2000, 1282.8), (2018.3, 1288), (2033.3, 1291.7), (2050, 1295.8), (2073.3, 1300.5), (2100, 1304.2)], C=[(1861.3, 1317.8), (1867.4, 1324.3), (1873.2, 1328.7), (1886.3, 1334.0), (1900, 1338.4), (1913.8, 1342), (1928.3, 1344.9), (1966, 1350), (1985.6, 1350.7)], I=[(1851.3, 1375.3), (1870, 1377.3), (1895, 1379.4), (1918.8, 1380.6)])
JON = dict(E=[(1961.7, 1264.2), (2013.3, 1264.5), (2050, 1265), (2101.7, 1264.5)], C=[(1861.3, 1317.8), (1986.3, 1315.2)], I=[(1851.3, 1351.5), (1918.8, 1351.5)])
pts = {}
for k in "ECI":
    P = Z["CARENAGE_MOBILE_" + k]; s, h, t = P.T; m = np.abs(s - s.min() - 3) < 12; f = Z["CARENAGE_FIXE_" + k]; g = np.abs(f[:, 0] + 10) < 6; pts[k] = [P[np.where(m)[0][h[m].argmin()]], P[s.argmax()], f[np.where(g)[0][f[g, 1].argmin()]], P[(s * .35 - h).argmax()]]
L = [("E", 0, (2104.2, 1304.2)), ("E", 1, (2248.5, 1273.5)), ("E", 2, (2100.5, 1304.2)), ("E", 3, (2226, 1306)), ("C", 0, (1992.8, 1351)), ("C", 1, (2128.9, 1318)), ("C", 2, (1985.6, 1350.7)), ("C", 3, (2107, 1349.5)), ("I", 0, (1922.3, 1380.6)), ("I", 1, (2045.5, 1353)), ("I", 2, (1918.8, 1380.6)), ("I", 3, (2030.5, 1379.5))]
X = np.array([H(k, pts[k][i][None])[0] for k, i, _ in L]); U = np.array([l[2] for l in L], float); O = X.mean(0)
res = lambda p: np.r_[((proj(p, X) - U)).ravel() / .41, (p[6] - 40) / 60]
p = min((least_squares(res, (az, el, 0, .41, *U.mean(0), 40.0), loss="soft_l1", f_scale=6, x_scale=(.1, .1, .1, .1, 20, 20, 10)) for az in (-.2, .1, .3) for el in (-.1, 0, .1)), key=lambda r: r.cost).x; e = (proj(p, X) - U) / p[3]
print("azimut %.1f site %.1f roulis %.1f echelle %.4f px/mm distance %.0f m ; ecart moyen quadratique %.1f mm (1 px = %.1f mm)" % (*np.degrees(p[:3]), p[3], 1000 / max(p[6], .01), np.sqrt((e ** 2).mean()), 1 / p[3]))
def ramene(k, L_, t): return np.array([least_squares(lambda q: (proj(p, H(k, [(q[0], q[1], t)])) - np.array(u)).ravel(), (0, 250)).x for u in L_])
import mouv_aile_mecavolet as V
for k in "ECI":
    for nom, M in (("mobile", MOB), ("fixe", FIX)):
        q = ramene(k, M[k], TQ[k]); P = Z["CARENAGE_%s_%s" % (nom.upper(), k)]; b = []
        for s, h in q:      # quille du modele au meme s
            m = np.abs(P[:, 0] - s) < 25; b.append(np.nan if not m.any() else float(np.interp(s, *(lambda S: (S[:, 0], S[:, 1]))(np.array(sorted({round(float(x), 0): min(P[np.abs(P[:, 0] - x) < 3][:, 1]) for x in P[:, 0]}.items()))))))
        print(k, nom, "releve (s, h) :", " ".join("(%.0f, %.0f)" % tuple(x) for x in q)); print("       quille modele - relevee :", " ".join("%+.0f" % (y - x[1]) for y, x in zip(b, q)))
    print("   ", k, "ligne de jonction (s, h) dans le plan t = 25 :", " ".join("(%.0f, %.0f)" % tuple(x) for x in ramene(k, JON[k], 25.0)))
f = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg").convert("RGB").crop((1840, 1220, 2270, 1400)); K_ = 5; im = f.resize((f.width * K_, f.height * K_), Image.BICUBIC)
for k in "ICE":
    for q, c in (("MOBILE", (255, 40, 40)), ("FIXE", (0, 220, 255))):
        P = Z["CARENAGE_%s_%s" % (q, k)]; W = (proj(p, H(k, P)) - (1840, 1220)) * K_; mk = Image.new("L", im.size, 0); dd = ImageDraw.Draw(mk)
        for t in Z["CARENAGE_%s_%s__t" % (q, k)]: dd.polygon([tuple(W[i]) for i in t], fill=255)
        A = np.array(mk) > 0; b = A & ~N.binary_erosion(A, iterations=2); z = np.array(im); z[b] = c; im = Image.fromarray(z)
im.save(D + "vues/" + (sys.argv[2] if len(sys.argv) > 2 else "calque_HAHF.png")); np.save(D + "camHAHF.npy", np.r_[p, O])
d = np.array([np.cos(p[1]) * np.cos(p[0]), np.sin(p[1]), np.cos(p[1]) * np.sin(p[0])]); print("dir", d.round(3).tolist(), "centre", (O / 25.4).round(1).tolist())
