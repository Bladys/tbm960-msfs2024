import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"); sys.dont_write_bytecode = True
from redresse import *
from scipy.optimize import least_squares
import essai, bandeau as BA
u0, v0 = BA.MD[0], BA.MD[1]
L = dict(
 hg=dict(A=(2049.8, 1064.2), D=(1815.0, 1417.6), E=(2328.4, 433.2), N=(252.2, 104.3)),
 hd=dict(A=(2483.6, 1068.2), D=(2118.6, 1418.2), E=(2807.4, 703.5), N=(498.9, 97.2)),
 bg=dict(A=(2059.4, 1239.6), D=(1814.2, 1539.6), E=(2324.6, 724.0), N=(249.5, 223.9)),
 bd=dict(A=(2488.6, 1244.4), D=(2118.4, 1538.8), E=(2806.0, 957.5), N=(498.7, 228.4)),
 cel=dict(A=(2265.9, 1080.2), N=(367.1, 110.2)))
T = dict(hg=(-66.3, 26.55), hd=(66.3, 26.55), bg=(-66.3, -26.55), bd=(66.3, -26.55), cel=(0, 22.6))
def P(k, u, v, h): return proj(CAM[k], H2P(pt("bandeau", -u / 25.4, v, h)))[0]
ech = {k: np.linalg.norm(P(k, u0 + 10, v0, 0) - P(k, u0 - 10, v0, 0)) / 20 for k in "ADEN"}; print("px/mm", {k: round(x, 2) for k, x in ech.items()})
for ks in ("ADE", "ADEN", "N"):
    print("photos", ks)
    if ks != "N":
        for n, d in L.items():
            d = {k: q for k, q in d.items() if k in ks}
            if len(d) < 2: continue
            r = least_squares(lambda x: np.concatenate([(P(k, *x) - q) / ech[k] for k, q in d.items()]), (u0 + T[n][0], v0 + T[n][1], 0.0)); x = r.x; print("  %s : ecart au plan u %+.2f v %+.2f ; hauteur %+.2f mm ; residu max %.2f mm" % (n, x[0] - u0 - T[n][0], x[1] - v0 - T[n][1], x[2], np.abs(r.fun).max()))
    # ensemble rigide : milieu (u, v), hauteur, rotation, echelle fixe 1
    O = [(n, k, q) for n, d in L.items() for k, q in d.items() if k in ks and n != "cel"]
    def f(x): c, s = np.cos(x[3]), np.sin(x[3]); return np.concatenate([(P(k, x[0] + c * T[n][0] - s * T[n][1], x[1] + s * T[n][0] + c * T[n][1], x[2]) - q) / ech[k] for n, k, q in O])
    r = least_squares(f, (u0, v0, 0, 0)); x = r.x; print("  ensemble : milieu u %.2f (x %.3f po) v %.2f (y %.3f po) hauteur des vis %+.2f mm, rotation %.2f deg, rms %.2f mm" % (x[0], -x[0] / 25.4, x[1], pt("bandeau", -x[0] / 25.4, x[1])[1], x[2], np.degrees(x[3]), np.sqrt(np.mean(r.fun ** 2))))
print("actuel : u %.2f v %.2f" % (u0, v0))
