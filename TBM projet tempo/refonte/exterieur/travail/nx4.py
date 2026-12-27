from vraie import *
from scipy.optimize import least_squares
f = lambda x, y: (1555 + x * 2.7115, 467 + y * 2.7121); W0, H0 = 5184, 3888
N = ["direction haut AR", "tab bas AR", "tab haut AR", "tab haut AV", "stab emplanture BA", "plaque", "prise statique", "corne prof. AR", "corne direction haut AV"]
P3 = np.array([(0, 2.6328, -10.1651), (.0025, .6962, -9.3777), (.0025, 1.4143, -9.6697), (.0196, 1.4143, -9.5026), (.2204, .3399, -8.8838), (.215, .3705, -8.928), (.379, .2105, -7.9235), (2.451, .7863, -9.8814), (0, 2.6357, -9.5126)])
P2 = np.array([f(712, 110), f(545, 606), f(609, 411), f(573, 408), f(470, 640), f(466, 692), f(186, 748), f(1297, 523), f(574, 83)], float)
def proj(q, X):
    a, r, h = base(q); d = X - q[:3]; z = d @ a; u, v = (d @ r) / z, (d @ h) / z; k = 1 + q[7] * (u * u + v * v) + q[8] * (u * u + v * v) ** 2; return np.c_[W0 / 2 + q[6] * u * k, H0 / 2 - q[6] * v * k], z
best = None
for dx in (-.5, .5, 2):
    for foc in (3500, 4500, 7000):
        q0 = np.r_[np.load("cam_nx.npy")[:7]]; q0[0] += dx; q0[6] = foc
        r = lambda p: np.r_[(proj(np.r_[p, 0, 0], P3)[0] - P2).ravel(), 200 * p[5]]
        s = least_squares(r, q0, x_scale=[1, 1, 1, .1, .1, .05, 2000], loss="soft_l1", f_scale=10, max_nfev=5000)
        if best is None or s.cost < best.cost: best = s
q = np.r_[best.x, 0, 0]; u, z = proj(q, P3); e = u - P2; print("oeil", q[:3].round(3), "angles", np.degrees(q[3:6]).round(2), "focale", q[6].round(0))
for n, a, d in zip(N, e, z): print("  %-24s %6.1f %6.1f px = %5.0f %5.0f mm" % (n, a[0], a[1], a[0] * d / q[6] * 1000, a[1] * d / q[6] * 1000))
np.save("cam_nx4.npy", q)
S = Scene(["FUSELAGE"], FERME, livree=None, q=4096, saute=("GPU_CABLE", "CABLE_PP", "IMMAT")); R = Image.open(T + "fuselage/recherche/empennage/photos/aero25_833_960.jpg").convert("RGB")
C = (1555, 467, 5080, 2916); o = vue_d(S, q, C, 1300, W0, H0, ss=1, soleil=(.75, .6, .3), ombres=True); o.save(W + "n_tout_nous.png"); r = R.crop(C).resize(o.size, Image.LANCZOS); r.save(W + "n_tout_vrai.png"); Image.blend(o, r, .5).save(W + "n_tout_mel.png")
