"""camera n330 avec le vrai centre optique (3002, 837) : calage sur l'axe du joint, le bord de tole, et des points connus par t980"""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()):
    from cam330d import *
def pj(p, P):
    X = (np.atleast_2d(P) - p[3:6]) @ RR.from_rotvec(p[:3]).as_matrix().T; u, v = X[:, 0] / X[:, 2], X[:, 1] / X[:, 2]; return np.stack([p[7] + p[6] * u, p[8] + p[6] * v], 1)
def res4(p, w=1.0, det=False, wc=1.0):
    r = [dl(pj(p, TU), AX), dl(pj(p, TO), BT_), dl(pj(p, TI), IN_)]; q = [(n, np.round(pj(p, np.array(P))[0] - b, 1).tolist()) for P, b, _, n in B3]
    if det: return r, q
    return np.r_[r[0] / 3 * wc, r[1] / 3 * wc, r[2] / 5 * wc, np.concatenate([(pj(p, np.array(P))[0] - b) / (4 * s) * w for P, b, s, n in B3]), (p[7] - 3002) / 20, (p[8] - 837) / 40]
if __name__ == "__main__":
    q0 = np.load("cam330d_0.npy")[:9]
    for lab, w, wc in (("tout", 1.0, 1.0), ("contours seuls", 0.0, 1.0), ("points x2", 2.0, 1.0)):
        best = None
        for f0 in (1.0, .7, .85, 1.2):
            p = q0.copy(); c = TU.mean(0); p[6] *= f0; p[3:6] = c + (p[3:6] - c) * f0; p[7:9] = 3002, 837
            s = least_squares(lambda p: res4(p, w, wc=wc), p, loss="soft_l1", f_scale=2.0, x_scale=np.r_[.05, .05, .05, 5, 5, 5, 300, 50, 50], max_nfev=800)
            if best is None or s.cost < best.cost: best = s
        p = best.x; print("==", lab, "cout %.1f" % best.cost, "pos", p[3:6].round(1), "f, c", p[6:].round(1), "angle horizontal de champ %.1f" % (2 * np.degrees(np.arctan(3000 / p[6])))); r, q = res4(p, det=True); print(*[np.round(v, 1).tolist() for v in r], sep="\n   "); print("  ", q)
        if w == 1.0: np.save("cam330e.npy", p)
