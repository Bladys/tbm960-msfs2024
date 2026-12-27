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
