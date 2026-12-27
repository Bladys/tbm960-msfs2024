from gaine2 import *
MT = {'865': [(792,754.4),(864,734.3),(931.2,714.1),(1008,690.1),(1056,682.4),(1104,683.9),(1152,690.1),(1190.5,697.3)], '873': [(651.8,665.1),(679,652.1),(706.2,635.8),(750.4,613.7),(777.6,604.5),(804.8,601.5),(832,603.9)], '877': [(639.2,351),(711.2,295.8),(735.2,277.8),(759.2,267.8),(783.2,267)]}
Q0 = np.array([V(16.55, 5.35, 56.6), V(17.05, 6.2, 58.4), V(17.65, 7.1, 60.3), V(17.95, 7.7, 61.3), V(18.25, 8.2, 62.4), V(18.2, 8.6, 63.6), V(17.9, 8.75, 64.8), V(17.5, 9.0, 66.2)])
f1 = [V(17.2, 9.3, 68.5), V(17.2, 9.3, 70.9)]
def co(x): return PA.souple(list(x.reshape(-1, 3)) + f1, .2)
def re_(x):
    C = co(x); r = []
    for n, L in MT.items():
        q = pr(n, C)[:, :2]
        for u in L:
            d = q - np.array(u); i = int(np.argmin((d ** 2).sum(1))); i = min(max(i, 1), len(q) - 2); t = q[i + 1] - q[i - 1]; t /= np.linalg.norm(t); r.append(float(d[i][0] * t[1] - d[i][1] * t[0]) / 3)
    X = np.vstack([x.reshape(-1, 3), f1]); return np.r_[r, .8 * (x - Q0.ravel()), .5 * np.diff(X, 2, axis=0).ravel()]
s2 = least_squares(re_, Q0.ravel()); X2 = s2.x.reshape(-1, 3); print('px', (np.array(re_(s2.x))[:20] * 3).round(1)); print([(round(float(a), 2), round(float(b), 2), round(float(-3.85 - c), 2)) for a, b, c in X2])
# axe du bras inferieur : bords lus sur 865 et 873
