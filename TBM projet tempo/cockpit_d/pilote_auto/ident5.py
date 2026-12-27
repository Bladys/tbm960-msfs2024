"""loi de roulis du jeu : ail = I + passe-bas( Kp.(p_voulu - p) ), p_voulu = k.erreur bornee a pmax ; v5 et v6 ensemble"""
from donnees import *
from scipy.optimize import least_squares
from scipy.signal import lfilter
np.set_printoptions(linewidth=200, precision=4, suppress=True)
h = .02
def pb(x, T): b = h / (T + h); return lfilter([b], [1, b - 1], x, zi=[x[0] * (1 - b)])[0]
S = []
for n, a0, b0 in (('v5', 4.5, 41.5), ('v5', 41.5, 53.6), ('v6', .3, 26.6)):
    d = lit(n); t = np.arange(a0, b0, h); g = lambda k: np.interp(t, d['t'], d[k]); ph = -g('PLANE BANK DEGREES')
    p = np.gradient(np.convolve(np.pad(ph, 6, mode='edge'), np.ones(13) / 13, 'valid'), h); fd = -g('AUTOPILOT FLIGHT DIRECTOR BANK')
    S.append((n, ph, p, fd - ph, g('AILERON POSITION')))
def loi(x, s, j):
    n, ph, p, e, a = s; pc = np.clip(x[1] * e, -abs(x[2]), abs(x[2])); return x[4 + j] + pb(x[0] * (pc - p), abs(x[-1]) + .02) + x[3] * np.cumsum(pc - p) * h
f = lambda x: np.concatenate([(loi(x, s, j) - s[4])[::4] for j, s in enumerate(S)])
for x0 in ([.012, .3, 3, 0., .05, .05, .06, 1.], [.02, 1., 3, 0., .05, .05, .06, .3], [.012, .1, 6, 0., .05, .05, .06, .3]):
    s = least_squares(f, x0, x_scale=[.01, .2, 2, .001, .05, .05, .05, .5], max_nfev=200); print('Kp %.4f k %.3f pmax %.2f Ki %.5f C %.4f %.4f %.4f tau %.2f' % tuple(s.x), 'rms', [round(float((loi(s.x, z, j) - z[4]).std()), 5) for j, z in enumerate(S)], 'R2', [round(float(1 - (loi(s.x, z, j) - z[4]).var() / z[4].var()), 3) for j, z in enumerate(S)])
