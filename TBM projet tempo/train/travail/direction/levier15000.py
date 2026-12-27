"""Forme du levier 15000 par les deux vues : inconnues communes, echelle donnee par l'entraxe 4,50. Repere : axe du moyeu, x = +X, z = Z, y = Y au-dessus du bas du moyeu."""
from sup import *
N = ["w", "wb", "z0", "z1", "z2", "H", "yA", "yB", "hr", "zr", "zc", "r", "R"]; P0 = [.74, .72, .75, .76, .35, 1.28, .69, .31, .85, 3.70, 3.5, .33, .70]; S0 = [.05, .05, .05, .05, .08, .10, .25, .25, .25, .1, .1, .02, .05]
def pts(p):
    d = dict(zip(N, p)); w, wb, z0, z1, z2, H, yA, yB, hr, zr, zc, r, R = p
    a = [((w, H, -z0), (65.9, 235.9)), ((w, H, z1), (280.7, 236.7)), ((-w, H, -z0), (66.4, 444.1)), ((-w, H, z1), (280.7, 449.9)), ((0, H, r), (221.8, 339.3)), ((r, H, 0), (172.1, 288.1)), ((wb, hr, zr), (689, 251.5)), ((-wb, hr, zr), (686, 442)),
         ((0, yA, 4.5), (799.9, 348.3)), ((0, yA, 4.5 + R), (902.6, 349)), ((R, yA, 4.5), (800, 253.2)), ((-R, yA, 4.5), (800, 442.9)), ((wb, yA, zr + .03), (692, 253.8))]
    b = [((-w, 0, -z0), (78.7, 260.9)), ((w, 0, -z0), (91, 457.1)), ((-w, 0, z2), (249.6, 261)), ((w, 0, z2), (246.7, 450.5)), ((0, 0, 0), (201.5, 358)), ((0, 0, r), (253.9, 358.6)), ((-w, H, -z0), (95.9, 231)), ((-w, H, z1), (299.5, 233)),
         ((-wb, yB, zc), (695.6, 285)), ((wb, yB, zc), (677.5, 472)), ((-wb, hr, zr), (662, 263.8)), ((-wb, yA, zr + .03), (682, 268.2)), ((-R, yA, 4.3), (745, 268.6)), ((-R, yB, 4.4), (770, 285)), ((0, yB, 4.5), (807.5, 377)), ((0, yB, 4.5 + R), (895.2, 384)), ((R, yB, 4.5), (790, 470.5))]
    return a, b
def res(v, brut=False):
    a, b = pts(v[12:]); r = np.concatenate([(proj([q[0] for q in L], v[i:i + 6]) - np.array([q[1] for q in L])).ravel() for i, L in ((0, a), (6, b))])
    return r if brut else np.r_[r, (v[12:] - P0) / np.array(S0) * 1.0]
if __name__ == "__main__":
    b = None
    for r1 in (0, 90, 180, 270):
        for r2 in (0, 90, 180, 270):
            for inc in (-.4, .4):
                v0 = np.r_[decale((0, 1, 0), (0, 1, 2), 8, r1), decale((inc, -1, 0), (0, .3, 2), 8, r2), P0]; s = least_squares(res, v0, loss="soft_l1", f_scale=2, max_nfev=150)
                if b is None or s.cost < b.cost: b = s
    s = least_squares(res, b.x, loss="soft_l1", f_scale=2, max_nfev=3000); print("cout %.1f" % s.cost); [print("  %-3s %.3f" % (n, x)) for n, x in zip(N, s.x[12:])]
    r = res(s.x, True).reshape(-1, 2); print("residus 00", np.round(r[:13], 1).tolist()); print("residus 01", np.round(r[13:], 1).tolist()); print("cameras", np.round(centre(s.x[:6]), 2), np.round(centre(s.x[6:12]), 2)); np.savez(D + "levier15000.npz", v=s.x)
