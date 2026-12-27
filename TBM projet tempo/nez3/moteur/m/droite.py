# contours des ecrans cote droit, vue officielle droite : camera d recalee (bride, reducteur, port centre, bride C, anneau de fixation, joint avant)
import numpy as np
W = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/'
exec(open(W + 'nez3/moteur/m/cale_pwc2.py').read().split('s0 = {**S0')[0])
v0 = np.load(W + 'nez3/moteur/m/cams_pwc3.npy')[7:14]
sc = 3177 / 1787
d['C1'] = A([(2008, 437), (2008, 495), (2011.6, 563), (2017, 621), (2025, 679), (2011.6, 379), (2017, 326), (2025, 274)])
d['port'] = d['port']; T = d['taille']
s = dict(bride0=0., bride1=.5, red1=10.55, C1=23.74, port=16.5)
def res(c, detail=False):
    r = []; D = {}
    for k in ('bride0', 'bride1', 'red1', 'C1', 'port'):
        P = d[k]; X = port_(-1, s['port'], RAY['port']) if k == 'port' else cercle(s[k], RAY[k]); a = dist(P, X, c, T); w = .35 if k == 'port' else 1; r.append(a * w); D[k] = round(float(np.sqrt((a ** 2).mean())), 1)
    return D if detail else np.concatenate(r)
best = None
for yaw in (-90, -80, -70, -64):
    for D in (1.6, 2.6, 4):
        c0 = [46 * D * 100 / 1000, np.radians(yaw), 0, 0, 34, 6, D]
        r = least_squares(res, c0, x_scale=[1, .1, .1, .05, 5, 5, .5], loss='soft_l1', f_scale=3, max_nfev=400)
        if best is None or r.cost < best.cost: best = r
c = best.x; print('cout', round(best.cost, 1), res(c, True), 'f %.0f lacet %.1f tangage %.1f roulis %.1f D %.0f' % (c[0] * 1000, *np.degrees(c[1:4]), c[6] * 100))
R_ = rot(*c[1:4]); o = -R_.T @ np.array([c[4], c[5], c[6] * 100]); print('camera', o.round(1))
def plan(u, e):
    q = R_.T @ np.array([(u[0] - T[0] / 2) / (c[0] * 1000), -(u[1] - T[1] / 2) / (c[0] * 1000), 1.0]); return o + q * (e - o[2]) / q[2]
z1 = lambda u, v: (1300 + u / 1.9, v / 1.9); z3 = lambda u, v: (700 + u / 1.9, v / 1.9)
E1 = [z1(*q) for q in ((1250, 160), (1195, 68), (1040, 80), (885, 98), (860, 180), (705, 560), (699, 700), (700, 860), (703, 1010), (735, 1090), (765, 1180), (768, 1300), (765, 1400), (790, 1480), (830, 1570), (870, 1650), (930, 1705), (1000, 1733), (1070, 1712))]
E2 = [z1(*q) for q in ((640, 90), (590, 35), (500, 3), (420, 25), (375, 60), (262, 185), (205, 330), (160, 560), (138, 700), (135, 860), (140, 1010), (155, 1120), (190, 1270), (195, 1390), (212, 1425), (235, 1420), (262, 1350))]
E3 = [z3(*q) for q in ((770, 95), (720, 65), (650, 72), (590, 100), (545, 160), (470, 300), (385, 480), (378, 700), (375, 900), (375, 1100), (380, 1300), (405, 1430), (440, 1530), (500, 1585), (580, 1612), (650, 1622), (745, 1600))]
for n, L, e in (('ecran 1', E1, 31.3), ('ecran 2', E2, 39.1), ('ecran 3', E3, 52.3)):
    print(n, ' '.join('(%.2f,%.2f R%.1f)' % (X[0], X[1], np.hypot(X[0], X[1])) for X in (plan(u, e) for u in L)))
np.save(W + 'nez3/moteur/m/camd.npy', c)
