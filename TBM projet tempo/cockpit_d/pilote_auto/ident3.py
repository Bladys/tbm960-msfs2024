from donnees import *
from scipy.optimize import least_squares
np.set_printoptions(linewidth=200, precision=4, suppress=True)
d = lit('v6'); t = d['t']; w = .15
th, q = liss(t, -d['PLANE PITCH DEGREES'], w); tr, dtr = liss(t, d['ELEVATOR TRIM POSITION'], w); _, qd = liss(t, q, w)
fd = -d['AUTOPILOT FLIGHT DIRECTOR PITCH']; e = fd - th; dt = np.gradient(t)
def pb(x, T, x0):
    y = np.empty_like(x); y[0] = x0
    for i in range(1, len(x)): y[i] = y[i-1] + (x[i] - y[i-1]) * min(1, dt[i] / T)
    return y
def R2(y, r): return 1 - r.var() / y.var()
m = (t > .4) & (t < 26.3)
def essai(nom, f, p0):
    s = least_squares(lambda p: (f(p) - dtr)[m], p0, x_scale=np.maximum(np.abs(p0), .05)); print('%-46s' % nom, s.x, 'R2 %.3f' % R2(dtr[m], s.fun)); return s.x
essai('a) k(qc-q)-c.qd, qc fixe', lambda p: p[0]*(p[1]-q) - p[2]*qd, [.6, -.2, .2])
essai('b) k(q_lent-q)-c.qd + i', lambda p: p[0]*(pb(q, abs(p[3])+.05, q[0])-q) - p[2]*qd + p[1], [.6, 0, .2, 4])
essai('c) idem + s.e', lambda p: p[0]*(pb(q, abs(p[3])+.05, q[0])-q) - p[2]*qd + p[1] + p[4]*e, [.6, 0, .2, 4, 0.])
essai('d) k(qc-q)-c.qd, qc = h.e borne', lambda p: p[0]*(np.maximum(p[1]*e, -abs(p[3]))-q) - p[2]*qd, [.6, .05, .2, .3])
# le compensateur suit-il l'incidence ou le facteur de charge plutot que le taux ?
al, dal = liss(t, d['INCIDENCE ALPHA'], w); _, dvz = liss(t, d['VERTICAL SPEED'], .3)
A = np.c_[q, qd, al, dal, e, np.ones_like(t)][m]; c, *_ = np.linalg.lstsq(A, dtr[m], rcond=None); print('avec alpha, dalpha', c, R2(dtr[m], dtr[m]-A@c))
print('vitesse maxi du compensateur vue :', abs(dtr[m]).max(), 'deg/s')
