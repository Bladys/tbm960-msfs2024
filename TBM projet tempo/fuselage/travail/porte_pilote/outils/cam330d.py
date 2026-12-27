import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()):
    from cam330b import *
L = [("PULL bout droit ext", (467, 675), (117, 707)), ("PULL bout droit int", (459, 678), (93, 723)), ("PULL limite ext", (446, 640), (40, 655)), ("HOLD sommet ext", (480, 668), (173, 691)), ("HOLD bout droit", (496, 711), (240, 770))]
B3 = []
for n, a, b in L:
    v = pique("980", a, tout)
    if v is None: print(n, "-"); continue
    B3.append((v[0], b, 1.0, n)); print(n, v[0].round(2), "s", round(v[1], 1), "d", round(float(v[3]), 2))
B3 += [(np.array([23.58, 6.05, -124.45]), (172, 772), 1.0, "bouton"), (np.array([21.95, 5.6, -119.3]), (405, 748), 1.5, "bouche"), (np.array([20.24, -10.27, -125.74]), (180, 1512), 1.5, "coin bas")]
def res3(z, w=1.0, det=False, k=None):
    p = np.r_[z, k] if k is not None else z; r = res(p, True)[:3]; q = [(n, np.round(pj(p, np.array(P))[0] - b, 1).tolist()) for P, b, _, n in B3]
    if det: return r, q
    return np.r_[r[0] / 3, r[1] / 3, r[2] / 5, np.concatenate([(pj(p, np.array(P))[0] - b) / (4 * s) * w for P, b, s, n in B3]), (p[6] - 2400) / 5000, (p[7] - 480) / 1500, (p[8] - 780) / 1500, p[9] / .3]
if __name__ == "__main__":
    for lab, kf, w in (("k libre", None, 1.0), ("k = 0", 0.0, 1.0), ("k = 0, points x2", 0.0, 2.0)):
        best = None
        for q0 in (np.load("cam330c_1.npy"), np.r_[C3.P3, 0.0], np.load("cam330b.npy")):
            for f0 in (1.0, .6, 1.6):
                p = q0.copy(); c = TU.mean(0); p[6] *= f0; p[3:6] = c + (p[3:6] - c) * f0; p = p if kf is None else p[:9]; xs = np.r_[.1, .1, .1, 10, 10, 10, 500, 200, 200, .2][:len(p)]
                s = least_squares(lambda p: res3(p, w, k=kf), p, loss="soft_l1", f_scale=2.0, x_scale=xs, max_nfev=600)
                if best is None or s.cost < best.cost: best = s
        p = best.x; print("==", lab, "cout %.1f" % best.cost, "pos", p[3:6].round(1), "f, c, k", p[6:].round(2)); r, q = res3(p, det=True, k=kf); print(*[np.round(v, 1).tolist() for v in r], sep="\n   "); print("  ", q); np.save("cam330d_%s.npy" % ("k" if kf is None else "0" if w == 1 else "02"), np.r_[p, 0.0] if kf is not None else p)
