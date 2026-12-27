import numpy as np, sys
W = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/'
exec(open(W + 'nez3/moteur/m/cale_pwc2.py').read().split('s0 = {**S0')[0])
v0 = np.load(W + 'nez3/moteur/m/cams_pwc.npy')
# g : bout arriere du moteur (connecteurs du haut), a 67,98 in de la bride ; diametre 18,97 au droit de la bride C : dessus lu a y = 66
FIN = np.array([[-.6, 5.35, 67.98]])
def resj(v, fin=True):
    s = dict(zip(NS, v[21:])); s['bride0'] = 0.0; r = [res1(v[7 * i:7 * i + 7], n, s) for i, n in enumerate(('g', 'd', 'q'))]
    if fin: r.append([(proj(FIN, v[:7], (3449, 1940))[0, 0] - 2830) * 1.0])
    r.append((v[21:] - np.array(list(S0.values()))) * .1); r.append([(v[21] - .53) * 20]); return np.concatenate(r)
r = least_squares(resj, v0, x_scale=np.r_[np.tile([1, .1, .1, .05, 5, 5, .5], 3), np.full(len(NS), .3)], loss='soft_l1', f_scale=3, max_nfev=400); v = r.x
s = dict(zip(NS, v[21:])); s['bride0'] = 0.0; print('ensemble', round(r.cost, 1), {k: round(float(x), 2) for k, x in s.items()})
def centre(c): R = rot(*c[1:4]); return -R.T @ np.array([c[4], c[5], c[6] * 100])
for i, n in enumerate(('g', 'd', 'q')): c = v[7 * i:7 * i + 7]; print(n, 'f %.0f lacet %.1f tangage %.1f roulis %.1f tx %.1f ty %.1f D %.0f' % (c[0] * 1000, *np.degrees(c[1:4]), *c[4:6], c[6] * 100), 'camera', centre(c).round(1), res1(c, n, s, True))
def rayon(n, u):
    i = 'gdq'.index(n); c = v[7 * i:7 * i + 7]; T = VUES[n]['taille']; R = rot(*c[1:4]); d = R.T @ np.array([(u[0] - T[0] / 2) / (c[0] * 1000), -(u[1] - T[1] / 2) / (c[0] * 1000), 1.0]); return centre(c), d / np.linalg.norm(d)
def cyl(n, u, R):
    o, d = rayon(n, u); a = d[0] ** 2 + d[1] ** 2; b = 2 * (o[0] * d[0] + o[1] * d[1]); c = o[0] ** 2 + o[1] ** 2 - R * R; D = b * b - 4 * a * c
    if D < 0: t = -b / 2 / a
    else: t = (-b - np.sqrt(D)) / 2 / a
    return o + d * t
def plan(n, u, e): o, d = rayon(n, u); return o + d * (e - o[2]) / d[2]
np.save(W + 'nez3/moteur/m/cams_pwc3.npy', v)
if __name__ == '__main__':
    f = lambda t, X: print('%-40s x %6.2f y %6.2f e %6.2f  R %5.2f th %6.1f' % (t, *X, np.hypot(X[0], X[1]), np.degrees(np.arctan2(X[1], X[0]))))
    f('voyant centre (g)', cyl('g', (1080 + 1228, 306), 8.95)); f('voyant haut (g)', cyl('g', (1080 + 1224, 180), 9.3)); f('voyant bas (g)', cyl('g', (1080 + 1232, 432), 9.3))
    for t, u in (('ecran 2 bord pres (g)', (1080 + 617, 400)), ('ecran 1 bord pres (g)', (1080 + 277, 400)), ('ecran 3 bord pres (g)', (1080 + 1170, 400))): f(t, cyl('g', u, 11.2 if '2' in t else 9.6 if '1' in t else 10.0))
    f('4 vis anneau (g)', cyl('g', (1080 + 429, 472), 9.7)); f('joint av bord ar (g)', cyl('g', (1080 + 957, 450), 9.1)); f('joint av bord av (g)', cyl('g', (1080 + 922, 450), 9.1))
    f('grille debut (g)', cyl('g', (1080 + 957, 450), 8.55)); f('grille fin (g)', cyl('g', (1080 + 1133, 450), 8.55)); f('joint ar (g) bords', cyl('g', (1080 + 1138, 450), 9)); f('joint ar (g) bords', cyl('g', (1080 + 1165, 450), 9))
    f('bride ar reservoir (g)', cyl('g', (1860 + 545, 500), 8.88)); f('bride ar reservoir av (g)', cyl('g', (1860 + 533, 500), 8.88)); f('bouchon axe base (g)', cyl('g', (1860 + 575, 170), 6.6)); f('bouchon capuchon (g)', cyl('g', (1860 + 598, 125), 7.6))
    f('vanne decharge centre (d)', np.array([-1, 1, 1]) * 0 + (lambda o, d: o + d * ((-8.6 - o[0]) / d[0]))(*rayon('d', (1283, 451))))
    f('P3 centre (g)', plan('g', (1080 + 753, 90), 43) * 0 + (lambda o, d: o + d * ((0 - o[0]) / d[0]))(*rayon('g', (1080 + 753, 90))))
    f('injecteur (g)', cyl('g', (1080 + 212, 375), 9.6)); f('injecteur bas (g)', cyl('g', (1080 + 212, 550), 9.6))
