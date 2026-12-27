from boucle import *
CAS = ((120, 3000), (160, 8000), (200, 10000), (266, 10000), (170, 28000), (200, 28000))
def entre(R, c, b): f = np.nonzero(abs(R[:, 2] - c) > b)[0]; return R[f[-1], 0] if len(f) else 0.
def ligne(f, x0, c, b, T): R = f(); s = np.sign(c - x0); return entre(R, c, b), max(0, (s * (R[:, 2] - c)).max()), abs(R[int(-5 / h):, 2] - c).max()
if __name__ == '__main__':
    print('TANGAGE de 7,7 a 0, compensateur decale de 2,5 deg au depart : temps a +-0,5 deg / depassement / ecart 25-30 s ; puis pire cas (effet x0,5 a x2, retard 1 a 2,5 s, k 0,5 a 2)')
    for pid in ((1, .01, 2), (2, .1, 4), (2, .5, 4), (2, 1, 4), (3, 1, 6), (3, 2, 6), (4, 2, 8), (5, 3, 10)):
        A = np.array([ligne(lambda: vol_p(pid, 0., 30, v, a, th0=7.7, I0=2.5), 7.7, 0, .5, 30) for v, a in CAS]); W = np.array([ligne(lambda: vol_p(pid, 0., 30, v, a, th0=7.7, I0=2.5, kt=kt, tau=ta, k=k), 7.7, 0, .5, 30) for v, a in ((120, 3000), (266, 10000), (200, 28000)) for kt in (.5, 2) for ta in (1., 2.5) for k in (.5, 2.)])
        B = np.array([ligne(lambda: vol_p(pid, 5., 30, v, a), 0, 5, .5, 30) for v, a in CAS]); print(pid, ' '.join('%.0f/%.1f/%.1f' % tuple(x) for x in A), '| pire %.0f/%.1f/%.1f' % tuple(W.max(0)), '| echelon 5 deg equilibre', ' '.join('%.1f/%.1f' % tuple(x[:2]) for x in B))
    print('ROULIS de 0 a 25 : idem a +-1 deg ; besoin 0,05 d aileron non compense')
    for pid in ((1, .001, 1), (1.5, .1, 1), (1.5, .3, 1), (2, .5, 1), (2, 1, 1), (3, 1, 1), (4, 2, 1)):
        A = np.array([ligne(lambda: vol_r(pid, 25., 30, v, a, besoin=.05), 0, 25, 1, 30) for v, a in CAS]); W = np.array([ligne(lambda: vol_r(pid, 25., 30, v, a, besoin=.05, kt=kt, tau=ta, k=k), 0, 25, 1, 30) for v, a in ((120, 3000), (266, 10000), (200, 28000)) for kt in (.5, 2) for ta in (.05, 1.) for k in (.5, 1.5)])
        print(pid, ' '.join('%.0f/%.1f/%.1f' % tuple(x) for x in A), '| pire %.0f/%.1f/%.1f' % tuple(W.max(0)), '| taux maxi %.1f' % max(abs(vol_r(pid, 25., 30, v, a, besoin=.05)[:, 3]).max() for v, a in CAS))
