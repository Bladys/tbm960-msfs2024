"""Comme ajuste.py, mais la profondeur est donnee par la courbe la plus tendue (flexion minimale)."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from recale import *
def tend(nom, P0, vues, fixe=(0, -1), flex=.03, n=None, dit=True):
    P0 = np.array(P0, float)
    if n: C = souple(P0, .1); l = longueur(C); P0 = np.array([[np.interp(u, l, C[:, k]) for k in range(3)] for u in np.linspace(0, l[-1], n)]) if fixe == (0, -1) else P0
    libre = [i for i in range(len(P0)) if i not in [j % len(P0) for j in fixe]]; ech = {}
    for v in vues: c = P0[len(P0) // 2]; q = pix(v, np.array([c, c + [0, .5, 0], c + [.5, 0, 0], c + [0, 0, .5]]))[0]; ech[v] = max(np.linalg.norm(q[1:] - q[0], axis=1)) * 2
    def reste(x, detail=False):
        P = P0.copy(); P[libre] = x.reshape(-1, 3); C = souple(P, .25); R = []; D = {}
        for v, pts in vues.items():
            q = pix(v, C)[0]; a, b = q[:-1], q[1:]; d = b - a; L2 = (d * d).sum(1) + 1e-9; T = np.array(pts, float); r = []
            for t in T:
                u = np.clip(((t - a) * d).sum(1) / L2, 0, 1); e = a + d * u[:, None] - t; k = np.argmin((e * e).sum(1)); w = np.array([-d[k][1], d[k][0]]) / math.sqrt(L2[k]); r.append(math.copysign(np.linalg.norm(e[k]), e[k] @ w) / ech[v])
            R += r; D[v] = r
        h = np.linalg.norm(P[1:] - P[:-1], axis=1); tg = (P[1:] - P[:-1]) / h[:, None]; k_ = (tg[1:] - tg[:-1]); eq = (h[1:] - h[:-1]) / h.mean()
        return D if detail else np.r_[R, flex * np.diff(k_, axis=0).ravel() * 3, flex * k_.ravel(), .02 * eq]
    x0 = P0[libre].ravel(); s = least_squares(reste, x0, method="trf"); P = P0.copy(); P[libre] = s.x.reshape(-1, 3); B = reste(s.x, True)
    if dit: print(nom); [print("  %-5s %s" % (v, " ".join("%+.2f" % r for r in B[v]))) for v in vues]; print("  points : " + ", ".join("V(%.2f, %.2f, %.2f)" % tuple(p) for p in P))
    return P
U = {"906": [(248.5, 695), (230.5, 750), (237, 804), (264.5, 850), (316, 884), (353, 887), (460, 853.5), (559, 814), (598, 804)], "874": [(214, 688.5), (196, 725), (194.7, 750), (201, 784), (224, 817.5), (260, 838), (303, 838), (356, 821), (430, 795), (452.5, 788)], "877": [(125, 977), (184, 954)]}
H_ = {"906": [(1001.5, 137), (901.5, 154), (801.5, 171.5), (750, 184), (650, 203), (577, 219.4), (502.7, 247.3), (472.4, 281.8)], "874": [(828.5, 247.3), (701, 266), (598, 284.8), (501, 299.4), (450, 318), (426, 341.8), (410, 369.7)]}
if __name__ == "__main__":
    u0 = [c1(3.6), c1(4.3), (17.6, .69, 34.31), (17.9, -.21, 34.55), (17.8, -1.0, 35.18), (17.5, -1.48, 36.45), (17.0, -.99, 38.10), (16.4, -.21, 39.89), L(0, 0, -9.2), L(0, 0, -8.5)]
    for fx in (.03, .1): tend("U n131 flexion %.2f" % fx, u0, U, (0, 1, -1, -2), fx)
    h0 = [(4.48, 11.04, 41.9), (5.37, 11.33, 41.39), (6.63, 11.14, 40.53), (8.90, 10.57, 38.03), (10.15, 10.24, 36.94), (11.6, 9.95, 36.2), (13.1, 9.4, 36.0), c1(-3.6), c1(-2.88)]
    for fx in (.03, .1): tend("haut n130 flexion %.2f" % fx, h0, H_, (0, 1, -1, -2), fx)
