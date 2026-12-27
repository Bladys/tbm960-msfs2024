"""Seconde camera de la photo XO125, calee cette fois sur les JOINTS (karman, bout d'aile, bout d'aileron, levres, ouverture du train) et non sur les plaques ; rend la place des plaques vues avec elle."""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
from sup_riat import *
import sup_riat as SR
from scipy.optimize import least_squares
np.set_printoptions(suppress=True, precision=2, linewidth=170)
ext = lambda u, v: np.array([1950 + u / 1.7, 1400 + v / 1.7]); inn = lambda u, v: np.array([2150 + u / 1.7, 2150 + v / 1.7])
def pj(p, X): d = flex(X, p[6]) @ Ro.from_rotvec(p[:3]).as_matrix().T; z = np.exp(p[5]) + d[:, 2]; return np.stack([3360 + p[3] * 1000 + f * d[:, 0] / z, 2240 + p[4] * 1000 + f * d[:, 1] / z], 1)
yb = lambda x, a: G.y_bas(np.clip(x, 29.7, 239.5), a)
def ligne_plan(nom, a):      # points de l'intrados dans un plan de bout
    a = np.asarray(a, float); y = np.full(a.shape, -4.0)
    for _ in range(20): x = G.x_plan(nom, y, a); y = yb(x, a)
    return np.stack([x, y, a], 1)
# courbes connues (polylignes 3D) et points releves sur la photo
a_ = np.linspace(-175, -125, 60); xs = np.linspace(33, 200, 200)
K = [("karman", np.stack([np.full(60, 29.6), yb(np.full(60, 29.7), a_), a_], 1), [inn(*q) for q in ((640, 1001), (720, 998), (800, 995), (870, 992), (940, 988))], 1.0),
     ("bout d'aile", ligne_plan("saumon", np.linspace(-182, -140, 60)), [ext(*q) for q in ((128, 197), (197, 191), (270, 186), (400, 172), (500, 157))], 1.0),
     ("bout d'aileron", ligne_plan("aileron_i", np.linspace(-182, -160, 40)), [ext(*q) for q in ((600, 583), (650, 573), (700, 565), (750, 556))], 1.0),
     ("levre du volet", np.stack([xs, yb(xs, G.LEVRE_B(xs)), G.LEVRE_B(xs)], 1), None, 1.0), ("fente d'aileron", (lambda x: np.stack([x, yb(x, G.AILERON_B0(x)), G.AILERON_B0(x)], 1))(np.linspace(200, 239, 60)), None, 1.0)]
def perp(q, C):      # ecart perpendiculaire d'un point a une polyligne image
    s0, s1 = C[:-1], C[1:]; d = s1 - s0; L = np.linalg.norm(d, axis=1); t = np.clip(((q - s0) * d).sum(1) / L ** 2, 0, 1); e = np.linalg.norm(s0 + t[:, None] * d - q, axis=1); i = int(np.argmin(e)); n = np.array([-d[i, 1], d[i, 0]]) / L[i]; return float((q - s0[i]) @ n)
# points des levres : releves par gradient avec la premiere camera
im = np.asarray(Image.open(P).convert("L"), float); p1 = p.copy()
def releve(F, x0s):
    R = []
    for x0 in x0s:
        a = float(F(x0)); X = np.array([[x0, float(yb(x0, a)), a], [x0, float(yb(x0, a - .5)), a - .5]]); q = pj(p1, X); d = q[1] - q[0]; n = d / np.linalg.norm(d); s = np.linspace(-14, 14, 113); u = q[0] + s[:, None] * n; i, j = u[:, 1].astype(int), u[:, 0].astype(int); w, z = u[:, 1] - i, u[:, 0] - j; g = im[i, j] * (1 - w) * (1 - z) + im[i, j + 1] * (1 - w) * z + im[i + 1, j] * w * (1 - z) + im[i + 1, j + 1] * w * z; dg = np.convolve(np.gradient(g), np.ones(5) / 5, "same"); k = int(np.argmin(dg)); R.append(u[k])
    return R
K[3] = (K[3][0], K[3][1], releve(G.LEVRE_B, np.r_[np.arange(42, 102, 6.), np.arange(120, 188, 6.)]), 1.0); K[4] = (K[4][0], K[4][1], releve(G.AILERON_B0, np.arange(205, 234, 4.)), 1.0)
T = np.array(G.TRAPPES_RONDES, float); XT = np.stack([T[:, 0], yb(T[:, 0], T[:, 1]), T[:, 1]], 1)
Q = {205.1: ext(332, 547), 190.0: ext(186, 700), 162.1: ext(322, 977), 149.9: ext(633, 1100), 136.1: ext(449, 1235), 124.9: inn(427, 71), 113.6: inn(212, 181), 93.1: inn(310, 384), 94.3: inn(594, 373), 75.1: inn(390, 560), 58.2: inn(470, 722), 41.4: inn(552, 886)}
def res(p, corde=True):
    r = []
    for nom, C, pts, w in K:
        c = pj(p, C); r += [w * perp(q, c) for q in pts]
    if corde:      # la place en corde des plaques reste une donnee sure (rangees paralleles aux longerons) : ecart perpendiculaire aux droites a = constante
        for x, q in Q.items():
            i = int(np.argmin(np.abs(T[:, 0] - x))); C = np.stack([np.linspace(x - 4, x + 4, 9), yb(np.linspace(x - 4, x + 4, 9), np.full(9, T[i, 1])), np.full(9, T[i, 1])], 1); r.append(.4 * perp(q, pj(p, C)))
    r.append(.3 * (p[6] - 3.0)); return np.array(r)
for corde in (True, False):
    r = least_squares(res, p1, kwargs=dict(corde=corde), x_scale=np.r_[1e-3, 1e-3, 1e-3, 1e-2, 1e-2, 1e-3, 1.0], max_nfev=400); q_ = r.x; print("corde", corde, "cout", r.cost, "fleche", q_[6], "distance", np.exp(q_[5])); i = 0
    for nom, C, pts, w in K: e = r.fun[i:i + len(pts)]; i += len(pts); print("   %-16s ecarts px moyen %.2f  max %.2f" % (nom, np.mean(e), np.abs(e).max()))
    def inv(q, x, a):
        for _ in range(40):
            F = lambda x, a: pj(q_, [[x, float(yb(x, a)), a]])[0] - q; f0 = F(x, a); J = np.stack([(F(x + .01, a) - f0) / .01, (F(x, a + .01) - f0) / .01], 1); d = np.linalg.solve(J, -f0); x, a = x + d[0], a + d[1]
        return x, a
    for x, q in sorted(Q.items()): i_ = int(np.argmin(np.abs(T[:, 0] - x))); u = inv(q, x, T[i_, 1]); print("   plaque %.1f, %.1f -> %.2f, %.2f   (dx %+.2f, da %+.2f)" % (x, T[i_, 1], u[0], u[1], u[0] - x, u[1] - T[i_, 1]))
    for nom, q in (("ouverture du train, cote bout", inn(700, 511)), ("  idem", inn(800, 507)), ("collier du radar, cote bout (B.A.)", ext(110, 772)), ("collier, cote fuselage (B.A.)", ext(197, 925)), ("bouche d'aeration", ext(720, 858))): u = inv(q, 100., -150.); print("   %-36s x %.2f a %.2f" % (nom, u[0], u[1]))
np.savez(M + "cam_riat2.npz", p=q_, f=f)
