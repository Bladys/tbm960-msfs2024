"""pose de la camera de la photo N883CA (projection orthographique a l'echelle) sur les carenages construits, volet a 34 degres, puis trace des carenages sur la photo"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, cotes_aile as G; from scipy.optimize import least_squares; from PIL import Image, ImageDraw
D = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/"; Z = np.load(D + "maille.npz"); a = np.radians(34.0)
def tourne(P): s, h, t = P.T; return np.stack([s * np.cos(a) + h * np.sin(a), h * np.cos(a) - s * np.sin(a), t], 1)
def H(k, P): return np.array([G.RAILS[k].pt(*q) for q in P]) * 25.4          # mm, repere avion (x gauche, y haut, a avant)
def quille(k, q):      # coins de la quille dans le plan median : avant bas, arriere bas, arriere haut (mobile) ; nez, arriere bas (fixe)
    P = Z["CARENAGE_%s_%s" % (q, k)]; s, h, t = P.T; f = s.min() + 3 if q == "MOBILE" else s.max() - 14; m = np.abs(s - f) < 12; i = np.where(m)[0][h[m].argmin()]
    return P, P[i]
pts = {}
for k in "ECI":
    P, av = quille(k, "MOBILE"); s, h, t = P.T; ar = P[(s + 3.0 * -h * .0).argmax()]; b = P[(s * .35 - h).argmax()]; pts[k] = dict(P=P, av=av, ar=ar, bas=b); F, fb = quille(k, "FIXE"); nez = F[F[:, 0].argmin()]; pts[k].update(F=F, fb=fb, nez=nez); print(k, "mobile avant bas", av.round(1), "arriere bas", b.round(1), "arriere", ar.round(1), "fixe arriere bas", fb.round(1), "nez", nez.round(1))
np.save(D + "pts883.npy", np.array([0]))
OBS = [("E", "av", 1, (370, 395)), ("E", "bas", 1, (560, 520)), ("C", "av", 1, (768, 605)), ("C", "bas", 1, (985, 752)), ("I", "av", 1, (1138, 800)), ("I", "bas", 1, (1370, 960)), ("E", "fb", 0, (297, 375)), ("C", "fb", 0, (672, 583))]
X = np.array([H(k, (tourne(pts[k][n][None]) if m else pts[k][n][None]))[0] for k, n, m, _ in OBS]); U = np.array([o[3] for o in OBS], float); O = X.mean(0)
def proj(p, X):
    az, el, ro, e, u, v = p; d = np.array([np.cos(el) * np.cos(az), np.sin(el), np.cos(el) * np.sin(az)]); r = np.cross(d, (0, 1.0, 0)); r = -r / np.linalg.norm(r); r = r if r[2] < 0 else -r; up = np.cross(r, d); up = up if up[1] > 0 else -up; Y = X - O; x = Y @ r; y = Y @ up; c, s = np.cos(ro), np.sin(ro); return np.stack([u + e * (c * x - s * y), v - e * (s * x + c * y)], 1)
best = min((least_squares(lambda p: (proj(p, X) - U).ravel(), (az, el, 0, .78, 850, 600), loss="soft_l1", f_scale=8) for az in (-.4, -.2, 0, .2) for el in (-.1, 0, .1)), key=lambda r: r.cost); p = best.x; e = proj(p, X) - U
print("azimut %.1f deg (negatif : de l'arriere), site %.1f, roulis %.1f, echelle %.4f px/mm (attendu .785)" % (*np.degrees(p[:3]), p[3]))
for (k, n, m, u), q in zip(OBS, e): print("  %s %-4s ecart %+6.1f px %+6.1f px = %+6.1f / %+6.1f mm" % (k, n, *q, *(q / p[3])))
im = Image.open(D + "ref/z_n883.png").convert("RGB"); d = ImageDraw.Draw(im)
for k in "ECI":
    for q, c, m in (("MOBILE", (255, 40, 40), 1), ("FIXE", (0, 200, 255), 0)):
        P = Z["CARENAGE_%s_%s" % (q, k)]; T = Z["CARENAGE_%s_%s__t" % (q, k)]; W = proj(p, H(k, tourne(P) if m else P)); mk = Image.new("L", im.size, 0); dd = ImageDraw.Draw(mk)
        for t in T: dd.polygon([tuple(W[i]) for i in t], fill=255)
        A = np.array(mk) > 0; from scipy import ndimage as N; b = A & ~N.binary_erosion(A, iterations=2); z = np.array(im); z[b] = c; im = Image.fromarray(z)
im.save(D + "vues/N883_calque.png"); np.save(D + "cam883.npy", p); print("O", O, "dir", (np.cos(p[1]) * np.cos(p[0]), np.sin(p[1]), np.cos(p[1]) * np.sin(p[0])))
