"""le modele, avec les PID d'origine, refait-il v6 (tangage, roulis) et v5 (roulis) ?"""
from donnees import *
from boucle import *
from scipy.optimize import least_squares
d = lit('v6'); f6 = lambda k, t: np.interp(t, d['t'], -d[k]); T = 26.8
def cp(x): return vol_p((1, .01, 2), lambda t, th, a: f6('AUTOPILOT FLIGHT DIRECTOR PITCH', t), T, 148, 10400, th0=7.75, q0=-.09, I0=x[0], kt=x[1])
def res(x): R = cp(x)[::10]; return R[:, 2] - f6('PLANE PITCH DEGREES', R[:, 0])
for kt in (.5, 1, 1.5):
    s = least_squares(lambda x: res([x[0], kt]), [2.5], diff_step=.01); R = cp([s.x[0], kt]); i = [int(x / h) for x in (5, 10, 15, 20, 26)]; print('tangage v6, kt %.1f I0 %.2f rms %.2f  assiette' % (kt, s.x[0], s.fun.std()), R[i, 2], 'mesure', f6('PLANE PITCH DEGREES', R[i, 0]), 'compens. (variation)', R[i, 4] - R[250, 4], 'mesure', np.interp(R[i, 0], d['t'], d['ELEVATOR TRIM POSITION']) - 2.13)
def cr(x): return vol_r((1, .001, 1), lambda t: f6('AUTOPILOT FLIGHT DIRECTOR BANK', t), T, 148, 10400, ph0=14.55, p0=-.45, I0=x[0])
s = least_squares(lambda x: (lambda R: R[:, 2] - f6('PLANE BANK DEGREES', R[:, 0]))(cr(x)[::10]), [.03], diff_step=.01); R = cr(s.x); i = [int(x / h) for x in (0, 5, 10, 15, 20, 26)]; print('roulis v6, ecart initial %.4f rms %.2f' % (s.x[0], s.fun.std()), R[i, 2], 'mesure', f6('PLANE BANK DEGREES', R[i, 0]))
d5 = lit('v5'); g = lambda k, t: np.interp(t + 14, d5['t'], -d5[k])
def c5(x): return vol_r((1, .001, 1), lambda t: g('AUTOPILOT FLIGHT DIRECTOR BANK', t), 39.5, 135, 9500, ph0=31.7, p0=.83, I0=x[0])
s = least_squares(lambda x: (lambda R: R[:, 2] - g('PLANE BANK DEGREES', R[:, 0]))(c5(x)[::10]), [.03], diff_step=.01); R = c5(s.x); i = [int(x / h) for x in (0, 8, 16, 24, 30, 39)]; print('roulis v5 (14 a 53 s), ecart initial %.4f rms %.2f' % (s.x[0], s.fun.std()), R[i, 2], 'mesure', g('PLANE BANK DEGREES', R[i, 0]))
