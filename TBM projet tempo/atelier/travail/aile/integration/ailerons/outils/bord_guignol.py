# profil avant du guignol du compensateur (a, hauteur en mm sous la peau) -> repere de la tige 1 au neutre et a +14 : y (vers la peau), z (vers le verin), pour l'ecarter du bloc de la chape (z .44 a .61, |y| < .14) et de la tige (|y| < .072 au-dela)
import sys; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
x = 203.83; M = K._repere_tige(K.BOULONS[0], K.GUIDES[0], K.DIR_TAB)
def normale(a): h = .02; P = lambda u, v: np.array([u, G.y_bas(u, v), v], float); n = np.cross(P(x, a + h) - P(x, a - h), P(x + h, a) - P(x - h, a)); n = n / np.linalg.norm(n); return P(x, a), n if n[1] < 0 else -n
def montre(L):
    for t in (0, 14):
        T = np.linalg.inv(K.pose_tige(0, t) @ M) @ G.matrice(G.TAB_I, G.TAB_E, t); print("tab %+d :" % t, "  ".join("(%.2f, %g mm) y %.2f z %.2f" % (a, h, *(T @ np.r_[normale(a)[0] + normale(a)[1] * h / 25.4, 1])[[1, 2]]) for a, h in L))
print("actuel"); montre([(-177.80, 2), (-177.98, 4), (-178.13, 7), (-178.15, 17.5), (-178.26, 21.8), (-178.45, 23.6)])
print("nouveau"); montre([(-177.80, 1), (-177.98, 2.2), (-178.13, 4), (-178.22, 9), (-178.27, 17.5), (-178.34, 21.0), (-178.48, 22.6)])
