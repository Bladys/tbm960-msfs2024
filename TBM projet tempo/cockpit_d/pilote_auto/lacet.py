"""roulis hollandais apres un echelon de palonnier, et effet d'un amortisseur de lacet sur la direction"""
from avion import *
for v in (95, 125, 170):
    s = seq(('echelon lacet %d' % v, 'relache lacet %d' % v)); t = s['t'] - s['t'][0]; o = np.r_[True, np.diff(t) > 0]; s = {k: x[o] for k, x in s.items()}; t = t[o]; b = s['beta']; r = s['r']; pal = s['palonnier']; ph = np.radians(-s['roulis']); m = t < 8; t = t[m]
    sg = np.sign(np.corrcoef(np.gradient(np.unwrap(s['cap'][m], period=360), t), r[m])[0, 1]); r = r * sg
    def sim(x): return integre(lambda X, i: np.array([x[0] * X[0] + x[1] * X[1] + x[2] * ph[i] + x[3], x[4] * X[0] + x[5] * X[1] + x[6] * pal[i] + x[7]]), [b[0], r[0]], t)
    q = least_squares(lambda x: (sim(x) - np.c_[b, r][:len(t)]).ravel(), [-.3, -1, 5, 0, 5, -.7, 30, 0], x_scale=[.3, 1, 5, 1, 5, 1, 30, 1], max_nfev=60); x = q.x
    def am(K): e = np.linalg.eigvals([[x[0], x[1]], [x[4], x[5] - K]]); w = abs(e[0]); return round(float(-e[0].real / w), 2), round(float(2 * np.pi / abs(e[0].imag)), 1) if abs(e[0].imag) > 1e-3 else None
    print(v, 'palonnier', pal.min(), pal.max(), 'r', r.min().round(1), r.max().round(1), 'x', x, 'rms %.2f' % q.fun.std(), ' (amortissement, periode) sans', am(0), ' direction = K.r, K en fraction par rad/s : ', {K: am(abs(x[6]) * np.pi / 180 * K) for K in (.25, .5, 1, 2, 4)})
