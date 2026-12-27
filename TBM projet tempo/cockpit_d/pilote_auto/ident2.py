from donnees import *
np.set_printoptions(linewidth=200, precision=4, suppress=True)
def reg(y, X, noms, m):
    A = np.column_stack(X)[m]; c, *_ = np.linalg.lstsq(A, y[m], rcond=None); r = y[m] - A @ c
    print('   ' + ' '.join('%s=%.5f' % z for z in zip(noms, c)), ' R2=%.3f rms=%.5f' % (1 - r.var() / y[m].var(), r.std())); return c
w = .15
for n, plages in (('v5', ((4, 14), (14, 41), (41, 55), (4, 55))), ('v6', ((.3, 26),)), ('v4', ((1, 35),)), ('v3', ((.3, 7),))):
    d = lit(n); t = d['t']; print('=====', n, t[-1])
    ph, p = liss(t, -d['PLANE BANK DEGREES'], w); _, pd = liss(t, p, w); a, da = liss(t, d['AILERON POSITION'], w); fd = -d['AUTOPILOT FLIGHT DIRECTOR BANK']; e = fd - ph; u = np.ones_like(t)
    for k in np.arange(0, t[-1], 2 if n != 'v3' else .5):
        i = np.argmin(abs(t - k)); print('%5.1f phi %7.2f ordre %6.1f p %6.2f pd %6.2f ail %.4f da %.4f Vi %.0f' % (t[i], ph[i], fd[i], p[i], pd[i], a[i], da[i], d['AIRSPEED INDICATED'][i]))
    for (x, y) in plages:
        m = (t > x) & (t < min(y, t[-1] - .3)); print('  plage', x, y)
        reg(a, [e, p, u], ['e', 'p', '1'], m); reg(da, [e, p, u], ['e', 'p', '1'], m); reg(da, [e, p, pd, u], ['e', 'p', 'pd', '1'], m); reg(da, [p, pd, u], ['p', 'pd', '1'], m)
