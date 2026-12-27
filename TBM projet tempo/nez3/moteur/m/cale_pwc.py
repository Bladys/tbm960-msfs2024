# calage commun des trois vues officielles (gauche g, trois quarts q, droite d) sur les cercles du moteur ; stations communes, bride d'helice a e = 0
import numpy as np, json
from scipy.optimize import least_squares
W = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/'
src = open(W + 'relecture_nez/moteur/m34.py').read().split('cx, cy = 3009')[0]; exec(src)      # bride, red, C, ann_ar, ann_av : points de la vue q
A = lambda L, ox=0, oy=0: np.array([(x + ox, y + oy) for x, y in L], float)
g = dict(taille=(3449, 1940),
    bride0=A([(20, 344), (20, 400), (20, 456), (20, 510), (20, 569)]), bride1=A([(42, 344), (43, 456), (42, 568)]),
    port=A([(505, 479), (935, 479), (722, 262), (722, 695), (568, 326), (873, 326), (568, 632), (873, 632)]),
    C1=A([(1017, 80), (1024, 110), (1034, 250), (1040, 400), (1040, 560), (1036, 700)]),
    ann_av=A([(352, 150), (366, 300), (370, 450), (368, 600), (360, 715)], 1080), ann_ar=A([(460, 150), (478, 300), (485, 400), (485, 500), (478, 600), (470, 715)], 1080))
d = dict(taille=(3177, 1787),
    bride0=A([(3141.5, 490), (3139, 450), (3131, 420), (3122.5, 395), (3137.5, 535), (3129, 565)]), bride1=A([(3057.5, 495), (3060, 450), (3067.5, 420), (3080, 390), (3060, 545), (3067.5, 575), (3082.5, 600)]),
    red1=A([(2573.5, 500), (2576, 450), (2581.5, 400), (2591, 350), (2603.5, 300), (2617.5, 255), (2635, 215), (2655, 185), (2575, 550), (2580, 600), (2588, 650), (2600, 700)]),
    port=A([(2085, 495), (2519, 505), (2303, 280), (2300, 707)]),
    C1=A([(2008, 437), (2008, 495), (2011.6, 563), (2017, 621), (2025, 679), (2011.6, 379), (2017, 326), (2025, 274)]))
q = dict(taille=(3009, 1693), bride0=bride, red0=red, C1=C, ann_av=ann_av, ann_ar=ann_ar)
VUES = dict(g=g, d=d, q=q)
def rot(y, p, r):
    a, b = np.cos, np.sin
    Ry = np.array([[a(y), 0, b(y)], [0, 1, 0], [-b(y), 0, a(y)]]); Rx = np.array([[1, 0, 0], [0, a(p), -b(p)], [0, b(p), a(p)]]); Rz = np.array([[a(r), -b(r), 0], [b(r), a(r), 0], [0, 0, 1]]); return Rz @ Rx @ Ry
def proj(P, c, taille):
    """c : f/1000, lacet, tangage, roulis, tx, ty, D/100 ; moteur : x gauche, y haut, e arriere"""
    f, yaw, pit, rol, tx, ty, D = c; R = rot(yaw, pit, rol); Q = np.atleast_2d(P) @ R.T; Z = Q[:, 2] + D * 100
    return np.c_[taille[0] / 2 + f * 1000 * (Q[:, 0] + tx) / Z, taille[1] / 2 - f * 1000 * (Q[:, 1] + ty) / Z]
th = np.linspace(-np.pi, np.pi, 721)
cercle = lambda e, R: np.c_[R * np.cos(th), R * np.sin(th), np.full_like(th, e)]
port_ = lambda c, e, R: np.c_[np.full_like(th, c * 9.30), -.55 + R * np.sin(th), e + R * np.cos(th)]
def dist(P, X, c, t):
    u = proj(X, c, t); s = np.linalg.norm(u[None] - P[:, None], axis=2); i = s.argmin(1); j0 = np.clip(i - 1, 0, len(u) - 1); j1 = np.clip(i + 1, 0, len(u) - 1); T = u[j1] - u[j0]; T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; e = P - u[i]; return e[:, 0] * -T[:, 1] + e[:, 1] * T[:, 0]
#  stations communes : bride1, red0, red1, C1, ann_av, ann_ar, port
S0 = dict(bride1=.53, red0=10.25, red1=10.6, C1=23.74, ann_av=33.5, ann_ar=36.3, port=16.5); NS = list(S0); RAY = dict(bride0=2.73, bride1=2.73, red0=7.25, red1=7.36, C1=9.485, ann_av=9.62, ann_ar=9.62, port=5.2); PDS = dict(bride0=1, bride1=1, red0=.6, red1=.7, C1=1, ann_av=.8, ann_ar=.8, port=1)
def res(v, detail=False):
    s = dict(zip(NS, v[21:])); s['bride0'] = 0.0; r = []; D_ = {}
    for i, (n, V) in enumerate(VUES.items()):
        c = v[7 * i:7 * i + 7]
        for k, P in V.items():
            if k == 'taille': continue
            X = port_({'g': 1, 'd': -1}[n], s['port'], RAY['port']) if k == 'port' else cercle(s[k], RAY[k]); a = dist(P, X, c, V['taille']); r.append(a * PDS[k]); D_[(n, k)] = round(float(np.sqrt((a ** 2).mean())), 1)
    if detail: return D_
    return np.concatenate(r + [(v[21:] - np.array(list(S0.values()))) * .4, [(v[21] - .53) * 20]])
vq = np.load(W + 'relecture_nez/moteur/camq.npy')
best = None
for yg in (4, 8):
    for yd in (-5, 5):
        v0 = np.r_[[13.1, np.radians(90 - yg), 0, 0, -41, 0, 3.2], [13.1, np.radians(-90 - yd), 0, 0, 34, 0, 3.0], vq[:7], list(S0.values())]
        # g : on regarde depuis la gauche (x > 0) : axe e vers la droite de l'image ; d : depuis la droite
        try: s = least_squares(res, v0, x_scale=np.r_[np.tile([1, .1, .1, .05, 5, 5, .5], 3), np.full(len(NS), .3)], loss='soft_l1', f_scale=3, max_nfev=300)
        except Exception as ex: print('echec', ex); continue
        print(yg, yd, round(s.cost, 1))
        if best is None or s.cost < best.cost: best = s
v = best.x; print(res(v, True))
for i, n in enumerate(VUES): print(n, 'f %.0f lacet %.1f tangage %.1f roulis %.1f tx %.1f ty %.1f D %.0f' % (v[7 * i] * 1000, *np.degrees(v[7 * i + 1:7 * i + 4]), *v[7 * i + 4:7 * i + 6], v[7 * i + 6] * 100))
print({k: round(float(x), 2) for k, x in zip(NS, v[21:])})
np.save(W + 'nez3/moteur/m/cams_pwc.npy', v)
