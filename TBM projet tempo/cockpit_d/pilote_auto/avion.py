"""modele de l'avion d'apres les echelons a la main du 24/12 21:05 (0.7.0) ; repere pilote : + = cabrer, + = droite"""
import os, csv, numpy as np
from scipy.optimize import least_squares
np.set_printoptions(linewidth=200, precision=4, suppress=True)
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'enregistreur', 'essais_jeu', 'vol_Rays_TBM_960_Complet_Sons_930_210555.csv')
L = open(F, encoding='utf-8').read().split('\n'); h = L[1].split(','); C = {k: i for i, k in enumerate(h)}; R = [l.split(',') for l in L[2:]]; R = [r for r in R if len(r) == len(h)]
def seq(noms):
    K = [r for r in R if r[0] in noms]; return {k: np.array([float(r[i] or 'nan') for r in K]) for k, i in C.items() if i}
def integre(f, x0, t):
    X = np.empty((len(t), len(x0))); X[0] = x0
    for i in range(1, len(t)):
        dt = t[i] - t[i-1]; k1 = f(X[i-1], i-1); k2 = f(X[i-1] + dt * k1, i); X[i] = X[i-1] + dt * (k1 + k2) / 2
    return X
if __name__ == '__main__':
    for v in (95, 125, 170):
        s = seq(('echelon roulis %d' % v, 'relache roulis %d' % v)); t = s['t'] - s['t'][0]; o = np.r_[True, np.diff(t) > 0]; s = {k: x[o] for k, x in s.items()}; t = t[o]
        if v == 95: print({k: round(float(s[k][0]), 3) for k in s})
        ph = -s['roulis']; p = np.gradient(ph, t); a = s['ail']; print('--- roulis', v, 'Vi', s['ias'].mean().round(), 'manche', s['manche_x'].min(), s['manche_x'].max(), 'ail', a.min(), a.max(), 'taux maxi', p.min().round(1), p.max().round(1))
        mx = s['manche_x']
        def sim(x): return integre(lambda X, i: np.array([X[1], x[0] * X[1] + x[1] * mx[i] + x[2]]), [ph[0], x[3]], t)
        q = least_squares(lambda x: sim(x)[:, 0] - ph, [-4, 200, 0, p[0]], x_scale=[1, 50, 5, 5], max_nfev=40); print('   Lp %.2f  Lm %.1f deg/s2 par manche  c %.2f  -> taux par manche %.1f deg/s ; rms %.2f deg' % (q.x[0], q.x[1], q.x[2], -q.x[1] / q.x[0], q.fun.std()))
        s = seq(('echelon tangage %d' % v, 'relache tangage %d' % v)); t = s['t'] - s['t'][0]; o = np.r_[True, np.diff(t) > 0]; s = {k: x[o] for k, x in s.items()}; t = t[o]
        th = -s['tangage']; al = s['alpha']; qq = np.gradient(th, t); my = s['manche_y']; print('--- tangage', v, 'Vi', s['ias'].mean().round(), 'manche', my.min(), my.max(), 'prof', s['prof'].min(), s['prof'].max(), 'trim', s['trim_p'][0], 'q', qq.min().round(1), qq.max().round(1), 'alpha', al.min(), al.max(), 'signe alpha', np.corrcoef(al, th)[0, 1].round(2))
        n = t < 4
        def sim2(x):   # x = Lalpha, Malpha, Mq, Mm, c1, c2, q0
            return integre(lambda X, i: np.array([X[1], X[2], ][:0] + [X[1], x[1] * (X[2] - al[0]) + x[2] * X[1] + x[3] * (my[i] - my[0]) + x[5], X[1] - x[0] * (X[2] - al[0]) + x[4]]), [th[0], x[6], al[0]], t[n])
        q = least_squares(lambda x: np.r_[sim2(x)[:, 0] - th[n], sim2(x)[:, 2] - al[n]], [1, -6, -3, 100, 0, 0, 0], x_scale=[1, 5, 2, 50, 1, 1, 1], max_nfev=40); x = q.x; w2 = -x[1] - x[2] * x[0]
        print('   Lalpha %.2f Malpha %.2f Mq %.2f Mm %.1f ; pulsation %.2f rad/s amort %.2f ; q permanent par manche %.1f deg/s, alpha/manche %.1f ; rms %.2f deg' % (x[0], x[1], x[2], x[3], np.sqrt(abs(w2)), (x[0] - x[2]) / 2 / np.sqrt(abs(w2)), x[3] * x[0] / w2, x[3] / w2, q.fun.std()))
