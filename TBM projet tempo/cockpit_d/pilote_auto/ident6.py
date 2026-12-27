"""avion en tangage a 148 kt : effet du compensateur, sur v6"""
from donnees import *
from avion import integre
from scipy.optimize import least_squares
np.set_printoptions(linewidth=200, precision=4, suppress=True)
d = lit('v6'); t = np.arange(0, 27, .03); g = lambda k: np.interp(t, d['t'], d[k]); th = -g('PLANE PITCH DEGREES'); al = g('INCIDENCE ALPHA'); tr = g('ELEVATOR TRIM POSITION'); V = g('AIRSPEED INDICATED')
# alpha mesuree prise comme entree (rafales) : dq = Ma.alpha + Mq.q + Mt.trim + c + v.(V-148)
def sim(x):
    X = integre(lambda X, i: np.array([X[1], x[0] * al[i] + x[1] * X[1] + x[2] * (tr[i] - 2) + x[3] + x[5] * (V[i] - 148)]), [th[0], x[4]], t); return X[:, 0]
for mq in (-1.1, -2.):
    s = least_squares(lambda y: (sim([y[0], mq, y[1], y[2], y[3], y[4]]) - th)[::2], [-7, 6, 10, -.1, 0], x_scale=[5, 5, 10, .1, .1], max_nfev=60); y = s.x; print('Mq %.1f : Malpha %.2f Mtrim %.2f deg/s2 par deg, c %.2f, V %.3f ; rms %.3f deg' % (mq, y[0], y[1], y[2], y[4], s.fun.std()), 'par course entiere', y[1] * 15)
