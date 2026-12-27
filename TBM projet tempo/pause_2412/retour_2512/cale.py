import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import *
from scipy.optimize import least_squares
def pts(m, motif, temps=None): return np.concatenate([X for n, k, ma, X, I in Modele(P + "model/TBM960_%s_LOD0.gltf" % m).morceaux(temps) if motif in n and "COL" not in n])
D = pts("FUSELAGE", "QUEUE_DIRECTION_MESH"); hd = D[D[:, 1] > 2.55]
print("bout de derive : z %.3f a %.3f, y max %.3f" % (hd[:, 2].min(), hd[:, 2].max(), D[:, 1].max()))
q = D[(np.abs(D[:, 0]) < .06)]; ar = q[np.argmax(q[:, 1] - .05 * q[:, 2])]; print("coin arriere haut", ar.round(3))
F = pts("FUSELAGE", "FUSELAGE_MESH")
def coins(n, t=None): X = pts("FUSELAGE", n, t); return (X.min(0) + X.max(0)) / 2
# (point du modele, pixel dans la photo 2000 x 879, poids)
C = [((0, 0, .574), (88, 463), 1.), (coins("VITRE_HUBLOT_F1"), (780, 409), 1.), ((6.406, .553, -4.855), (922, 367), 1.), ((6.399, .595, -4.473), (859, 364), 1.), ((4.521, -.097, -2.877), (469, 527), 1.),
     ((2.46, .802, -9.095), (1650, 392), .5), ((2.429, .797, -10.054), (1757, 402), .7), (tuple(ar), (1617, 165), 1.), ((.206, -.558, -7.067), (1203, 581), 1.), ((.206, -.207, -8.299), (1388, 510), .6), ((1.633, 1.57, -5.156), (963, 246), .8), ((1.119, -.923, -5.511), (996, 643), .7), ((1.143, -.954, -5.183), (943, 647), .7)]
X = np.array([c[0] for c in C], float); U = np.array([c[1] for c in C], float); W = np.array([c[2] for c in C])
def base(p):
    cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr), h * np.cos(cr) - r * np.sin(cr)
def proj(p, X): a, r, h = base(p); d = X - p[:3]; z = d @ a; return np.c_[p[7] + p[6] * (d @ r) / z, p[8] - p[6] * (d @ h) / z]
def res(p): return ((proj(p, X) - U) * W[:, None]).ravel()
m = None
for x0 in (9, 12, 16):
    for z0 in (-3, -5, -7):
        s = least_squares(res, [x0, .8, z0, -np.pi / 2, -.03, 0, 1300, 1000, 440], x_scale=[1, 1, 1, .1, .1, .1, 200, 100, 100], loss="soft_l1", f_scale=4, max_nfev=400)
        if m is None or s.cost < m.cost: m = s
p = m.x; print("cout", round(m.cost, 1), "place", p[:3].round(3), "cap", np.degrees(p[3]).round(2), "tangage", np.degrees(p[4]).round(2), "roulis", np.degrees(p[5]).round(2), "focale", p[6].round(1), "centre", p[7:].round(1))
for c, e in zip(C, proj(p, X) - U): print(np.round(c[0], 2), c[1], "ecart", e.round(1))
np.save(ICI + "cam1.npy", p)
