import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from cam330b import *; from croix import croise, ray as ray0
    import cam980 as C9
print("position t980", C9._p[3:6].round(1), "f", C9._p[6:].round(0))
L = [("PULL bout droit ext", (467, 675), (117, 707), (796, 658)), ("PULL bout droit int", (459, 678), (93, 723), (775, 664)), ("PULL limite ext", (446, 640), (40, 655), (757, 585)), ("HOLD sommet ext", (480, 668), (173, 691), (890, 596)), ("HOLD bout droit", (496, 711), (240, 770), (932, 660)), ("bouton", (478, 706), (172, 772), (865, 684)), ("bouche", (571, 702), (405, 748), (1166, 583))]
B2 = []
for n, a, b, c in L: P, e = croise(_980=a, _hls=c); B2.append((P, b, 1.0 if n != "bouche" else 1.6)); print(n, P.round(2), e)
B2.append((np.array([20.24, -10.27, -125.74]), (180, 1512), 1.5))
def res2(p, w=1.0, wt=1.0, det=False):
    r = res(p, True)[:3]; q = [np.round(pj(p, np.array(P))[0] - b, 1) for P, b, _ in B2]
    if det: return r + q
    return np.r_[r[0] / 3 * wt, r[1] / 3 * wt, r[2] / 5 * wt, np.concatenate([(pj(p, np.array(P))[0] - b) / (4 * s) * w for P, b, s in B2]), (p[6] - 2400) / 3000, (p[7] - 480) / 900, (p[8] - 780) / 900, p[9] / .3]
for w in (1.0, 2.0):
    best = None
    for q0 in (np.r_[C3.P3, 0.0], np.load("cam330b.npy")):
        for f0 in (1.0, .6, 1.6):
            p = q0.copy(); c = TU.mean(0); p[6] *= f0; p[3:6] = c + (p[3:6] - c) * f0
            s = least_squares(lambda p: res2(p, w), p, loss="soft_l1", f_scale=2.0, x_scale=np.r_[.1, .1, .1, 10, 10, 10, 500, 200, 200, .2], max_nfev=600)
            if best is None or s.cost < best.cost: best = s
    p = best.x; print("w", w, "cout %.1f" % best.cost, "pos", p[3:6].round(1), "f, c, k", p[6:].round(2)); print(*[np.round(v, 1).tolist() for v in res2(p, det=True)], sep="\n   "); np.save("cam330c_%d.npy" % w, p)
