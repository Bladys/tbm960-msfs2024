"""Axe de la tubulure droite : ajuste sur N961PG, trois images de la video et (poids faible) la vue de dessus officielle."""
from droit_tube import *
_N = np.array([(720, 203), (800, 200), (900, 199), (950, 200), (1050, 209), (1075, 228), (1095, 262), (1110, 300), (1120, 350), (1118, 395), (1105, 425), (1080, 450), (1050, 466), (1000, 484), (950, 493), (900, 494), (850, 492), (750, 486)], float)      # naca_pg.jpg
PG = proj("n961pg", np.array([sk(37 - x / 44 - .3, 8 - y / 44 - .2) for x, y in _N]))
G = np.array(PC.AXE_ECH); Lg = np.r_[0, np.cumsum(np.hypot(*np.diff(G[:, :2], axis=0).T))]
U = (.38, 2.2)
def axe(p, bout=34.0):
    xb, sb, ph, h0, h1, y0, y1 = p[:7]; A = G[:3, :2]; a = G[2, :2]; t0 = norme(G[3, :2] - G[1, :2]); b = np.array([xb, sb]); t1 = np.array([math.sin(ph), math.cos(ph)]); u = np.linspace(0, 1, 7)[1:, None]
    B = (1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * (a + h0 * t0) + 3 * u ** 2 * (1 - u) * (b - h1 * t1) + u ** 3 * b; D = np.array([b + t1 * d for d in np.arange(2.5, 60, 2.8) if (b + t1 * d)[1] < bout + 1]); X = np.vstack([A, B, D])
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; f = np.clip((L - Lg[2]) / 6, 0, 1); y = np.interp(L, Lg, G[:, 2]) + f * y0 + y1 * np.maximum(L - 11, 0); return [(x, s, h) for (x, s), h in zip(X, y)]
def sect(p): kx, ky = p[7:9]; return ([0, 1, 7, 11, 20], [4.45, 4.42, 4.0 * kx, 3.92 * kx, 3.87 * kx]), ([0, 1, 7, 11, 16, 22, 28], [4.45, 4.42, 3.6 * ky, 3.36 * ky, 3.22 * ky, 3.14 * ky, 2.92 * ky])
def coupe_peau(B):
    """Garde la partie des anneaux (cote droit) hors de la peau : |x| > 13.65 + .25 (s - 9.3)."""
    out = []
    for r in B:
        h = np.abs(r[:, 0]) - 13.65 - .25 * (A_S - r[:, 2] - 9.3); k = h > 0
        if k.sum() < 3: continue
        if k.all(): out.append(r); continue
        P = []
        for i in range(len(r)):
            j = (i + 1) % len(r)
            if k[i]: P.append(r[i])
            if k[i] != k[j]: P.append(r[i] + (r[j] - r[i]) * h[i] / (h[i] - h[j]))
        out.append(np.array(P))
    return out
_TH = np.linspace(0, 2 * np.pi, 120, endpoint=False); _DIR = np.stack([np.cos(_TH), np.sin(_TH)])
def ecart_v(RR, M, g=4):
    """distance signee a l'union des enveloppes convexes de g anneaux successifs (fonction d'appui)"""
    H = np.array([(r @ _DIR).max(0) for r in RR]); H = np.array([H[i:i + g].max(0) for i in range(max(len(H) - g + 1, 1))]); return ((np.asarray(M) @ _DIR)[:, None] - H[None]).max(2).min(1)
def res3(p, tout=False):
    A = anneaux(axe(p), *sect(p)); B = A * [-1, 1, 1]; o = {}
    C = coupe_peau(B); o["pg"] = ecart_v([proj("n961pg", r) for r in C], PG) / 14.4
    for im in IM:
        q = np.array(Q[im]); R = [cam(q, r)[0] for r in C]; M = np.array(DESSUS[im][1:] + DESSOUS[im][1:]); o[im] = ecart_v(R, M) / 31.
    pl = plan_an(A); o["plan_dehors"] = ecart_v(list(pl), dep(DEH_D[5:], U)); o["plan_bas"] = ecart_v(list(pl), dep(BAS_D, U))
    if tout: return {k: v.round(2).tolist() for k, v in o.items()}
    w = dict(pg=1.0, d1=.7, d2=.7, d4=.7, plan_dehors=.8, plan_bas=.8); r = np.concatenate([v * w[k] for k, v in o.items()]); reg = [(p[7] - 1) * 3, (p[8] - .95) * 3, p[5] * .3, p[6] * 3, (p[3] - 4) * .02, (p[4] - 4) * .02]; return np.r_[r, reg]
def dep(P, u): return np.stack([P[:, 0] + u[0], P[:, 1] + u[1]], 1)
if __name__ == "__main__":
    m = np.array([[14.0, 20], [22.5, 24.4], [23.5, 27.1]]); B = None
    for xb, sb, ph in ((20.5, 20.0, .42), (19.5, 18.5, .35), (21.5, 22.0, .40)):
        s = least_squares(res3, [xb, sb, ph, 4, 4, 0, 0, 1, .95], loss="soft_l1", f_scale=.25, x_scale=[1, 1, .1, 1, 1, .3, .02, .05, .05], max_nfev=80)
        if B is None or s.cost < B.cost: B = s
        print("cout %.3f" % s.cost, s.x.round(3), "angle %.1f" % np.degrees(s.x[2]))
    p = B.x
    for k, v in res3(p, True).items(): print(k, v)
    print("axe", [tuple(np.round(q, 2)) for q in axe(p)]); np.save("droit_fit.npy", p)
