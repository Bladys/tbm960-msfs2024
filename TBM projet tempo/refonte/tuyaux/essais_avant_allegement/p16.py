import sys; sys.dont_write_bytecode = True
from atelier import *
sys.path.insert(0, REF if 0 else MOI + "essais")
import pieces_bati as PB
a, b = [np.array((q[0], q[1], -3.85 - q[2]), float) for q in PB._struts(1)["bas"]]; t = norme(b - a); R = PB.R_BRAS; print("rayon du bras", R, "arceau", PB.S_ARCEAU)
def sur_bras(vue, q):
    o, d = rayon(vue, np.array(q, float)); o = np.asarray(o, float); d = norme(d)
    try: 
        w = o - a; dp = d - (d @ t) * t; wp = w - (w @ t) * t; A = dp @ dp; B = 2 * dp @ wp; C = wp @ wp - R * R; D = B * B - 4 * A * C
        if D < 0: u = -B / (2 * A); return o + u * d, math.sqrt(-D) 
        u = (-B - math.sqrt(D)) / (2 * A); return o + u * d, 0
    except Exception as e: print(e)
P = []
for vue, L in (("877", [(622, 850), (625, 865), (630, 880), (640, 891), (650, 897)]), ("865g", [(930, 900), (915, 905), (905, 915), (900, 930), (898, 945)]), ("906", [(1268, 700), (1275, 712), (1285, 722), (1300, 731), (1312, 735)])):
    for q in L:
        p, e = sur_bras(vue, q); P.append(p); print(vue, q, [round(float(v), 2) for v in (p[0], p[1], p[2])], "hors" if e else "", "abscisse", round(float((p - a) @ t), 2))
P = np.array(P); c = P.mean(0); u, s, vt = np.linalg.svd(P - c); print("plan : centre", c[0].round(2), c[1].round(2), c[2].round(2), "normale (x, y, s)", vt[2].round(3), "ecarts", s.round(2), ((P - c) @ vt[2]).round(2))
for S in (50, 51, 52, 53, 54, 55): q, _ = PB._au(PB._struts(1)["bas"], S); print(S, [round(float(v), 2) for v in q[:2]], {v: pix(v, np.array([[q[0], q[1], S]]))[0][0].round().tolist() for v in ("877", "865g", "906")})
