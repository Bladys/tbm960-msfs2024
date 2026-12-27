f="src/pieces6_prise.py"; s=open("pieces6_prise_avant.txt",encoding="utf-8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r('''FOND = (3, 2) ''','''NAPPE = ((-118.0, -51.0), None)                                                       # x - XC : bouts bas et haut tendus comme une plaque souple entre le coussin et l'ebrasement
FOND = (3, 2) ''')
r('''def _cub(X, A, x):''','''def _plaque(xa, xb, bord, pas=(2.0, 1.5)):
    """ecart D(x, s) entre xa (nul) et xb (la coupe type), le plus lisse possible : energie de courbure la plus variable minimale ; raccords en position, pente et courbure a xa, xb et au depart ; nul mais libre de pente au bord de la glace"""
    c = coupe(); S = c["ks"][-1]; nx, ns = int(round(abs(xb - xa) / pas[0])) + 5, int(round(S / pas[1])) + 1; hx, hs = abs(xb - xa) / (nx - 5), S / (ns - 1); g = np.linspace(0, S, ns); F = np.zeros((nx, ns, 2)); lib = np.zeros((nx, ns), bool); lib[3:-3, 3:-1] = True; F[-3:] = np.stack([np.interp(g, c["g"], c["D0"][:, k]) for k in (0, 1)], 1)
    d = lambda n, k: np.array(np.diff(np.eye(n), k, axis=0)); A = []
    for i in range(4):
        X = d(nx, i) / hx ** i if i else np.eye(nx); Y = d(ns, 3 - i) / hs ** (3 - i) if i < 3 else np.eye(ns); A.append((X.T @ X, Y.T @ Y, (1, 3, 3, 1)[i]))
    li = lib.ravel(); H = sum(w * np.kron(X, Y) for X, Y, w in A); f = F.reshape(-1, 2); f[li] = np.linalg.solve(H[np.ix_(li, li)], -H[np.ix_(li, ~li)] @ f[~li]); return xa - 2 * hx * np.sign(xb - xa), hx * np.sign(xb - xa), hs, f.reshape(nx, ns, 2)


def _lit_plaque(P, x, s):
    x0, hx, hs, F = P; a, b = np.clip((x - x0) / hx, 0, F.shape[0] - 1), np.clip(s / hs, 0, F.shape[1] - 1); i, j = np.clip(a.astype(int), 1, F.shape[0] - 3), np.clip(b.astype(int), 1, F.shape[1] - 3); r = 0
    w = lambda t: np.stack([-t * (1 - t) * (2 - t) / 6, (1 - t * t) * (2 - t) / 2, t * (1 + t) * (2 - t) / 2, -t * (1 - t * t) / 6], 1); wa, wb = w(a - i), w(b - j)
    for p in range(4):
        for q in range(4): r = r + F[i + p - 1, j + q - 1] * (wa[:, p] * wb[:, q])[:, None]
    return r


def _ecart(x, s):
    """D(x, s), mm : coupe type au droit du creux ; aux bouts, plaque souple, ou silhouette _forme() et coupe lissee"""
    c = coupe(); d0 = _cub(c["g"], c["D0"], s); e = _forme(x); w = (1 - e ** np.where(x < XB, *FOND))[:, None]; D = (d0 * (1 - w) + _cub(c["g"], c["D1"], s) * w) * e[:, None]
    for k, n in enumerate(NAPPE):
        if not n: continue
        if ("pl", k) not in _M: _M["pl", k] = _plaque(XC + n[0], XC + n[1], None)
        t = (x - XC - n[1]) * np.sign(n[0] - n[1]); g = (x < XB) if k == 0 else (x >= XB); D[g & (t <= 0)] = d0[g & (t <= 0)]; h = g & (t > 0); D[h] = _lit_plaque(_M["pl", k], x[h], s[h]) if h.any() else 0; D[g & ((x - XC - n[0]) * np.sign(n[0] - n[1]) >= 0)] = 0
    return D


def _cub(X, A, x):''')
r('''e = _forme(x); w = (1 - e ** np.where(x < XB, *FOND))[:, None]; D = (_cub(c["g"], c["D0"], s) * (1 - w) + _cub(c["g"], c["D1"], s) * w) * (e * (v > 1))[:, None]''','''D = _ecart(x, s) * (v > 1)[:, None]''')
i=s.index("    c = coupe(); e = _forme(x); w = (1 - e ** np.where(x < XB, *FOND))[:, None, None]"); j=s.index("\n",i)
s=s[:i]+'''    c = coupe(); x = np.asarray(x, float); g = c["g"][::12]; N = np.stack([np.interp(g, c["sc"], c["N"][:, k]) for k in (0, 1)], 1); S = N + _ecart(np.repeat(x, len(g)), np.tile(g, len(x))).reshape(len(x), len(g), 2); return np.sqrt(((S[:, :, None] - c["nu"][None, None, ::25]) ** 2).sum(3)).min(2).max(1)'''+s[j:]
r("FONDU = (XB + BAS[0] - 2, 0, 0, XB + HAUT_[1] + 2)","FONDU = (XC - 118.0 - 8, 0, 0, XB + HAUT_[1] + 2)")
open(f,"w",encoding="utf-8",newline="\n").write(s)
