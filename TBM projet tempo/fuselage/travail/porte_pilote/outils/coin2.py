"""table de la paroi au coin arriere bas de l'embrasure : intersection arrondie de l'appui droit et du montant arriere droit, lue le long des normales du contour de la glace"""
from pts25 import *
CV0, LV0 = Q.CV0, Q.LV0; W0 = T._dehors(CV0); W0 = W0 / np.linalg.norm(W0, axis=1, keepdims=True)
i = int(np.abs(LV0[:-1] - 19.0).argmin()); j = int(np.abs(LV0[:-1] - 28.5).argmin()); tb = CV0[i + 1] - CV0[i]; tb /= np.linalg.norm(tb); tr = CV0[j + 1] - CV0[j]; tr /= np.linalg.norm(tr); print("tangentes", tb.round(3), tr.round(3))
def coin(lb, lr, rho, S):
    """ecart w, le long de la normale, du coin arrondi (rayon rho) forme par les droites decalees de lb (appui) et lr (montant)"""
    P, U = CV0[i] + lb * W0[i], CV0[j] + lr * W0[j]; k = np.linalg.solve(np.stack([tb, -tr], 1), U - P); X_ = P + k[0] * tb; ang = math.acos(np.clip(-tb @ tr * -1, -1, 1)); c = X_ - W0[i] * 0
    # centre du conge : a rho des deux droites, cote interieur
    M_ = np.stack([W0[i], W0[j]]); C_ = np.linalg.solve(M_, M_ @ X_ - rho)
    r = []
    for s in S:
        m = int(np.abs(LV0[:-1] - s).argmin()); p, w = CV0[m], W0[m]; t = np.arange(-4, 5, .002); q = p + t[:, None] * w - C_; a, b = q @ W0[i], q @ W0[j]          # dedans si a <= rho, b <= rho, et rond dans le coin
        dedans = np.where((a > 0) & (b > 0), np.hypot(a, b - a * 0) , np.maximum(a, b)); cs = W0[i] @ W0[j]
        # norme exacte dans le secteur du coin
        R_ = np.linalg.norm(q, axis=1); sect = ((q @ tb) > 0) & ((q @ (-tr)) > 0); dd = np.where(sect, R_, np.maximum(a, b)); r.append(float(t[np.nonzero(dd <= rho)[0][-1]]))
    return r
S = [19.6, 20.4, 21.0, 21.6, 22.2, 22.8, 23.2, 23.5, 23.8, 24.1, 24.4, 24.7, 25.0, 25.3, 25.6, 26.2, 26.8]
l, m, c = coin(-.30, -1.38, 1.0, S), coin(0.0, .05, .7, S), coin(.35, .87, .35, S)
print(", ".join("(%.1f, %.2f, %.2f, %.2f)" % (s, x, y, z) for s, x, y, z in zip(S, l, m, c)))
