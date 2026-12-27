"""Points du levier en V et du 15000 remis dans le repere commun, avec les poses de leviers_bas5 : p(photo, px, y) -> (x, z) a la hauteur y ; coin(px dessus, px dessous) -> x, z, y haut, y bas."""
from sup import *
v = np.load(D + "leviers_bas5.npz")["v"]; Q = [(Ro.from_rotvec(v[i:i + 3]).as_matrix(), v[i + 3:i + 6]) for i in (0, 6, 12, 18)]
def pj(P, k): C = np.asarray(P, float) @ Q[k][0].T + Q[k][1]; return np.stack([CX + F * C[..., 0] / C[..., 2], CY + F * C[..., 1] / C[..., 2]], -1)
def p(k, px, y):
    R, t = Q[k]; o = -R.T @ t; d = R.T @ np.array([(px[0] - CX) / F, (px[1] - CY) / F, 1.0]); s = (y - o[1]) / d[1]; q = o + s * d; return q[0], q[2]
def coin(a, b, ka=3, kb=2):
    s = least_squares(lambda q: np.r_[pj([q[0], q[2], q[1]], ka) - a, pj([q[0], q[3], q[1]], kb) - b], [*p(ka, a, 1.0), 1.0, 1.0]); return np.round(s.x, 3), round(float(np.abs(s.fun).max()), 2)
def tri(a, b, ka=3, kb=2):
    s = least_squares(lambda q: np.r_[pj(q, ka) - a, pj(q, kb) - b], [0, 1, 0.]); return np.round(s.x, 3), np.round(s.fun, 1)
if __name__ == "__main__":
    H, rb, rr, t, c, cA, lA, aA, w, s_ = v[24:]; print("H %.3f t %.3f c %.3f cA %.3f lA %.3f aA %.2f" % (H, t, c, cA, lA, aA))
    print("coin bas gauche du bout", coin((245, 553), (705, 503))); print("coin bas droit du bout", coin((95, 553), (833, 496)))
    print("coin du moyeu (dessus)", coin((487.8, 135.9), (438, 126)))
    for n, a, b in (("extremite disque A", (12, 455), (906, 410)),): print(n, coin(a, b))
    for n, a, b in (("axe rotule A (sommets manchon)", (79.5, 473.6), (841.5, 405.4)), ("axe rotule B", (846.7, 447.3), (92.6, 471.1)), ("alesage", (508.9, 232), (430.5, 223.7))): print(n, coin(a, b))
