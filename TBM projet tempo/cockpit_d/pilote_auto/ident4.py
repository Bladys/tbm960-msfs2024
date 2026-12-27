from donnees import *
from scipy.optimize import least_squares
np.set_printoptions(linewidth=200, precision=4, suppress=True)
def R2(y, r): return 1 - r.var() / y.var()
def pb(x, T, x0, dt):
    y = np.empty_like(x); y[0] = x0
    for i in range(1, len(x)): y[i] = y[i-1] + (x[i] - y[i-1]) * min(1, dt[i] / T)
    return y
d = lit('v6'); t = d['t']; dt = np.gradient(t); w = .12
th, q = liss(t, -d['PLANE PITCH DEGREES'], w); tr = d['ELEVATOR TRIM POSITION']; fd = -d['AUTOPILOT FLIGHT DIRECTOR PITCH']; e = fd - th; de = -q
m = (t > .2) & (t < 26.7); T0 = t - t[0]
def essai(nom, f, p0):
    s = least_squares(lambda p: (f(p) - tr)[m], p0, x_scale=np.maximum(np.abs(p0), .05)); print('%-40s' % nom, s.x, 'R2 %.4f rms %.4f' % (R2(tr[m], s.fun), s.fun.std())); return s.x
# trim (degres) = c0 + passe bas( D.de/dt ) + I.t (erreur bornee) [+ P.e]
essai('taux filtre + rampe', lambda p: p[0] + pb(p[1]*de, abs(p[2])+.02, p[1]*de[0], dt) + p[3]*T0, [2.1, 1, 1., -.03])
essai('taux filtre + taux + rampe', lambda p: p[0] + pb(p[1]*de, abs(p[2])+.02, p[1]*de[0], dt) + p[3]*T0 + p[4]*de, [2.1, 1, 1., -.03, .1])
essai('idem + P.e', lambda p: p[0] + pb(p[1]*de, abs(p[2])+.02, p[1]*de[0], dt) + p[3]*T0 + p[4]*de + p[5]*e, [2.1, 1, 1., -.03, .1, 0.])
essai('taux filtre + P.e + I.int(e)', lambda p: p[0] + pb(p[1]*de, abs(p[2])+.02, p[1]*de[0], dt) + p[3]*np.cumsum(e*dt) + p[4]*de + p[5]*e, [2.1, 1, 1., 0., .1, 0.])
# roulis v6 et v5 : meme forme, aileron en fraction
for n, a0, b0 in (('v6', .2, 26.7), ('v5', 14, 41), ('v5', 41, 53.7), ('v5', 4, 53.7)):
    d = lit(n); t = d['t']; dt = np.gradient(t); ph, p_ = liss(t, -d['PLANE BANK DEGREES'], w); a = d['AILERON POSITION']; fd = -d['AUTOPILOT FLIGHT DIRECTOR BANK']; e = fd - ph; m = (t > a0) & (t < b0); T0 = t - a0; tr = a
    print(n, a0, b0)
    f1 = lambda p: p[0] - pb(p[1]*p_, abs(p[2])+.02, p[1]*p_[0], dt) + p[3]*T0
    essai('  taux filtre + rampe', f1, [.05, .01, .5, 0.])
    essai('  + P.e', lambda p: f1(p) + p[4]*e, [.05, .01, .5, 0., 0.])
