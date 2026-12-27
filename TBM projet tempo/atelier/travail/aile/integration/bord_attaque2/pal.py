import sys, numpy as np; sys.path[:0] = [sys.argv[1], sys.argv[2]]
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
import cotes_aile as G, surface_aile as S
PEAU = next(v for v in vars(S).values() if isinstance(v, S.CarteAile)) if any(isinstance(v, S.CarteAile) for v in vars(S).values()) else S.CarteAile()
x0 = 174.0; pt = lambda dx, v, d=.066: np.asarray(PEAU.point(np.array([[-(x0 + dx), v]], float), d))[0] * [-1, 1, 1]      # aile droite : x < 0
def essai(nom, P3, uv, echelle=(-.02, .02)):
    P3, uv = np.array(P3), np.array(uv, float)
    def proj(p, X): return p[3] * (Ro.from_rotvec(p[:3]).apply(X)[:, :2] * [1, -1]) + p[4:6]
    best = None
    for az in range(-60, 61, 20):
        for el in range(-30, 31, 15):
            # base : camera devant l'avion (regarde vers -a) : droite image = -x monde ... on part de l'axe a vers la camera
            R0 = Ro.from_euler("xy", [el, az], degrees=True); f = lambda p: (proj(p, P3 - P3.mean(0)) - uv).ravel()
            r = least_squares(f, np.r_[R0.as_rotvec(), 12.0, uv.mean(0)]);
            if best is None or r.cost < best.cost: best = r
    p = best.x; Rm = Ro.from_rotvec(p[:3]).as_matrix(); print(nom, "ecart px", np.round(best.fun, 2), "echelle px/in %.2f" % p[3], "vers la camera (x,y,a)", np.round(Rm[2], 3)); return lambda X: proj(p, np.atleast_2d(X) - P3.mean(0)), p
P = [pt(1.06, -1.03), pt(-1.06, -1.03), pt(1.06, 2.73), pt(-1.06, 2.73)]
# image : aile droite vue de devant : le bout d'aile est a gauche -> dx = +1.06 (vers le bout) est a gauche
f, p = essai("N961PG", P, [(1221.4, 105.3), (1246.9, 108.05), (1201.8, 151.4), (1227.5, 154.4)])
for v in np.arange(0, 2.01, .2): print("v %.1f  peau %s" % (v, np.round(f(pt(0, v))[0], 1)), " bord gauche/droit d'une fente de 1 in", np.round(f(np.array([pt(.5, v), pt(-.5, v)])), 1).tolist())
print("barre sombre visee (1232.3, 136.9), palette (1229.5, 141.5)")
for v in (.7, .85, 1.0, 1.15):
    a = f(pt(0, v))[0]; n = f(pt(0, v, .066 + 1.0))[0]; print("v %.2f : pied %s, un pouce hors de la peau -> %s px" % (v, np.round(a, 1), np.round(n - a, 1)), "normale 3D", np.round(pt(0, v, 1) - pt(0, v, 0), 2))
from PIL import Image, ImageDraw
REF = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/n961pg_right_wing_under.jpg"; U = sys.argv[3]
i = Image.open(REF).convert("RGB"); x, y, w, h = 1190, 95, 70, 70; k = 16; j = i.crop((x, y, x + w, y + h)).resize((w * k, h * k), Image.BICUBIC); q = j.copy(); D = ImageDraw.Draw(q); im = lambda P: [tuple((np.array(r) - (x, y) + .5) * k) for r in f(np.array(P))]
D.line(im([pt(1.4, -1.35), pt(-1.4, -1.35)]), fill=(255, 0, 0)); D.line(im([pt(1.4, v) for v in np.linspace(-1.35, 3.05, 30)]), fill=(255, 0, 0)); D.line(im([pt(-1.4, v) for v in np.linspace(-1.35, 3.05, 30)]), fill=(255, 0, 0)); D.line(im([pt(1.4, 3.05), pt(-1.4, 3.05)]), fill=(255, 0, 0))
va, vb, l = .78, 1.16, .52; D.line(im([pt(l, va), pt(-l, va), pt(-l, vb), pt(l, vb), pt(l, va)]), fill=(255, 220, 0))      # fente
b = 1.0; e = .43
for t, L in ((0, .5), (25, .5)):      # lame : pied a v = b, inclinee vers l'arriere-bas
    n = np.array(pt(0, b, 1)) - pt(0, b, 0); tg = np.array(pt(0, b + .1, 0)) - pt(0, b, 0); tg /= np.linalg.norm(tg); dv = n * np.cos(np.radians(t)) + tg * np.sin(np.radians(t)); A = [np.array(pt(s * e, b)) for s in (1, -1)]; D.line(im([A[0], A[0] + L * dv, A[1] + L * dv, A[1]]), fill=(0, 255, 0) if t == 0 else (0, 200, 255))
O = Image.new("RGB", (2 * w * k + 8, h * k)); O.paste(j, (0, 0)); O.paste(q, (w * k + 8, 0)); O.save(U + "/vues/pal_cal.jpg", quality=92); print(O.size)
