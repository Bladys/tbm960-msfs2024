# ecrit les nouvelles formes dans les sources (a lancer une seule fois ; originaux dans R8/sauve/passe3_1530)
import re
S="refonte/porte6/src/"
def rem(f,*L):
    t=open(S+f,encoding="utf-8",newline="").read()
    for a,b in L: assert t.count(a)==1,(f,t.count(a),a[:70]); t=t.replace(a,b)
    open(S+f,"w",encoding="utf-8",newline="").write(t)
nl="\r\n" if b"\r\n" in open(S+"pieces6_prise.py","rb").read()[:4000] else "\n"
bloc='''# ------------------------------------------------------------------ rebord sous la glace : deux plis droits
# (retour du 28/12 sur la copie 9 ; mesure en croisant p14 et N964BL : retours_copie8/rebord/croise.py, dessin.py)
# F2 : la face monte de la ceinture jusqu'a ce pli, sur la peau S ; F1 : pli du haut, ou s'arretent les plaquettes ; entre les deux un pan raide ; de F1 a la glace un appui presque plat
R_F2, R_F1, DX_F = 4.5, 4.0, .36                                                     # longueur de l'arrondi de chaque cote des plis (mm) ; F1 plus pres de la glace que F2 (pouces)
A_REB = (-141.3, -120.35)                                                            # entre ces abscisses le bord de l'ouverture est exactement F2
X_REB = (1178., 1212., 1742., 1774.)                                                 # abscisses sur vitre_porte : la coupe pliee apparait, est pleine, est pleine, a disparu


def y_f2(a): a = np.asarray(a, float); return 11.3 - .18 * (a + 130) + .10 * np.clip(1 - ((a + 130) / 10.5) ** 2, 0, 1)
def h_f(a): return np.interp(a, [-140, -135, -120], [.80, .75, .57])


def _droit(q):
    """bas de l'ouverture ramene sur la droite F2, raccord arrondi aux deux coins"""
    P = K.point(q); y, a = P[:, 1], P[:, 2]; k = np.flatnonzero((y < 16.0) & (a > -144.5) & (a < -117.0)); f = y_f2(a[k]); t = .16; m = t * np.logaddexp(y[k] / t, f / t); w = _s(a[k], A_REB[0] - .1, A_REB[0] + 1.6) * (1 - _s(a[k], A_REB[1] - 1.6, A_REB[1] + .1))
    q = q.copy(); q[k] = K.flanc(m * (1 - w) + f * w, a[k], 1); return q


def _plie(m, l, x, rangs):
    """la nappe de K.ebrasement (rangs + 1 lignes) dont les colonnes du bas prennent la coupe a deux plis"""
    n = len(l); G, N = m.V.reshape(rangs + 1, n + 1, 3).copy(), m.N.reshape(rangs + 1, n + 1, 3).copy(); G, N = G[:, :n], N[:, :n]; w = _s(x, X_REB[0], X_REB[1]) * (1 - _s(x, X_REB[2], X_REB[3])); k = np.flatnonzero(w > 0); P0, P1 = G[0, k], G[-1, k]; M = N[0, k]
    long = np.roll(G[0], -1, 0)[k] - np.roll(G[0], 1, 0)[k]; W = _u(np.cross(M, long)); W *= np.sign((W * (P1 - P0)).sum(1))[:, None]; H = h_f(P0[:, 2]); F = P0 + np.stack([np.full(len(k), DX_F), H, .16 * (P1 - P0)[:, 2]], 1); r2, r1 = R_F2 / IN, R_F1 / IN; c0 = P0 + W * r2; d1 = _u(F - c0); a, b = c0 + d1 * r2, F - d1 * r1; d2 = _u(P1 - F); c = F + d2 * r1; z = np.arange(rangs + 1) * 11.0 / rangs; Q, D = np.zeros((rangs + 1, len(k), 3)), np.zeros((rangs + 1, len(k), 3))
    for j, v in enumerate(z):
        if v <= 3: t = v / 3; Q[j] = (1 - t) ** 2 * P0 + 2 * t * (1 - t) * c0 + t * t * a; D[j] = (2 * (1 - t) * (c0 - P0) + 2 * t * (a - c0)) / 3
        elif v <= 4: Q[j] = a + (b - a) * (v - 3); D[j] = b - a
        elif v <= 7: t = (v - 4) / 3; Q[j] = (1 - t) ** 2 * b + 2 * t * (1 - t) * F + t * t * c; D[j] = (2 * (1 - t) * (F - b) + 2 * t * (c - F)) / 3
        else: Q[j] = c + (P1 - c) * (v - 7) / 4; D[j] = (P1 - c) / 4
    D *= 11.0 / rangs; D0 = np.gradient(G, axis=0)[:, k]; wk = w[k][None, :, None]; G[:, k] = G[:, k] * (1 - wk) + Q * wk; D = D0 * (1 - wk) + D * wk; k2 = np.unique(np.r_[k, (k - 1) % n, (k + 1) % n]); Tg = (np.roll(G, -1, 1) - np.roll(G, 1, 1))
    Nn = _u(np.cross(_u(D), _u(Tg[:, k]))); Nn *= np.sign((Nn * N[:, k]).sum(2))[..., None]; Nn[0] = M; N[:, k] = Nn; lv = np.r_[np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2), 0)] * IN; U = m.UV.reshape(rangs + 1, n + 1, 2).copy(); U[:, :n, 1] = lv; U[:, n, 1] = lv[:, 0]; e = lambda A: np.concatenate([A, A[:, :1]], 1).reshape(-1, 3)
    return Maille(e(G), e(N), m.F, U.reshape(-1, 2), m.T)


def nappe_porte(rangs, pas_mm, bord_mm):
    """nappe de l'appui de la porte, sans prise ni fente, a la finesse voulue -> (maille, stations, abscisses sur vitre_porte)"""
    import pieces6_porte as M
    c = M.vitre_poignee(); l = c.stations(pas_mm); x = K.C("vitre_porte").proche(c.a(l))[0]; m = K.ebrasement("vitre_porte6", 12.0, bord_mm=bord_mm(x) if callable(bord_mm) else bord_mm, rangs=rangs, pas_mm=pas_mm, tendre=False); return _plie(m, l, x, rangs), l, x


'''.replace("\n",nl)
t=open(S+"pieces6_prise.py",encoding="utf-8",newline="").read()
a="(g[k] / IN)[:, None]; q = np.roll(q, -int(np.argmin(abs(l - 1000."; assert t.count(a)==1; t=t.replace(a,"(g[k] / IN)[:, None]; q = _droit(q); q = np.roll(q, -int(np.argmin(abs(l - 1000.")
a="def contour():"; assert t.count(a)==1; t=t.replace(a,bloc+a)
i=t.index("def _ordinaire("); j=t.index("return _M[cote]",i); old=t[i:j]
new='''def _ordinaire(cote=1):
    """la nappe de K.ebrasement sans detente (cote porte : avec les deux plis du rebord), ses stations, leur abscisse sur la courbe commune, leur nombre"""
    if cote not in _M:
        import pieces6_fente as PF
        if cote > 0: m, l, x = nappe_porte(11, 24, lambda x: PF.bords(x, 1))
        else: l = PF.contour_droite().stations(24); x = K.C("vitre_droite").proche(K.C("vitre_droite6").a(l))[0]; m = K.ebrasement("vitre_droite6", 12.0, bord_mm=PF.bords(x, -1), rangs=11, pas_mm=24, tendre=False)
        _M[cote] = (m, l, x, len(l))
    '''.replace("\n",nl)
t=t[:i]+new+t[j:]; open(S+"pieces6_prise.py","w",encoding="utf-8",newline="").write(t); print(old[-330:])
# fente
rem("pieces6_fente.py",
 ("CENTRE_F = {1: 15.0, -1: 2004.0}","CENTRE_F = {1: -1.0, -1: 2020.0}"),
 ("B_F, LARG, LONG = 27.0, 2.6, 75.0 ","B_F, LARG, LONG = 27.0, 3.6, 75.0 "),
 ("B0, B1, M_A, R_P, L_P = 0.6, 3.5, 37.0, 9.0, 12.5, 1.6","B0, B1, M_A, R_P, L_P = 0.6, 3.5, 37.0, 6.0, 12.5, 1.6") if "H_P, B0, B1, M_A, R_P, L_P = 0.6, 3.5, 37.0, 9.0, 12.5, 1.6" not in open(S+"pieces6_fente.py",encoding="utf-8").read() else ("H_P, B0, B1, M_A, R_P, L_P = 0.6, 3.5, 37.0, 9.0, 12.5, 1.6","H_P, B0, B1, M_A, R_P, L_P = 0.6, 3.5, 37.0, 6.0, 12.5, 1.6"),
 ('"""demi-largeur le long de la fente : bout haut franc, bout bas effile (photos p14 et N964BL)"""','"""demi-largeur le long de la fente : la meme partout [mesuree en 8 points sur p14 et N964BL, retours_copie8/rebord : 6,3 a 7,5 px, sans pente ; « il ne s\'amincit pas », retour du 28/12]"""'),
 ("a0, a1 = max(ic - 30, 0), min(ic + 31, n);","a0, a1 = max(ic - 30, 0), min(ic + 31, n); a0 = max(a0, int(np.flatnonzero(x[:ic] < REBORD[cote])[-1]) + 1 if (x[a0:ic] < REBORD[cote]).any() else a0);"),
 ("_M = {}\n" if nl=="\n" else "_M = {}\r\n", "REBORD = {1: 1774.0 - 1827.61, -1: -1e9}                                               # la nappe est lissee au-dela de cette abscisse ; en deca, le rebord a deux plis (pieces6_prise.X_REB)"+nl+"_M = {}"+nl))
t=open(S+"pieces6_fente.py",encoding="utf-8",newline="").read(); i=t.index("    c = LONG / 2 - LARG / 2; h = np.clip(x / c, -1, 1)"); j=t.index(nl,i); t=t[:i]+"    return np.full(len(x), LARG / 2)"+t[j:]; open(S+"pieces6_fente.py","w",encoding="utf-8",newline="").write(t)
