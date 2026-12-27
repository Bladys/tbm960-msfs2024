from donnees import *
np.set_printoptions(linewidth=200, precision=5, suppress=True)
d = lit('v6'); t = d['t']; w = .15
th, q = liss(t, -d['PLANE PITCH DEGREES'], w); tr, dtr = liss(t, d['ELEVATOR TRIM POSITION'], w)
fd, dfd = liss(t, -d['AUTOPILOT FLIGHT DIRECTOR PITCH'], w); _, qd = liss(t, q, w); al, dal = liss(t, d['INCIDENCE ALPHA'], w)
e = fd - th; _, ddtr = liss(t, dtr, w)
def reg(y, X, noms, m):
    A = np.column_stack(X)[m]; c, *_ = np.linalg.lstsq(A, y[m], rcond=None); r = y[m] - A @ c
    print(' '.join('%s=%.4f' % z for z in zip(noms, c)), ' R2=%.3f rms=%.4f' % (1 - r.var() / y[m].var(), r.std()))
u = np.ones_like(t)
for nom, m in (('tout', (t > .3) & (t < 26.3)), ('0-5', (t > .3) & (t < 5)), ('5-26', (t > 5) & (t < 26.3)), ('5-15', (t > 5) & (t < 15)), ('15-26', (t > 15) & (t < 26.3))):
    print(nom)
    reg(dtr, [q, u], ['q', '1'], m); reg(dtr, [e, q, u], ['e', 'q', '1'], m); reg(dtr, [e, q, qd, u], ['e', 'q', 'qd', '1'], m); reg(dtr, [e, q, qd, dfd, u], ['e', 'q', 'qd', 'dfd', '1'], m)
    for r in (0, .1, .2, .3, .5):
        n = int(r / np.median(np.diff(t))); y = np.roll(dtr, -n); print(' retard', r, end=' '); reg(y, [q, qd, u], ['q', 'qd', '1'], m & (t < 25.5))
print('trim brut', d['ELEVATOR TRIM POSITION'][:12], np.unique(np.round(np.diff(d['ELEVATOR TRIM POSITION'][(t>8)&(t<9)]),4)))
