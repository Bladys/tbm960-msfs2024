import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
    from mes17 import coupe
import numpy as np
from scipy.optimize import least_squares
np.set_printoptions(precision=3, suppress=True, linewidth=180)
Z = lambda X, Y: ((300 + X / 2.7125 - 310) * 2.249, (620 + Y / 2.714 - 330) * 2.249)
print("gaine rouge, haut (865g) %.2f" % M.diametre("865g", (735, 535), (735 + .462 * 88.6, 535 + .887 * 88.6), np.array([14.9, 1.7, 45.])))
for X in ((14.15, -3.0, 38.7), (14.5, -1.8, 40.3), (14.75, -.9, 41.9)):
    a, b = (590, 297), (590 + .83 * 69.5, 297 + .56 * 69.5); print("gaine rouge, bas (874)", X, "%.2f" % M.diametre("874", Z(*a), Z(*b), np.array(X)))
print("gaine rouge, bas (874) axe lu, plans x :", [tuple(np.round(coupe("874", Z(610, 330), 0, x)[0][1:], 2)) for x in (13, 14, 15, 16)])
# ---- arceau : tore d'axe parallele a l'avion ; bords lus sur trois images
B = {"865g": dict(ext=[(470, 180), (520, 135), (570, 110), (620, 95), (690, 91), (770, 100), (820, 112.5), (870, 122.5)], int=[(600, 175), (640, 166), (690, 164), (770, 165), (820, 166)], ei=[(492, 275), (470, 320)]),
     "874": dict(ext=[(520, 260), (560, 224), (600, 198), (640, 185), (680, 181), (736, 185), (800, 190), (864, 196)], int=[], ei=[(546, 332), (532, 372)]),
     "906": dict(ext=[(570.6, 172.6), (599, 129.7), (637, 98.7), (685, 79.6), (737.5, 71.5), (814, 74.9), (890, 81), (938, 86.8)], int=[], ei=[(609, 256), (592, 306)])}
TH = np.radians(np.linspace(8, 100, 185))
def bords(p, im):
    R, yc, s0, r, ty, tx = p; y = yc + R * np.sin(TH); x = R * np.cos(TH); s = s0 + ty * (y - 9) + tx * (x - 6); X = np.c_[x, y, s]
    q = M.Q[M.nom(im)]; u = M.pj(q, M.vraie(X), M.nom(im)); from scipy.spatial.transform import Rotation as Rot
    Xc = (M.vraie(X) - q[3:6]) @ Rot.from_rotvec(q[:3]).as_matrix().T; k = np.exp(q[6]) * M.V.EV[M.nom(im)] / M.V.E2 / Xc[:, 2] * r
    t = np.gradient(u, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; return u, n, k
def ecarts(p, detail=False):
    out = []; D = {}
    for im, L in B.items():
        u, n, k = bords(p, im)
        for g, P in L.items():
            if not P: continue
            U = M.ecran(im, P)
            for w in U:
                d = np.linalg.norm(u - w, axis=1); i = int(np.argmin(d)); e = float(np.dot(w - u[i], n[i])); sgn = 1 if g == "ext" else -1; sg = D.setdefault((im, "s"), np.sign(np.dot(u[len(u) // 2] - u[len(u) // 2] + [0, -1], n[len(u) // 2])))
                out.append(e * sg * sgn - k[i])
                D.setdefault((im, g), []).append(round(out[-1], 1))
    return D if detail else np.array(out)
for libre in ((0, 2, 3), (0, 1, 2, 3), (0, 1, 2, 3, 4)):
    p0 = np.array([12.6, 0, 35.66, .7, 0, 0])
    def f(v, libre=libre):
        p = p0.copy(); p[list(libre)] = v; return ecarts(p)
    s = least_squares(f, p0[list(libre)], loss="soft_l1", f_scale=2); p = p0.copy(); p[list(libre)] = s.x; print("libres", libre, "R yc s0 r ty tx =", p, "rms %.2f px" % np.sqrt((ecarts(p) ** 2).mean()))
print({str(k): v for k, v in ecarts(p, True).items() if k[1] != "s"})
