from t1 import *
from scipy.optimize import least_squares
M2 = {'865': [(430,617),(465,602),(500,587),(540,571.5),(600,525.5),(635,513),(670,502),(717,487),(763,477.5),(799,467),(847,456)],
      '906': [(822.5,528),(856.6,511.9),(880,503),(899.3,494.8),(929,485.4)],
      '877': [(291.5,409.8),(312,387.3),(344.8,372.9),(369.4,362.7),(389.9,354.5),(410.4,343),(496.5,317.6),(533.4,309.4),(566.2,301.2)]}
P0 = np.array([V(14.95, 1.7, 45.0), V(14.8, 4.6, 46.6), V(14.4, 6.3, 48.2), V(13.6, 7.4, 49.6), V(11.8, 8.4, 50.2), V(9.8, 9.2, 50.8), V(8.4, 9.8, 52.1)])
fixe0 = [V(14.15, -3.0, 38.7), V(14.75, -.9, 41.9)]; fixe1 = [V(7.95, 10.6, 53.9)]
def courbe(x): return PA.souple(fixe0 + list(x.reshape(-1, 3)) + fixe1, .25)
def res(x):
    C = courbe(x); r = []
    for n, L in M2.items():
        q = pr(n, C)[:, :2]
        for u in L:
            d = q - np.array(u); i = int(np.argmin((d ** 2).sum(1))); i = min(max(i, 1), len(q) - 2); t = q[i + 1] - q[i - 1]; t /= np.linalg.norm(t); r.append(float(d[i][0] * t[1] - d[i][1] * t[0]) / 3)
    X = np.vstack([fixe0, x.reshape(-1, 3), fixe1]); return np.r_[r, .30 * (x - P0.ravel()), .45 * np.diff(X, 2, axis=0).ravel()]
s = least_squares(res, P0.ravel()); X = s.x.reshape(-1, 3); print('residus px', (np.array(res(s.x))[:25] * 3).round(1)); print([(round(a, 2), round(b, 2), round(-3.85 - c, 2)) for a, b, c in X])
C = courbe(s.x); L = [(C, .62, M), (RD, .62, (120, 120, 255))]
pile([trace('865', (400, 420, 900, 640), 3, L, 'a.jpg'), trace('906', (720, 400, 1147, 560), 3, L, 'a.jpg'), trace('877', (230, 220, 640, 460), 3, L, 'a.jpg'), trace('892', (200, 60, 1000, 560), 2, L, 'a.jpg')], 'T2.jpg')
