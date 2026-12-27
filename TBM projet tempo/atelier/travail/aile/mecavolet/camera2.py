"""pose de la camera (perspective faible) sur deux vraies photos, F-HAHF (TBM 960, volets rentres) et N883CA (34 degres), puis trace des carenages construits et ecarts en mm"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, cotes_aile as G; from scipy.optimize import least_squares; from PIL import Image, ImageDraw; from scipy import ndimage as N
D = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/"; Z = np.load(D + "maille.npz")
def tourne(P, d): a = np.radians(d); s, h, t = P.T; return np.stack([s * np.cos(a) + h * np.sin(a), h * np.cos(a) - s * np.sin(a), t], 1)
def H(k, P): return np.array([G.RAILS[k].pt(*q) for q in P]) * 25.4
pts = {}
for k in "ECI":
    P = Z["CARENAGE_MOBILE_" + k]; s, h, t = P.T; m = np.abs(s - s.min() - 3) < 12; F = Z["CARENAGE_FIXE_" + k]; f = np.abs(F[:, 0] + 10) < 6; Q = G.CARENAGES[k]["mobile"]; b = P[(s * .35 - h).argmax()]
    pts[k] = dict(av=P[np.where(m)[0][h[m].argmin()]], bas=b, ar=P[s.argmax()], fb=F[np.where(f)[0][F[f, 1].argmin()]], nez=F[F[:, 0].argmin()])
def proj(p, X, O):
    az, el, ro, e, u, v, k = p; d = np.array([np.cos(el) * np.cos(az), np.sin(el), np.cos(el) * np.sin(az)]); r = np.array([-np.sin(az) * 1.0, 0, 1.0 * np.cos(az)]) * -1; r = r if r[2] < 0 else -r; up = np.cross(d, r); up = up if up[1] > 0 else -up
    Y = X - O; w = 1 / (1 - (Y @ d) * k * 1e-6); x = (Y @ r) * w; y = (Y @ up) * w; c, s = np.cos(ro), np.sin(ro); return np.stack([u + e * (c * x - s * y), v - e * (s * x + c * y)], 1)
PH = dict(FHAHF=("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/FHAHF_TBM960_carenages_volets_rentres.jpg", 0.0, [("E", "av", (976, 433)), ("E", "fb", (962, 430)), ("E", "bas", (1578, 441)), ("E", "ar", (1674, 285)), ("E", "nez", (262, 240)), ("C", "av", (430, 652)), ("C", "fb", (414, 650)), ("C", "bas", (1018, 645)), ("C", "ar", (1100, 492)), ("I", "av", (102, 797)), ("I", "bas", (620, 796)), ("I", "ar", (696, 663))], 2.2),
          N883=(D + "ref/z_n883.png", 34.0, [("E", "av", (370, 395)), ("E", "bas", (556, 521)), ("E", "ar", (616, 487)), ("E", "fb", (297, 375)), ("E", "nez", (54, 307)), ("C", "av", (768, 605)), ("C", "bas", (985, 752)), ("C", "ar", (1058, 717)), ("C", "fb", (672, 583)), ("I", "av", (1138, 800)), ("I", "bas", (1370, 960)), ("I", "ar", (1440, 905))], .8))
for nom, (f, deg, L, ech) in PH.items():
    X = np.array([H(k, tourne(pts[k][n][None], deg if n in ("av", "bas", "ar") else 0))[0] for k, n, _ in L]); U = np.array([l[2] for l in L], float); O = X.mean(0); poids = np.array([.25 if n == "nez" else 1 for _, n, _ in L])[:, None]
    def res(p): return np.r_[((proj(p, X, O) - U) * poids).ravel() / ech, (p[6] - 25) / 12]
    p = min((least_squares(res, (az, el, 0, ech, *U.mean(0), 25.0), loss="soft_l1", f_scale=6, x_scale=(.1, .1, .1, .3, 50, 50, 10)) for az in (-.4, -.15, .15, .4) for el in (-.15, 0, .15)), key=lambda r: r.cost).x; e = (proj(p, X, O) - U) / p[3]
    print("%s : azimut %.1f deg (negatif = de l'arriere), site %.1f, roulis %.1f, echelle %.3f px/mm, distance %.0f m, ecart moyen quadratique %.1f mm" % (nom, *np.degrees(p[:3]), p[3], 1000 / max(p[6], .01), np.sqrt((e[poids[:, 0] == 1] ** 2).mean())))
    for (k, n, u), q in zip(L, e): print("   %s %-4s modele - photo : %+6.1f mm vers l'arriere, %+6.1f mm vers le haut" % (k, n, q[0], -q[1]))
    im = Image.open(f).convert("RGB")
    for k in "ECI":
        for q, c in (("MOBILE", (255, 40, 40)), ("FIXE", (0, 220, 255))):
            P = Z["CARENAGE_%s_%s" % (q, k)]; W = proj(p, H(k, tourne(P, deg if q == "MOBILE" else 0)), O); mk = Image.new("L", im.size, 0); dd = ImageDraw.Draw(mk)
            for t in Z["CARENAGE_%s_%s__t" % (q, k)]: dd.polygon([tuple(W[i]) for i in t], fill=255)
            A = np.array(mk) > 0; b = A & ~N.binary_erosion(A, iterations=2); z = np.array(im); z[b] = c; im = Image.fromarray(z)
    im.save(D + "vues/calque_%s.png" % nom); d = np.array([np.cos(p[1]) * np.cos(p[0]), np.sin(p[1]), np.cos(p[1]) * np.sin(p[0])]); print("   dir", d.round(3).tolist(), "centre (pouces)", (O / 25.4).round(1).tolist())
