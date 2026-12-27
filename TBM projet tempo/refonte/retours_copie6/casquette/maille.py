# -*- coding: utf-8 -*-
"""maille.py : maille de jeu de COQ_CASQUETTE, les deux cotes, chacun ajuste a SA paroi PP6 (gorge noire reguliere). Lit bout.npz (forme.py), centre.py, zone.npz (dump.py), casq_avant.npz (uvmes.py : la bosse HOMESAFE est gardee telle quelle). Ecrit maille.npz."""
import sys, numpy as np; from scipy.interpolate import RectBivariateSpline; import centre as C; from forme import K, unit, plan, U0, NU, NV, VERRE
IN = 25.4; b = np.load("bout.npz"); X, v, h = b["X"], b["v"], float(b["h"]); T0 = -U0 / h; Z = np.load("zone.npz")
R, OUV, PROF = 4.5, 1.5, 4.0                                                          # mm : arrondi du bord, largeur de la gorge, profondeur de son fond noir
_sp = [RectBivariateSpline(np.arange(NU + 1), np.arange(NV + 1), X[:, :, k], s=0) for k in range(3)]; vj = lambda j: np.interp(j, np.arange(NV + 1), v)
def base(t, j):
    t, j = np.asarray(t, float), np.asarray(j, float); o = np.zeros((len(t), 3)); g = t >= 0; o[g] = np.stack([s.ev(np.minimum(t[g], NU), j[g]) for s in _sp], 1)
    if (~g).any():
        tt, jj = t[~g], j[~g]; ut, it = np.unique(np.round(tt, 6), return_inverse=True); uj, ij = np.unique(np.round(jj, 6), return_inverse=True); Y = C.f(U0 + ut * h, vj(uj)); o[~g] = Y[it.ravel(), ij.ravel()]
    return o
def normale(t, j):
    e = .02; d = lambda a, b_: (a - b_); a = d(base(np.minimum(t + e, NU - .3), j), base(np.minimum(t - e, NU - .3 - 2 * e), j)); c = d(base(np.minimum(t, NU - .3), np.minimum(j + e, NV)), base(np.minimum(t, NU - .3), np.maximum(j - e, 0))); return -unit(np.cross(a, c))
def signee(P, T_):
    """distance signee (mm) aux triangles, positive cote normales, et normale au point le plus proche"""
    N = unit(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])); D, G = np.full(len(P), 1e3), np.zeros((len(P), 3)); a, ab, ac = T_[:, 0], T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]
    for s in range(0, len(P), 400):
        p = P[s:s + 400, None] - a[None]; d1, d2 = (p * ab).sum(2), (p * ac).sum(2); a11, a12, a22 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1); q = a11 * a22 - a12 ** 2 + 1e-18; u, w = (a22 * d1 - a12 * d2) / q, (a11 * d2 - a12 * d1) / q; dedans = (u >= 0) & (w >= 0) & (u + w <= 1); best = np.where(dedans, np.linalg.norm(p - u[..., None] * ab - w[..., None] * ac, axis=2), 1e9)
        for o, e in ((np.zeros_like(a), ab), (np.zeros_like(a), ac), (ab, ac - ab)): r = p - o; k = np.clip((r * e).sum(2) / ((e * e).sum(1) + 1e-18), 0, 1); best = np.minimum(best, np.linalg.norm(r - k[..., None] * e, axis=2))
        i = best.argmin(1); r_ = np.arange(len(i)); m = best[r_, i]; pro = best <= m[:, None] + 1e-4; g = (p * N).sum(2); g = np.where(pro, g, -1e9); k = g.argmax(1)      # arete saillante du montant : dehors des qu'une des deux faces voit le point
        D[s:s + 400] = m * np.sign(g[r_, k]); G[s:s + 400] = N[k]
    return D * IN, G
TOL = sys.argv[1] if len(sys.argv) > 1 else .30
JC = 27      # couture de grain (deux feuilles : dessous et dessus), sous l'arete de la levre
s_ = lambda x, a, b_: (lambda y: y * y * (3 - 2 * y))(np.clip((np.asarray(x, float) - a) / (b_ - a), 0, 1))
def dist0(P, M):
    g = (P[:, 0] > 19.3) & (P[:, 1] < 20) & (P[:, 2] < -112.6); d, G = np.full(len(P), 99.), np.zeros((len(P), 3)); d[g], G[g] = signee(np.c_[P[g, 0], np.maximum(P[g, 1], 11.98), P[g, 2]], M); k_ = g & (P[:, 1] < 13.2); xp = np.interp(P[:, 1], [11.0, 11.5, 12, 13, 13.3], [22.56, 22.54, 22.53, 22.46, 22.44]); d = np.where(k_ & (P[:, 0] > xp), np.minimum(d, (xp - P[:, 0]) * IN), d); return d, G
def fond(d): x = np.clip(R - d, 0, R - OUV); y = R - np.sqrt(R * R - x * x); return np.where(d >= OUV, y, np.where(d < OUV - .2, PROF, y + (PROF - y) * (OUV - d) / .2))
def dfond(d): d = np.maximum(d, OUV); x = np.clip(R - d, 0, R - OUV); return -x / np.sqrt(R * R - x * x)
RP = 2.5
def pied(P, j): return (plan(P[:, 1]) - P[:, 2]) * IN / 1.006, s_(P[:, 0], 18.7, 19.4) * (np.asarray(j) < 16)      # le pied seulement, pas le dessus qui repasse au-dela du plan de la planche
def fpied(d): x = np.clip(RP - np.maximum(d, .15), 0, RP); return RP - np.sqrt(RP * RP - x * x)
def choix(Q, tol, force=()):
    """rangs a garder pour que la corde reste a moins de tol (Q : rangs, points, 3)"""
    n = len(Q); G = sorted({0, n - 1} | set(force)); 
    def coupe(a, c):
        if c - a < 2: return []
        w = (np.arange(a, c + 1) - a)[:, None, None] / (c - a); e = np.linalg.norm(Q[a:c + 1] - Q[a] * (1 - w) - Q[c] * w, axis=2)
        m = e.max(1)
        if m.max() < tol: return []
        k = a + (c - a) // 2 if c - a < 6 else a + int(np.clip(m.argmax(), 1, c - a - 1)); return coupe(a, k) + [k] + coupe(k, c)
    return np.array(sorted(set(G) | {k for a, c in zip(G[:-1], G[1:]) for k in coupe(a, c)}))
def coupe_niveau(tj, F, val, L, f, tol):
    """insere la ligne f = L dans les triangles"""
    s = np.where(np.abs(val - L) < tol, 0, np.sign(val - L)).astype(int); E = {}; tj = list(map(tuple, tj)); val = list(val); cou = []
    for a, b_, c in F:
        for p, q in ((a, b_), (b_, c), (c, a)):
            if s[p] * s[q] < 0 and (min(p, q), max(p, q)) not in E: E[(min(p, q), max(p, q))] = len(cou); cou.append((min(p, q), max(p, q)))
    if not cou: return np.array(tj), F, np.array(val)
    A = np.array(tj); I = np.array(cou); lo, hi = np.zeros(len(I)), np.ones(len(I)); pa, pb = A[I[:, 0]], A[I[:, 1]]; va = np.array(val)[I[:, 0]] - L
    for _ in range(14): m = (lo + hi) / 2; w = f(pa + (pb - pa) * m[:, None]) - L; g = w * va > 0; lo = np.where(g, m, lo); hi = np.where(g, hi, m)
    m = np.clip((lo + hi) / 2, .03, .97); N0 = len(A); A = np.r_[A, pa + (pb - pa) * m[:, None]]; V2 = np.r_[val, np.full(len(I), L)]; o = []
    for t in F:
        k = [E.get((min(t[i], t[(i + 1) % 3]), max(t[i], t[(i + 1) % 3]))) for i in range(3)]; nb = sum(x is not None for x in k)
        if nb == 0: o.append(tuple(t)); continue
        if nb == 1: i = [x is not None for x in k].index(True); a, b_, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; n = N0 + k[i]; o += [(a, n, c), (n, b_, c)]
        else: i = [x is None for x in k].index(True); a, b_, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; n1, n2 = N0 + k[(i + 1) % 3], N0 + k[(i + 2) % 3]; o += [(n1, c, n2), (a, b_, n1), (a, n1, n2)]
    return A, np.array(o), V2
# ------------------------------------------------------------------ la bosse HOMESAFE : le dessus se souleve, pente nulle a la rive et a l'avant
from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d; XB, AF = 5.6, -106.5
_x = np.linspace(-9, 9, 1801); _p = PchipInterpolator([0, .45, .9, 1.35, 1.8, 2.2, 2.75, 3.3, 3.9, 4.5, 5.1, 5.6, 9], [1.62, 1.60, 1.51, 1.36, 1.16, .965, .70, .455, .235, .095, .022, 0, 0])(np.abs(_x)); _p = gaussian_filter1d(_p, 22); _p -= np.interp(XB, _x, _p); _p = np.maximum(_p, 0) * s_(np.abs(_x), XB, XB - .5); _q = np.gradient(_p, _x)
def bosse_h(P):
    """hauteur (pouces) et gradient (x, a) de la bosse au-dessus du dessus nu"""
    w = np.clip((P[:, 2] - -119.17) / (AF + 119.17), 0, 1); f = 1 - w ** 3 * (w * (w * 6 - 15) + 10); df = -30 * w ** 2 * (1 - w) ** 2 / (AF + 119.17); return np.interp(P[:, 0], _x, _p) * f, np.interp(P[:, 0], _x, _q) * f, np.interp(P[:, 0], _x, _p) * df
def souleve(P, n):
    h, gx, ga = bosse_h(P); return P + np.c_[0 * h, h, 0 * h], unit(n - n[:, 1:2] * np.c_[gx, 0 * h, ga]), h
# ------------------------------------------------------------------ la grande nappe (reprise du 27/12) : grille reguliere dont les dernieres colonnes SUIVENT le contact, plus de coupes ni d'allegement
PAROI = [np.load("reprise/mod_porte_pilote.npz"), np.load("reprise/fus1.npz")]      # reprise/fus1.py : pieces PP6 du module de la porte (27/12) et de fus1.blend
def mur(c):
    k = "GD"[c < 0]; T_ = np.concatenate([(PAROI[0] if n_ in PAROI[0].files else PAROI[1])[n_].astype(float) for n_ in ("PP6_MONTANT_" + k, "PP6_PARE_BRISE_" + k)]) * [c, 1, 1]; T_ = T_[:, ::-1] if c < 0 else T_
    g = (T_[:, :, 0].max(1) > 19.5) & (T_[:, :, 1].min(1) < 21) & (T_[:, :, 1].max(1) > 10.8) & (T_[:, :, 2].min(1) < -110.5) & (T_[:, :, 2].max(1) > -122); T_ = T_[g]; n = unit(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])); return T_[n[:, 0] < .25]       # sans les retours caches
JP = np.array([0, 1.2, 2.6, 4.5, 7, 9.8, 12.6, 15.0]); JL = np.arange(16., 29.); JH = np.array([30., 32, 34, 36, 38, 40, 41.4]); JI = np.array([42.5, 43.7, 44.7, 45.5, 46.2]); JX = np.array([48.5, 51, 53.5, 56.]); DI = np.array([4.5, 3.3, 2.35, 1.8, 1.5])      # colonnes : pied, levre, dessus, contact (distances a la paroi, mm), au-dela
OFF_TOURS = [2]
TA, TG = 33., 40.      # la gorge nait de TA a TG, au coin du pare-brise
def lit_iso(D, j, L, sens=-1):
    """premier j ou D passe sous (sens -1) ou au-dessus de L, par ligne ; nan sinon"""
    o = np.full(len(D), np.nan)
    for i, d in enumerate(D):
        k = np.flatnonzero(d < L) if sens < 0 else np.flatnonzero(d > L)
        if len(k): k = k[0]; o[i] = j[0] if k == 0 else j[k - 1] + (j[k] - j[k - 1]) * (L - d[k - 1]) / (d[k] - d[k - 1])
    return o
from scipy.ndimage import minimum_filter1d as nd_min
def nappe(c, off=None):
    from scipy.interpolate import RegularGridInterpolator
    M = mur(c); tf = np.arange(24, 96.01, .5); jf = np.arange(20, NV + .01, .25); Q = base(np.repeat(tf, len(jf)), np.tile(jf, len(tf))); D, G = dist0(Q, M); D = D.reshape(len(tf), -1); print("fin de la nappe, distance a la paroi (doit etre < 0) de t =", TG, ":", D[tf >= TG, -1].max().round(2))
    lis = lambda y, s: gaussian_filter1d(y, s, mode="nearest"); ISO = []
    off_ = np.zeros(len(tf)) if off is None else np.interp(tf, *off)
    for L in DI: y = lit_iso(D - off_[:, None], jf, L); ok = ~np.isnan(y) & (tf < 95.2) & (tf > 30.9); y = np.interp(tf, tf[ok], y[ok]); ISO.append(lis(y, 2.0))
    ISO = np.array(ISO); jp = np.arange(0, 14.01, .1); DP = pied(base(np.repeat(tf, len(jp)), np.tile(jp, len(tf))), np.zeros(len(tf) * len(jp)))[0].reshape(len(tf), -1); PI = np.array([lis(np.nan_to_num(lit_iso(DP, jp, L, 1), nan=0.), 1.5) for L in (.15, .8, 2.6)])
    larg = ISO[-1] - PI[0]; fin = tf[np.flatnonzero((larg < 2.5) & (tf > 85))[0]] if ((larg < 2.5) & (tf > 85)).any() else 95.4; fin = min(fin, 95.4); print("cote", c, "contact d=1,5 : j", ISO[-1][::16].round(1).tolist(), "; pied", PI[0][::16].round(1).tolist(), "; fin de la piece a t =", fin)
    uc = np.r_[np.linspace(0, 2.7, 20), np.linspace(2.7, U0, 23)[1:]]; ti = np.r_[(uc - U0) / h, np.r_[np.arange(1.5, 12, 1.5), np.arange(12, 62, 1.25), np.arange(62, 90, 1.6)], 90 + (fin - 90) * (1 - (1 - np.linspace(0, 1, 12)) ** 1.6)]; ti = np.unique(np.r_[ti, TA].round(6)); ti = ti[np.r_[True, np.diff(ti) > .2]]; ti[np.abs(ti - TA).argmin()] = TA
    jb = np.r_[JP, JL, JH, JI, JX]; nE = len(jb) - len(JX); m, n = len(ti), len(jb); JJ = np.tile(jb, (m, 1)); DD = np.full((m, n), 99.); w = s_(ti, 8, 30); wp = s_(ti, 30, 46)
    iso = np.array([np.interp(ti, tf, y) for y in ISO]).T; pi_ = np.array([np.interp(ti, tf, y) for y in PI]).T
    kI = len(JP) + len(JL) + len(JH); kL = len(JP) + len(JL) - 1
    for i in range(m):
        z = jb.copy(); z[kI:nE] = iso[i]; z[kL + 1:kI] = jb[kL] + (iso[i, 0] - jb[kL]) * (JH - jb[kL]) / (JI[0] - jb[kL]); q = np.interp(z[nE - 1], [0, 1], [0, 1]); z[nE:] = iso[i, -1] + (NV - iso[i, -1]) * (JX - JI[-1]) / (NV - JI[-1])
        if iso[i, 0] < jb[kL] + 3: x_ = np.interp(jb[7:kI], [jb[7], jb[kI - 1]], [0, 1]); z[7:kI] = jb[7] + (iso[i, 0] - .8 - jb[7]) * x_      # tout en bas, le contact passe sous la colonne de la levre
        z = jb * (1 - w[i]) + z * w[i]; zp = jb[:8].copy(); zp[:3] = pi_[i]; zp[3:8] = pi_[i, 2] + (z[8] - pi_[i, 2]) * (jb[3:8] - jb[2]) / (jb[8] - jb[2]); z[:8] = z[:8] * (1 - wp[i]) + zp * wp[i]; JJ[i] = np.maximum.accumulate(z + np.arange(n) * 1e-7)
    # la couture de grain reste une colonne exacte partout
    kc = int(np.flatnonzero(jb == JC)[0]); JJ[:, kc] = np.where(np.abs(JJ[:, kc] - JC) < .8, JC, JJ[:, kc]); dJ = np.diff(JJ, axis=1).min(); print("plus petit pas de colonne", dJ.round(4), "colonnes", n, "lignes", m); COU = JJ[:, kc] == JC
    TT = np.repeat(ti[:, None], n, 1); A = np.stack([TT, JJ], -1).reshape(-1, 2); P = base(*A.T); nn = normale(*A.T); I = np.arange(m * n).reshape(m, n)
    am = s_(ti, TA, TG); DD[:, kI:nE] = DI; DD[:, nE:] = 0; dd = DD.reshape(-1); fb = 1 - s_(ti, 92.6, 94.3); amp = np.repeat(am * fb, n); gi = np.zeros((m * n, 3)); ie = I[:, kI:nE]; _, g0 = dist0(P[ie.ravel()], M); g0 = g0.reshape(m, -1, 3); g0 = unit(gaussian_filter1d(g0, 1.5, axis=0, mode="nearest") + 1e-12); gi[ie.ravel()] = g0.reshape(-1, 3)
    con = dd < R + 1e-6; bord_ = con & (dd > 0); dw = np.where(bord_, dd, 99.); dp_, kp = pied(P, np.zeros(len(P))); kp = kp * (np.tile(np.arange(n), m) < 8) * np.repeat(fb, n); df, dg = fond(dw) * amp, fpied(dp_) * kp; df[dd == 0] = 0
    V = P - nn * ((df + dg) / IN)[:, None]; Gt = gi - nn * (gi * nn).sum(1)[:, None]; Np = np.array([0, 0, -1.]) - nn * -nn[:, 2:3]; xp = np.clip(RP - np.maximum(dp_, .15), 0, RP - .2); N1 = unit(nn + (dfond(dw) * (dw < R) * amp)[:, None] * Gt + (-(xp / np.sqrt(RP ** 2 - xp ** 2)) * kp)[:, None] * Np)
    F, lot = [], []; it = int(np.flatnonzero(ti == TA)[0])
    for i in range(m - 1):
        for j in range(n - 1):
            if j >= nE - 1 and i >= it: continue
            a, b_, d, e = I[i, j], I[i, j + 1], I[i + 1, j + 1], I[i + 1, j]; F += [(a, b_, d), (a, d, e)] if np.linalg.norm(P[a] - P[d]) <= np.linalg.norm(P[b_] - P[e]) else [(a, b_, e), (b_, d, e)]; lot += [2 * (j >= kc)] * 2
    F, lot = np.array(F), np.array(lot); x = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ok = np.linalg.norm(x, axis=1) > 1e-7; F, lot, x = F[ok], lot[ok], x[ok]; s = (x * nn[F].sum(1)).sum(1); F = F[:, ::-1] if (s < 0).mean() > .5 else F; s = s if (s < 0).mean() <= .5 else -s; print("faces a contresens", int((s < 0).sum()), "/", len(F), A[F[s < 0]].mean(1).round(1).tolist()[:6])
    # gorge noire : du bord du cuir vers le fond, puis jusque dans la paroi ; elle fait aussi le tour du bout du bas
    iE = I[it:, nE - 1]; E_, nE_, gE = V[iE], nn[iE], gi[iE]; gE = unit(gE); i42 = int(np.searchsorted(ti[it:], 42)); gE[:i42] = gE[i42]; kE = np.linalg.norm(np.gradient(nE_, axis=0), axis=1) / np.maximum(np.linalg.norm(np.gradient(E_, axis=0), axis=1), 1e-4); pE = np.minimum(.6 * PROF * np.maximum(am[it:], .15) / IN, .5 / np.maximum(kE, 1e-3)); pE = np.minimum(pE, gaussian_filter1d(nd_min(pE, 5), 1.5, mode='nearest')); print('gorge : profondeur mm min', (pE * IN).min().round(2)); fo = E_ - nE_ * pE[:, None]; mu = fo - gE * (np.clip(signee(fo, M)[0] + 1.2, .5, 9.5) / IN)[:, None]; dm, df_ = signee(mu, M)[0], signee(fo, M)[0]; q_ = dm > df_ - .5; mu[q_] = fo[q_]; print('gorge : points rabattus', int(q_.sum())); k0 = len(A); nk = len(iE); A = np.r_[A, A[iE], A[iE], A[iE]]; P = np.r_[P, P[iE], P[iE], P[iE]]; V = np.r_[V, E_, fo, mu]; ng = unit(nE_ + gE * .3); N1 = np.r_[N1, ng, ng, ng]; nn = np.r_[nn, ng, ng, ng]; dd = np.r_[np.where(dd == 0, 99, dd), np.full(3 * nk, 1.0)]; FN = []
    for q in range(nk - 1):
        for r in (0, 1): a, b_, d, e = k0 + r * nk + q, k0 + (r + 1) * nk + q, k0 + (r + 1) * nk + q + 1, k0 + r * nk + q + 1; FN += [(a, b_, d), (a, d, e)]
    FN = np.array(FN); FN = FN if np.sum((np.cross(P[F[:1, 1]] - P[F[:1, 0]], P[F[:1, 2]] - P[F[:1, 0]]) * nn[F[:1, 0]])) else FN; xn = np.cross(V[FN[:, 1]] - V[FN[:, 0]], V[FN[:, 2]] - V[FN[:, 0]]); ff = (xn * nn[FN[:, 0]]).sum(1); FN = FN[:, ::-1] if np.median(ff) < 0 else FN; ok = np.linalg.norm(xn, axis=1) > 1e-6; FN = FN[ok]; xg = np.cross(V[FN[:, 1]] - V[FN[:, 0]], V[FN[:, 2]] - V[FN[:, 0]]); print('gorge : faces retournees', int(((xg * nn[FN[:, 0]]).sum(1) < 0).sum()), '/', len(FN))
    if off is None or len(off) == 2 and OFF_TOURS[0] > 0:      # le bord replie s'ecarte ou se rapproche de la paroi : on recale pour que le joint fini fasse 1,5 mm
        OFF_TOURS[0] -= 1; de = dist0(E_, M)[0]; q = ti[it:]; g_ = (q > 36) & (q < 94.5); o_ = np.interp(q, q[g_], gaussian_filter1d(1.5 - de[g_], 1.2, mode='nearest')); o_ = o_ + (0 if off is None else np.interp(q, *off)); print('joint avant recalage, mm : ', np.percentile(de[g_], [0, 10, 50, 90, 100]).round(2)); return nappe(c, (q, np.clip(o_, -1.6, 1.6)))
    de = dist0(E_, M)[0]; print('JOINT FINI mm, t > 36 : min 10 50 90 max', np.percentile(de[(ti[it:] > 36) & (ti[it:] < 94.5)], [0, 10, 50, 90, 100]).round(2)); OFF_TOURS[0] = 2
    d = dd; n = nn; noir = np.r_[np.zeros(len(F), bool), np.ones(len(FN), bool)]; F = np.r_[F, FN]; H_ = np.r_[lot >= 2, A[FN][:, :, 1].mean(1) > JC]
    h_ = bosse_h(P)[0]; h_[h_ * IN < .02] = 0; li = np.flatnonzero((np.abs(A[:, 1] - JC) < 1e-6) & (h_ > 0) & (A[:, 0] <= 0)); du = np.arange(len(A)); du[li] = len(A) + np.arange(len(li)); F[H_] = du[F[H_]]      # la ligne arriere de la bosse a deux bords : la levre et le capot
    A, P, V, N1, n, d = (np.r_[z_, z_[li]] for z_ in (A, P, V, N1, n, d)); vh = np.unique(F[H_]); vh = vh[(P[vh, 0] < XB) & (A[vh, 0] <= 0) & (bosse_h(P[vh])[0] * IN >= .02)]; mi = np.abs(P[:, 0]) < .02; V[mi, 0] = 0; N1[mi, 0] = 0; N1[mi] = unit(N1[mi]); V[vh], N1[vh], _ = souleve(V[vh], N1[vh]); n[vh] = N1[vh]; A[np.abs(A[:, 1] - JC) < 1e-6, 1] = JC
    x = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); gn = unit(x); c_ = (gn[:, None] * N1[F]).sum(2).min(1); q = np.argsort(np.where(noir, 9, c_))[:8]; print("normale / face, pires cosinus hors gorge", c_[q].round(2), A[F[q]].mean(1).round(1).tolist(), "sous .8 :", int((c_[~noir] < .8).sum()), "; triangles", len(F)); return dict(A=A, P=P, V=V, N=N1, n=n, F=F, noir=noir, haut=H_, d=d)
def dos_de_bosse(r, B):
    """face arriere : du cadre de la plaque au bord du capot, arrondie ; colonnes = sommets du bord (cote x > 0)"""
    v = np.unique(r["F"][r["haut"]]); v = v[(np.abs(r["A"][v, 1] - JC) < 1e-9) & (r["V"][v, 0] < XB + .4)]; v = v[np.argsort(r["V"][v, 0])]; E, NE = r["V"][v], r["N"][v]; k = np.flatnonzero(bosse_h(r["P"][v])[0] * IN >= .02)[-1] + 1; E, NE = E[:k + 1], NE[:k + 1]
    q = B[0].reshape(-1, 3); q = np.unique(np.round(q[np.abs(q[:, 2] + 119.33) < .004], 3), axis=0); q = q[q[:, 0] >= -.001]; q = q[np.argsort(np.arctan2(q[:, 0], q[:, 1] - 21.9))]; q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > .003]]; print("cadre de la plaque", q[:, :2].tolist()); lq = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; E, NE = E.copy(), NE.copy(); E[0, 0] = 0; NE[0, 0] = 0; NE[0] = unit(NE[0]); xc = 3.35; x = E[:, 0]; s = np.clip(x / xc, 0, 1) * lq[-1]; bo = np.stack([np.interp(s, lq, q[:, i]) for i in range(3)], 1); tg = np.stack([np.interp(s, lq, np.gradient(q[:, i], lq)) for i in range(2)], 1); ou = unit(np.c_[-tg[:, 1], tg[:, 0]]) ; ou = np.where((ou[:, 0] < 0)[:, None], -ou, ou); ou[0] = (0, 1); fl = s_(x, xc, E[-1, 0])[:, None]
    fin_ = E * [1, 0, 1] + np.c_[0 * x, base(np.interp(x, r["P"][v, 0][:k + 1], r["A"][v, 0][:k + 1]), np.full(len(x), float(JC)))[:, 1] - .012, 0 * x]; p0 = bo + np.c_[ou * .07, np.full(len(x), -.055)]; p0[:, 1] = np.maximum(p0[:, 1], np.interp(p0[:, 0], fin_[:, 0], fin_[:, 1]) - .02); p0 = p0 * (1 - fl) + fin_ * fl; b0 = bo * (1 - fl) + p0 * fl; h_ = np.linalg.norm(E - p0, axis=1)[:, None]; kk = np.minimum(.24, h_ * .5); p1 = p0 + (E - p0) * [1, 1, 0] * .55; dE = np.c_[0 * x, -NE[:, 2] / np.maximum(NE[:, 1], .2), np.ones(len(x))]; p2 = E - dE * kk; t = np.linspace(0, 1, 9)[:, None, None]; Z_ = (1 - t) ** 3 * p0 + 3 * t * (1 - t) ** 2 * p1 + 3 * t ** 2 * (1 - t) * p2 + t ** 3 * E; G = np.concatenate([b0[None], Z_]); V, N, F = grille_faces(G, lambda P: P * 0 + np.array([0, .3, -1.])); N[-len(x):] = NE; N[::len(x), 0] = 0; N = unit(N); return V, N, F, G
def grille_faces(G, sens):
    m, n = G.shape[:2]; I = np.arange(m * n).reshape(m, n); F = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); V = G.reshape(-1, 3); x = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); g = np.linalg.norm(x, axis=1) > 1e-7; F, x = F[g], x[g]
    f = (x * sens(V[F].mean(1))).sum(1) < 0; F[f] = F[f][:, ::-1]; x[f] *= -1; N = np.zeros_like(V); [np.add.at(N, F[:, k], x) for k in range(3)]; return V, unit(N), F
VB = np.array([(-115.0, 23.05, 18.45), (-114.0, 23.30, 17.90), (-113.0, 23.65, 17.20), (-112.0, 24.0, 16.70), (-110.0, 24.20, 15.60), (-108.6, 24.29, 15.17), (-105.2, 23.52, 15.05), (-102.33, 21.91, 15.49), (-101.07, 20.51, 15.90)])
def noirs():
    """toile contre le verre, envers du dessus, dos cache le long du bandeau : noirs, meme dessin des deux cotes"""
    tb = np.r_[np.linspace(T0, 0, 19)[:-1], np.arange(0, 38, 3)]; o = []; e = base(tb, np.full(len(tb), float(NV))); g = tb < 0; ver = C.VER.copy(); S_ = ver + np.array([unit([-p[0] * .5, -9.0, -4.0]) for p in ver]) * np.interp(np.arange(15), [0, 8, 10, 12, 13, 14], [0, 0, .33, .30, .06, .0])[:, None] + np.interp(np.arange(15), [0, 8, 10], [1, 1, 0])[:, None] * [0, -.15, .22]; from scipy.interpolate import PchipInterpolator; q = np.zeros((len(tb), 3)); u = U0 + tb * h; q[g] = PchipInterpolator(np.arange(15.), S_, axis=0)(np.clip(u[g], 0, 14)); a = e[~g, 2]; o_ = np.argsort(VB[:, 0]); y = np.interp(a, VB[o_, 0], VB[o_, 2]) - .15; x = np.interp(a, VB[o_, 0], VB[o_, 1]) - .10; s9 = PchipInterpolator(np.arange(15.), S_, axis=0)(9.0); w = s_(a, a.max(), a.max() - 2.5)[:, None]; b_ = np.c_[x, y, a]; b_ = s9 + (e[~g] - e[~g][0]) * [1, 1, 1] if False else np.where(w < 1, (s9 + [0, 0, 0] + (a - a[0])[:, None] * [0, 0, 1] + np.c_[(e[~g] - e[~g][0])[:, 0], 0 * a, 0 * a]) * (1 - w) + b_ * w, b_)
    haut = b_[:, 1] > e[~g, 1] - .12; b_[haut] = e[~g][haut] + [.22, -.12, 0]; q[~g] = b_; o.append(grille_faces(np.stack([e, q], 1), lambda P: np.array([0, 60, -40.]) - P))
    te = np.r_[np.linspace(T0, 0, 19)[:-1], np.arange(0, 25, 3)]; je = np.interp([10.45, 11.0, 12.0, 13.0], v, np.arange(NV + 1)); P = base(np.repeat(te, 4), np.tile(je, len(te))); n = normale(np.repeat(te, 4), np.tile(je, len(te))); o.append(grille_faces((P - n * .10).reshape(len(te), 4, 3), lambda P: np.array([0, -20, -125.]) - P))
    td = np.r_[np.linspace(T0, 0, 25)[:-1], np.arange(0, 14, 1)]; c0 = base(td, np.zeros(len(td))); a0 = C.f(np.clip(U0 + td * h, 0, U0), np.array([0.0]))[:, 0]; a0[td > 0] = c0[td > 0] + (a0[(td <= 0)][-1] - base(np.array([0.]), np.array([0.]))[0]) * (1 - .8 * s_(td[td > 0], 0, 12))[:, None]; o.append(grille_faces(np.stack([a0, c0], 1), lambda P: P * 0 + np.array([0, 1., 0]))); return o
def bosse():
    z = np.load("casq_avant.npz"); T_, N, U, fi = z["T"].astype(float), z["N"], z["U"], z["fin"]; k = np.round(U.reshape(-1, 2) * 4096 * 4).astype(int); u, inv = np.unique(np.c_[k, np.repeat(fi, 3)], axis=0, return_inverse=True); inv = inv.reshape(-1, 3); p = np.arange(len(u))
    def r(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for a, b_, c in inv: p[r(a)] = r(b_); p[r(b_)] = r(c)
    L = np.array([r(a) for a in inv[:, 0]]); g = np.zeros(len(T_), bool); lots = []
    for l in np.unique(L):
        i = L == l; q = T_[i].reshape(-1, 3); 
        if fi[i][0] == 0 and np.abs(q[:, 0]).max() < 5 and np.abs(q[:, 0]).max() > .1: g |= i; lots.append((int(i.sum()), q.min(0).round(2).tolist(), q.max(0).round(2).tolist()))
    g &= ~np.isin(L, [l_ for l_ in np.unique(L[g]) if (L == l_).sum() > 200 or (L == l_).sum() < 2]); print("cadre et plaque de la bosse", int(g.sum()), "triangles ; ilots", lots); return T_[g], N[g], U[g], L[g]
if __name__ == "__main__":
    S = {}; E = []; B = bosse()
    for c, nom in ((1, "G"), (-1, "D")):
        r = nappe(c); [S.__setitem__(nom + "_" + k, x) for k, x in r.items()]; k = r["F"]; T_, N, f = r["V"][k], r["N"][k].copy(), r["noir"].astype(int); N[r["noir"]] = r["n"][k][r["noir"]]; z = np.array([c, 1, 1]); T_, N = T_ * z, N * z; T_, N = (T_, N) if c > 0 else (T_[:, ::-1], N[:, ::-1]); E.append((T_, N, f)); w = dos_de_bosse(r, B); [S.__setitem__(nom + "_dos_" + k, x) for k, x in zip("VNFG", w)]; t_, n_ = w[0][w[2]] * z, w[1][w[2]] * z; t_, n_ = (t_, n_) if c > 0 else (t_[:, ::-1], n_[:, ::-1]); E.append((t_, n_, np.zeros(len(t_), int))); print(nom, "triangles", len(k), "dont gorge noire", int(f.sum()))
    nb = 0
    for V, N, F in noirs():
        for c in (1, -1): z = np.array([c, 1, 1]); t, n = V[F] * z, N[F] * z; t, n = (t, n) if c > 0 else (t[:, ::-1], n[:, ::-1]); E.append((t, n, np.full(len(F), 2))); nb += len(F)
    S.update(B_T=B[0], B_N=B[1], B_U=B[2], B_L=B[3]); E.append((B[0], B[1], np.zeros(len(B[0]), int))); np.savez("maille.npz", **S, N_T=np.concatenate([e[0] for e in E[4:-1]]), N_N=np.concatenate([e[1] for e in E[4:-1]])); np.savez("essai.npz", T=np.concatenate([e[0] for e in E]), N=np.concatenate([e[1] for e in E]), F=np.concatenate([e[2] for e in E])); print("noirs caches", nb, "; total", sum(len(e[0]) for e in E))
