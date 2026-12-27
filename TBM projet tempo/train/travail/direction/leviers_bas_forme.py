"""Niveaux reels des bouts des leviers 15000 et 12000 : quatre photos, ellipses des alesages et des rotules, dimensions communes. Repere local : axe du moyeu, x = +X, z = Z, y au-dessus du bas du moyeu."""
from sup import *
A = np.linspace(0, 2 * np.pi, 73)
def ell(c, r, y, q):                                    # extremes de l'image d'un cercle horizontal : gauche, droite, haut, bas
    p = proj(np.stack([c[0] + r * np.cos(A), np.full(73, y), c[1] + r * np.sin(A)], 1), q); return np.array([p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()])
N = ["H", "rb", "rr", "h15", "b15", "hav", "bav", "h2", "b2", "l2", "a2", "wL", "s"]; P0 = [1.28, .32, .45, .69, .31, .66, .33, 1.19, .91, 4.35, 120., .74, .25]; S0 = [.15, .03, .05, 1., 1., 1., 1., 1., 1., .15, 4., .05, .15]
# h.. : dessus de la rotule, b.. : dessous ; s : saillie du manchon
def res(v, brut=False):
    H, rb, rr, h15, b15, hav, bav, h2, b2, l2, a2, w, s = v[24:]; a = np.radians(90 + a2); c2 = (l2 * np.cos(a), l2 * np.sin(a)); q = [v[i:i + 6] for i in (0, 6, 12, 18)]; o = (0, 0); f = (0, 4.5); R = []
    def e(c, r, y, k, m, p=1.0): R.append((ell(c, r, y, q[k]) - np.array(m)) * p)
    def pt(P, k, m, p=1.0): R.append((proj([P], q[k])[0] - np.array(m)) * p)
    e(o, rb, H, 0, (123.3, 221.8, 288.1, 394.4), .3); e(f, rr, h15, 0, (736.4, 863.5, 287.8, 408.8)); pt((0, h15 + s, 4.5), 0, (804.2, 349.8))
    for x, z, m in ((w, -.75, (65.9, 235.9)), (w, .76, (280.7, 236.7)), (-w, -.75, (66.4, 444.1)), (-w, .76, (280.7, 449.9))): pt((x, H, z), 0, m)
    e(o, rb, 0, 1, (149, 253.9, 309.7, 406), .5); e(f, rr, b15, 1, (751.8, 863.2, 318.9, 435.4)); pt((0, b15 - s, 4.5), 1, (813, 384.8))
    for x, z, y, m in ((-w, -.75, 0, (78.7, 260.9)), (w, -.75, 0, (91, 457.1)), (-w, -.75, H, (95.9, 231)), (-w, .76, H, (299.5, 233))): pt((x, y, z), 1, m)
    e(o, rb, H, 2, (398.4, 463.1, 190.5, 256.8)); e(f, rr, hav, 2, (800.8, 881.9, 370.6, 446.4)); e(c2, rr, h2, 2, (57.5, 133.9, 428.9, 512.3)); pt((0, hav + s, 4.5), 2, (841.5, 405.4)); pt((c2[0], h2 + s, c2[1]), 2, (92.6, 471.1))
    e(o, rb, 0, 3, (475.7, 542, 198.8, 265.8)); e(f, rr, bav, 3, (39, 129.2, 424.1, 507.7)); e(c2, rr, b2, 3, (802.5, 886.1, 407.9, 486.8)); pt((0, bav - s, 4.5), 3, (79.5, 473.6)); pt((c2[0], b2 - s, c2[1]), 3, (846.7, 447.3))
    r = np.concatenate(R); return r if brut else np.r_[r, (v[24:] - P0) / np.array(S0)]
if __name__ == "__main__":
    best = None; rng = np.random.default_rng(3)
    for k in range(int(sys.argv[1]) if len(sys.argv) > 1 else 14):
        r = rng.uniform(0, 360, 4); inc = rng.uniform(-.4, .4, (4, 2)); v0 = np.concatenate([decale((inc[i, 0], (1, -1, 1, -1)[i], inc[i, 1]), (0, .6, 2) if i < 2 else (-1.5, .6, .8), 8 if i < 2 else 10, r[i]) for i in range(4)] + [np.array(P0)])
        try: s = least_squares(res, v0, loss="soft_l1", f_scale=2, max_nfev=120)
        except Exception: continue
        if best is None or s.cost < best.cost: best = s; print(k, "cout %.1f" % s.cost, flush=True)
    s = least_squares(res, best.x, loss="soft_l1", f_scale=2, max_nfev=200); J = s.jac; C = np.linalg.pinv(J.T @ J); sg = np.sqrt(np.diag(C)); print("cout final %.1f" % s.cost)
    for i, n in enumerate(N): print("  %-4s %.3f +- %.3f" % (n, s.x[24 + i], sg[24 + i]))
    r = res(s.x, True); print("residu quadratique moyen %.2f px, max %.1f" % (np.sqrt((r ** 2).mean()), np.abs(r).max())); print(np.round(r, 1).tolist())
    for i in range(4): print("camera", i, np.round(centre(s.x[6 * i:6 * i + 6]), 2))
    np.savez(D + "leviers_bas.npz", v=s.x, noms=N)
