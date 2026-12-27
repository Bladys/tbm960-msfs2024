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
        i = best.argmin(1); r_ = np.arange(len(i)); m = best[r_, i]; pro = best <= m[:, None] + 1e-4; g = (p * N).sum(2); g = np.where(pro, g, 0); k = np.abs(g).argmax(1); D[s:s + 400] = m * np.sign(g[r_, k]); G[s:s + 400] = N[k]
    return D * IN, G
def mur(c):
    T_ = np.concatenate([Z[k] for k in Z.files if k.startswith("CAB|CABINE_MESH")]).astype(float); T_ = T_ * [c, 1, 1]; T_ = T_[:, ::-1] if c < 0 else T_; g = (T_[:, :, 0].max(1) > 19.5) & (T_[:, :, 1].min(1) < 21) & (T_[:, :, 1].max(1) > 10.8) & (T_[:, :, 2].min(1) < -111) & (T_[:, :, 2].max(1) > -122); T_ = T_[g]; n = unit(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])); return T_[n[:, 0] < .25]       # sans les retours caches
TOL = sys.argv[1] if len(sys.argv) > 1 else .30
JC = 27      # couture de grain (deux feuilles : dessous et dessus), sous l'arete de la levre
s_ = lambda x, a, b_: (lambda y: y * y * (3 - 2 * y))(np.clip((np.asarray(x, float) - a) / (b_ - a), 0, 1))
def dist(P, M):
    g = (P[:, 0] > 19.3) & (P[:, 1] < 20) & (P[:, 2] < -112.6); d, G = np.full(len(P), 99.), np.zeros((len(P), 3)); d[g], G[g] = signee(P[g], M); return d + 60 * s_(P[:, 2], -116.05, -115.55) * (P[:, 1] > 17.0), G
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
# ------------------------------------------------------------------ la grande nappe
def nappe(c):
    M = mur(c); td = np.r_[np.linspace(T0, 0, 91)[:-1], np.arange(0, NU + 1)]; jd = np.arange(NV + 1.); D = base(np.repeat(td, len(jd)), np.tile(jd, len(td))).reshape(len(td), len(jd), 3); tol = .3 / IN; ti = td[choix(D, tol, (90,))]; ji = jd[choix(np.moveaxis(D, 1, 0), tol)]; print("stations", len(ti), "rangs", len(ji))
    A = np.array([(a, b_) for a in ti for b_ in ji]); m, n = len(ti), len(ji); I = np.arange(m * n).reshape(m, n); P = base(*A.T); F = []
    for i in range(m - 1):
        for j in range(n - 1):
            a, b_, d, e = I[i, j], I[i, j + 1], I[i + 1, j + 1], I[i + 1, j]; F += [(a, b_, d), (a, d, e)] if np.linalg.norm(P[a] - P[d]) <= np.linalg.norm(P[b_] - P[e]) else [(a, b_, e), (b_, d, e)]
    F = np.array(F); fd = lambda q: dist(base(*q.T), M)[0]; fp = lambda q: (lambda P_: np.where(pied(P_, q[:, 1])[1] > .02, pied(P_, q[:, 1])[0], 50.))(base(*q.T))
    def arr(F, A): P = base(*A.T); a = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1); return F[a > 1e-7]
    d = fd(A)
    for L in (8.0, R, 2.6, OUV, OUV - .2, -1.5): A, F, d = coupe_niveau(A, F, d, L, fd, .06); d = fd(A); F = arr(F, A)
    q = fp(A)
    for L in (RP, .9, .15): A, F, q = coupe_niveau(A, F, q, L, fp, .06); q = fp(A); F = arr(F, A)
    fj = lambda q: q[:, 1] - JC
    A, F, q = coupe_niveau(A, F, fj(A), 0., fj, .02); A[np.abs(A[:, 1] - JC) < .021, 1] = JC; F = arr(F, A)
    P = base(*A.T); d, G = dist(P, M); n = normale(*A.T); F = F[~(d[F] < -1.4).all(1)]
    x = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); s = (x * n[F].sum(1)).sum(1); print("faces a contresens", int((s < 0).sum()), "/", len(F)); F = F[:, ::-1] if (s < 0).mean() > .5 else F      # sens d'ensemble : la grille est orientee, on ne retourne jamais une face seule
    dp, kp = pied(P, A[:, 1]); df, dg = fond(d), fpied(dp) * kp; V = P - n * ((df + dg) / IN)[:, None]; Gt = G - n * (G * n).sum(1)[:, None]; Np = np.array([0, 0, -1.]) - n * -n[:, 2:3]; xp = np.clip(RP - np.maximum(dp, .15), 0, RP - .2); N1 = unit(n + (dfond(d) * (d < R))[:, None] * Gt + (-(xp / np.sqrt(RP ** 2 - xp ** 2)) * kp)[:, None] * Np)
    noir = (d[F] < OUV - .1).all(1); lot = noir.astype(int) + 2 * (A[F][:, :, 1].mean(1) > JC); ge = np.zeros_like(V); _, ig = np.unique(np.round(V * 25.4, 2), axis=0, return_inverse=True); ig = ig.ravel(); xg = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); xg[noir] = 0; [np.add.at(ge, ig[F[:, k_]], xg) for k_ in range(3)]; ge = unit(ge[ig] + 1e-15); mal = ((ge * N1).sum(1) < .75) & (np.linalg.norm(ge, axis=1) > .5) & (d > OUV - .05); N1[mal] = ge[mal]; print('normales reprises de la maille', int(mal.sum())); from allege import allege; W_, iv = np.unique(np.round(V * 25.4, 2), axis=0, return_inverse=True); q0 = len(F); u_ = np.zeros(len(W_), int); u_[iv.ravel()] = np.arange(len(V)); F = u_[iv.ravel()][F]; g = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, noir = F[g], lot[g]; [F, noir] = allege(V, N1, F, noir, float(TOL), bloque=np.abs(V[:, 0]) < .02, angle=34.); F, noir = allege(V, N1, F, noir, float(TOL) * .6, bloque=np.abs(V[:, 0]) < .02, angle=34.); haut = noir >= 2; noir = noir % 2 == 1; gn = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])); c_ = (gn[:, None] * N1[F]).sum(2).min(1); print('normale / face, pires cosinus hors gorge', np.sort(c_[~noir])[:8].round(2), 'sous .8 :', int((c_[~noir] < .8).sum())); print('allege', q0, '->', len(F)); return dict(A=A, P=P, V=V, N=N1, n=n, F=F, noir=noir, haut=haut, d=d)
def grille_faces(G, sens):
    m, n = G.shape[:2]; I = np.arange(m * n).reshape(m, n); F = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); V = G.reshape(-1, 3); x = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); g = np.linalg.norm(x, axis=1) > 1e-7; F, x = F[g], x[g]
    f = (x * sens(V[F].mean(1))).sum(1) < 0; F[f] = F[f][:, ::-1]; x[f] *= -1; N = np.zeros_like(V); [np.add.at(N, F[:, k], x) for k in range(3)]; return V, unit(N), F
VB = np.array([(-115.0, 23.05, 18.45), (-114.0, 23.30, 17.90), (-113.0, 23.65, 17.20), (-112.0, 24.0, 16.70), (-110.0, 24.20, 15.60), (-108.6, 24.29, 15.17), (-105.2, 23.52, 15.05), (-102.33, 21.91, 15.49), (-101.07, 20.51, 15.90)])
def noirs():
    """toile contre le verre, envers du dessus, dos cache le long du bandeau : noirs, meme dessin des deux cotes"""
    tb = np.r_[np.linspace(T0, 0, 19)[:-1], np.arange(0, 52, 4)]; o = []; e = base(tb, np.full(len(tb), float(NV))); g = tb < 0; ver = C.VER.copy(); S_ = ver + np.array([unit([-p[0] * .5, -9.0, -4.0]) for p in ver]) * np.interp(np.arange(15), [0, 8, 10, 12, 13, 14], [0, 0, .33, .30, .06, .0])[:, None] + np.interp(np.arange(15), [0, 8, 10], [1, 1, 0])[:, None] * [0, -.15, .22]; from scipy.interpolate import PchipInterpolator; q = np.zeros((len(tb), 3)); u = U0 + tb * h; q[g] = PchipInterpolator(np.arange(15.), S_, axis=0)(np.clip(u[g], 0, 14)); a = e[~g, 2]; o_ = np.argsort(VB[:, 0]); y = np.interp(a, VB[o_, 0], VB[o_, 2]) - .15; x = np.interp(a, VB[o_, 0], VB[o_, 1]) - .10; s9 = PchipInterpolator(np.arange(15.), S_, axis=0)(9.0); w = s_(a, a.max(), a.max() - 2.5)[:, None]; b_ = np.c_[x, y, a]; b_ = s9 + (e[~g] - e[~g][0]) * [1, 1, 1] if False else np.where(w < 1, (s9 + [0, 0, 0] + (a - a[0])[:, None] * [0, 0, 1] + np.c_[(e[~g] - e[~g][0])[:, 0], 0 * a, 0 * a]) * (1 - w) + b_ * w, b_)
    haut = b_[:, 1] > e[~g, 1] - .12; b_[haut] = e[~g][haut] + [.22, -.12, 0]; q[~g] = b_; o.append(grille_faces(np.stack([e, q], 1), lambda P: np.array([0, 60, -40.]) - P))
    te = np.r_[np.linspace(T0, 0, 19)[:-1], np.arange(0, 48, 3)]; je = np.interp([10.45, 11.0, 12.0, 13.0], v, np.arange(NV + 1)); P = base(np.repeat(te, 4), np.tile(je, len(te))); n = normale(np.repeat(te, 4), np.tile(je, len(te))); o.append(grille_faces((P - n * .10).reshape(len(te), 4, 3), lambda P: np.array([0, -20, -125.]) - P))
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
    print("bosse", int(g.sum()), "triangles ; ilots", lots); return T_[g], N[g], U[g], L[g]
if __name__ == "__main__":
    S = {}; E = []
    for c, nom in ((1, "G"), (-1, "D")):
        r = nappe(c); [S.__setitem__(nom + "_" + k, x) for k, x in r.items()]; k = r["F"]; T_, N, f = r["V"][k], r["N"][k].copy(), r["noir"].astype(int); N[r["noir"]] = r["n"][k][r["noir"]]; z = np.array([c, 1, 1]); T_, N = T_ * z, N * z; T_, N = (T_, N) if c > 0 else (T_[:, ::-1], N[:, ::-1]); E.append((T_, N, f)); print(nom, "triangles", len(k), "dont gorge noire", int(f.sum()))
    nb = 0
    for V, N, F in noirs():
        for c in (1, -1): z = np.array([c, 1, 1]); t, n = V[F] * z, N[F] * z; t, n = (t, n) if c > 0 else (t[:, ::-1], n[:, ::-1]); E.append((t, n, np.full(len(F), 2))); nb += len(F)
    B = bosse(); S.update(B_T=B[0], B_N=B[1], B_U=B[2], B_L=B[3]); E.append((B[0], B[1], np.zeros(len(B[0]), int))); np.savez("maille.npz", **S, N_T=np.concatenate([e[0] for e in E[2:-1]]), N_N=np.concatenate([e[1] for e in E[2:-1]])); np.savez("essai.npz", T=np.concatenate([e[0] for e in E]), N=np.concatenate([e[1] for e in E]), F=np.concatenate([e[2] for e in E])); print("noirs caches", nb, "; total", sum(len(e[0]) for e in E))
