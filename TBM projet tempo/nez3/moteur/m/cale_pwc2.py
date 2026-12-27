import numpy as np
W = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/'
exec(open(W + 'nez3/moteur/m/cale_pwc.py').read().split('vq = np.load')[0])
VUES['d'].pop('C1')
def res1(c, n, s, detail=False):
    V = VUES[n]; r = []; D_ = {}
    for k, P in V.items():
        if k == 'taille': continue
        X = port_({'g': 1, 'd': -1}[n], s['port'], RAY['port']) if k == 'port' else cercle(s[k], RAY[k]); a = dist(P, X, c, V['taille']); r.append(a * PDS[k]); D_[k] = round(float(np.sqrt((a ** 2).mean())), 1)
    return D_ if detail else np.concatenate(r)
s0 = {**S0, 'bride0': 0.0}; vq = np.load(W + 'relecture_nez/moteur/camq.npy'); out = {}
for n, L in (('g', [(90 - y, D) for y in (0, 6, 10) for D in (1.8, 3)]), ('d', [(-90 + y, D) for y in (0, 6, 12) for D in (1.8, 3)]), ('q', [None])):
    best = None
    for a in L:
        if n == 'q': c0 = vq[:7]
        else:
            y, D = a; sc = 42 if n == 'g' else 46; c0 = [sc * D * 100 / 1000, np.radians(y), 0, 0, -41 if n == 'g' else 33, 8 if n == 'g' else 6, D]
        r = least_squares(res1, c0, args=(n, s0), x_scale=[1, .1, .1, .05, 5, 5, .5], loss='soft_l1', f_scale=3, max_nfev=300)
        if best is None or r.cost < best.cost: best = r
    c = best.x; out[n] = c; print(n, round(best.cost, 1), 'f %.0f lacet %.1f tangage %.1f roulis %.1f tx %.1f ty %.1f D %.0f' % (c[0] * 1000, *np.degrees(c[1:4]), *c[4:6], c[6] * 100), res1(c, n, s0, True))
# puis ensemble, stations libres
def resj(v):
    s = dict(zip(NS, v[21:])); s['bride0'] = 0.0
    return np.concatenate([res1(v[7 * i:7 * i + 7], n, s) for i, n in enumerate(('g', 'd', 'q'))] + [(v[21:] - np.array(list(S0.values()))) * .5, [(v[21] - .53) * 20]])
r = least_squares(resj, np.r_[out['g'], out['d'], out['q'], list(S0.values())], x_scale=np.r_[np.tile([1, .1, .1, .05, 5, 5, .5], 3), np.full(len(NS), .3)], loss='soft_l1', f_scale=3, max_nfev=400); v = r.x
s = dict(zip(NS, v[21:])); s['bride0'] = 0.0; print('ensemble', round(r.cost, 1), {k: round(float(x), 2) for k, x in s.items()})
for i, n in enumerate(('g', 'd', 'q')): c = v[7 * i:7 * i + 7]; print(n, 'f %.0f lacet %.1f tangage %.1f roulis %.1f tx %.1f ty %.1f D %.0f' % (c[0] * 1000, *np.degrees(c[1:4]), *c[4:6], c[6] * 100), res1(c, n, s, True))
np.save(W + 'nez3/moteur/m/cams_pwc.npy', v)
