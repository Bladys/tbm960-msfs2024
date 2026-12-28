f="refonte/porte6/src/pieces6_prise.py"; t=open(f,encoding="utf-8",newline="").read(); crlf="\r\n" in t; t=t.replace("\r\n","\n")
i=t.index('"""Prises de main'); j=t.index("import math\n")
t=t[:i]+'''"""Prises de main des deux montants obliques, VERSION 10 (audit du 28/12, point 6). Reference choisie par l'utilisateur : F-HAHF (refonte/porte6/refs/01...), verifiee sur p14 et sur les trois vues du N1253C (video 02, 20, 24). Mesures : retours_copie8/porte/{tri_prise,tri_bouts,mesure_pli}.py. Versions d'avant : pieces6_prise_v1.py a _v8.py et retours_copie8/sauve/pieces6_prise_v9_avant_v10.py (un creux : faux).
Une PLAQUE en trapeze, presque a fleur de la face cabine du montant, nait au pli et avance vers la glace ; ses deux bouts redescendent en biais sur l'ebrasement ; son bord cote glace est une levre arrondie, et SOUS cette levre s'ouvre la fente noire ou passent les doigts. La meme a droite, sur le montant fixe.
  contour()          -> Courbe : ouverture de la glace de porte dans la garniture (vitre_porte, elargie au pli du montant et au coin avant bas). pieces6_porte.vitre_poignee() la rend.
  ebrasement(cote)   -> Maille : tour complet de la glace (1 : porte ; -1 : glace droite), avec la prise et la fente de desembuage. Memes stations que le panneau, donc bord a bord.
  etiquette_prise()  -> dict de DECORS (pose_decor), image pp_etiquette_prise : « HANDLE HERE », a plat sur la face CABINE du montant, au-dessus de la prise, pointe vers elle.      dessine(dossier) ecrit l'image (Pillow, hors de Blender).
  decolle(etiquette, garniture) : ecarte l'etiquette de 0,32 mm au moins de la garniture. APPLIQUE TOUT SEUL : etiquette_prise() branche _branche() sur atlas.pose_decor.
  mesures()          -> chiffres de controle.
Reperes : x = abscisse mm le long de la courbe commune (a gauche elle croit vers le haut du montant, a droite vers le bas) ; t = mm vers le bas du montant ; s = mm sur l'ebrasement depuis le pli du montant, vers la glace ; h = mm au-dessus de l'ebrasement."""
'''+t[j:]
i=t.index("FENTE_T, FENTE_S"); j=t.index('MAT, NOIR = "z_sable"')
t=t[:i]+'''S_L, H_L = 51.0, 30.0                                                                 # bord de la levre : distance au pli, hauteur au-dessus de l'ebrasement
D_P = 5.0                                                                             # ou la plaque quitte l'arrondi du pli
BOUT_L, BOUT_P = (-23.0, 4.0, 96.0, 122.0), (20.0, 27.0, 134.0, 141.0)                # t des quatre aretes (pied et haut de la rampe du haut, haut et pied de celle du bas) : a la levre, au pli
ARR = .20                                                                             # arrondi des aretes, en part de la rampe
E_A, E_B = 6.0, 3.6                                                                   # levre : demi-ellipse (vers la glace, demi-epaisseur)
S_PIED = 59.0                                                                         # pied du flanc cote glace, la ou la fente est fermee
G_T, G_S = [-10., 15., 30., 45., 60., 75., 90., 110.], [66., 66., 65., 63.3, 61.9, 60.5, 59.5, 59.]          # bord de la fente cote glace
F_H, F_B = 1.0, 97.0                                                                  # ses deux bouts
P_F, R_LG = 7.0, 1.1                                                                  # fond noir sous l'ebrasement ; arrondi du bord cote glace
T0, T1 = -52.0, 172.0                                                                 # etendue du morceau remplace
'''+t[j:]
i=t.index("# ------------------------------------------------------------------ creux et fente"); j=t.index("def _couture(")
t=t[:i]+'''# ------------------------------------------------------------------ plaque, levre et fente
def _coude(x, w=ARR):
    """0 avant 0, 1 apres 1, droite entre les deux, coudes arrondis sur 2 w"""
    g = lambda v: (np.clip(v, -w, w) + w) ** 2 / (4 * w) + np.maximum(v - w, 0); return g(np.asarray(x, float)) - g(np.asarray(x, float) - 1)


class Creux:
    def __init__(s, cote):
        import pieces6_fente as PF
        m, l, x, n = _ordinaire(cote); s.cote = cote; s.x0, s.sg = HAUT_X[cote]; k = ECH[cote]; a, b = sorted((s.x0 + s.sg * T0 * k, s.x0 + s.sg * T1 * k)); s.c = contour() if cote > 0 else PF.contour_droite(); G = m.V.reshape(12, n + 1, 3)
        ok = np.flatnonzero((x > a - 120) & (x < b + 120)); assert (np.diff(ok) == 1).all(); s.ia, s.ib = np.flatnonzero(x[ok] <= a)[-1] + ok[0], np.flatnonzero(x[ok] >= b)[0] + ok[0]; s.l, s.x = l, x
        s.N = PF.Nappe(G, l, None, s.ia - 3, s.ib + 4); assert s.N.e < .02, s.N.e
        s.lg = np.arange(l[s.ia] - 2, l[s.ib] + 2.1, 1.0); s.U = np.linspace(0, 1, 161) ** 1.2; P = np.stack([s.N.p(s.lg, np.full(len(s.lg), u)) for u in s.U]); s.S = np.r_[np.zeros((1, len(s.lg))), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)] * IN
        s.tg = s.t(s.lg); o = np.argsort(s.tg); s.ti, s.li = s.tg[o], s.lg[o]; ref = _u(K.normale(s.c.a(s.lg[len(s.lg) // 2:len(s.lg) // 2 + 1])))[0]; s.sn = 1.0 if s.N.n(s.lg[len(s.lg) // 2:len(s.lg) // 2 + 1], np.array([.02]))[0] @ ref > 0 else -1.0
    def t(s, l): return (np.interp(l, s.l[s.ia - 1:s.ib + 2], s.x[s.ia - 1:s.ib + 2]) - s.x0) * s.sg / ECH[s.cote]
    def l_(s, t): return np.interp(t, s.ti, s.li)
    def u(s, l, d):
        """parametre u de la nappe a d mm de l'arete"""
        d = np.broadcast_to(np.asarray(d, float), l.shape); f = np.clip(l - s.lg[0], 0, len(s.lg) - 1.001); i = f.astype(int); f = f - i; return np.array([np.interp(d[k], s.S[:, i[k]] * (1 - f[k]) + s.S[:, i[k] + 1] * f[k], s.U) for k in range(len(l))])
    def large(s, l): return np.interp(l, s.lg, s.S[-1])
    def nu(s, t, d):
        """point de l'ebrasement nu en (t, d), sa normale (vers le milieu de l'ouverture), son u, son l"""
        l = s.l_(t); u = np.clip(s.u(l, d), 0, 1); return s.N.p(l, u), s.sn * s.N.n(l, np.clip(u, .004, .996)), u, l
    def colonnes(s, tl):
        """tl : t des colonnes a la levre -> t(d) des colonnes, qui suivent les quatre aretes en biais"""
        a, b = tl.min(), tl.max(); tp = np.interp(tl, (a,) + BOUT_L + (b,), (a,) + BOUT_P + (b,)); return lambda d: tp + (tl - tp) * np.clip(np.asarray(d, float) / S_L, 0, 1)
    def haut(s, tl): A, B, C, D = BOUT_L; return _coude((tl - A) / (B - A)) * (1 - _coude((tl - C) / (D - C)))
    def rangs(s, tl):
        """points (rang, colonne, 3), u et l de chaque point, rangs noirs, colonnes ou la fente est ouverte"""
        T = s.colonnes(tl); r = s.haut(tl); c = _s(tl, F_H, F_H + 6) * (1 - _s(tl, F_B - 6, F_B)); w = np.clip(r * 3.2, 0, 1); ea, eb = E_A * w, E_B * w; W = s.large(s.l_(T(99.)))
        hors = 1 - _s(tl, BOUT_L[0] - 26, BOUT_L[0] - 6) * (1 - _s(tl, BOUT_L[3] + 6, BOUT_L[3] + 26)); mix = lambda A_, B_, q: A_ * (1 - q)[:, None] + B_ * q[:, None]; P, U, L, noir = [], [], [], []
        def met(p, d, n=0): _, _, u, l = s.nu(T(d), d); P.append(p); U.append(u); L.append(l); noir.append(n)
        p0, _, _, _ = s.nu(T(D_P), D_P); pl, nl, _, _ = s.nu(T(S_L), S_L); lev = pl + nl * (H_L / IN); e1 = _u(lev - p0); lo = _u(np.gradient(lev, axis=0)); e2 = np.cross(lo, e1); e2 = _u(e2 * np.sign((e2 * nl).sum(1))[:, None])
        for d in (0., 1.8, 3.6): met(s.nu(T(d), d)[0], d)
        long = np.linalg.norm(lev - p0, axis=1); deb = 1 - ea / IN / long
        for f in (0, .06, .14, .24, .36, .49, .62, .74, .85, .94, 1.0): d = D_P + (S_L - D_P) * f * deb; b = s.nu(T(d), d)[0]; met(mix(b, p0 + (lev - p0) * (f * deb)[:, None], r), d)
        Lr = mix(pl, lev, r); ce = Lr - e1 * (ea / IN)[:, None] - e2 * (eb / IN)[:, None]; dg = np.interp(tl, G_T, G_S); ell = lambda z: ce + e1 * (ea / IN * math.sin(z))[:, None] + e2 * (eb / IN * math.cos(z))[:, None]; q0 = ell(math.radians(100)); fd, fn, _, _ = s.nu(T(S_PIED), S_PIED)
        # apres la levre : (ouvert, noir) ; ferme = flanc arrondi jusqu'au pied ; hors de la prise = nappe nue
        ouv = [(ell(math.radians(z)), 0) for z in (20, 40, 60, 80, 100, 120, 140, 158)] + [(ell(math.pi), 1)]; b1, n1, _, _ = s.nu(T(33.), 33.); ouv += [(ell(math.pi) - e1 * (15 / IN) - e2 * (1.0 / IN), 1), (b1 - n1 * (P_F / IN), 1)]
        b2, n2, _, _ = s.nu(T(dg - R_LG), dg - R_LG); ouv += [(b2 - n2 * (P_F / IN), 1), (b2 - n2 * (1.9 / IN), 0), (b2 - n2 * (R_LG / IN), 0)]
        for z in (35, 65): b, n, _, _ = s.nu(T(dg - R_LG * (1 - math.sin(math.radians(z)))), dg - R_LG * (1 - math.sin(math.radians(z)))); ouv.append((b - n * (R_LG * (1 - math.sin(math.radians(z))) / IN), 0))
        n_ = len(ouv)
        for k, (o, no) in enumerate(ouv):
            if k < 5: fe = ell(math.radians(20 + 20 * k))
            else: v = (k - 4) / (n_ - 4); bz = 1 - v; fe = q0 * (bz * bz)[None] if 0 else q0 * bz ** 2 + (fd + (q0 - fd) * .18) * (2 * bz * v) + fd * v ** 2          # flanc puis conge au pied
            dn = S_L - ea * 0 + (dg - S_L) * (k + 1) / (n_ + 1); dn = dn * (1 - hors) + hors * (S_L + (W - S_L) * .55 * (k + 1) / (n_ + 1)); nu = s.nu(T(dn), dn)[0]; k0 = np.clip(r * 14, 0, 1); met(mix(nu, mix(fe, o, c), k0), dn, no)
        de = dg * (1 - hors) + hors * (S_L + (W - S_L) * .55)
        for f in (0, .3, .62, 1.0): d = de + (W - de) * f; met(s.nu(T(d), d)[0], d)
        return np.array(P), np.array(U), np.array(L), noir, c


'''+t[j:]
i=t.index("def ebrasement(cote=1):"); j=t.index("# ------------------------------------------------------------------ etiquette")
t=t[:i]+'''def ebrasement(cote=1):
    import pieces6_fente as PF
    m, l, x, n = _ordinaire(cote); S = Creux(cote); _M["S", cote] = S; ia, ib = S.ia, S.ib; st = lambda j, i: j * (n + 1) + i; F = [[st(j, i), st(j, i + 1), st(j + 1, i + 1), st(j + 1, i)] for i in range(n) if not (ia - 1 <= i <= ib) for j in range(11)]; T = [MAT] * len(F)
    A, B, C, D = BOUT_L; g = np.arange(l[ia], l[ib] + .1, .25); t = S.t(g); pas = np.interp(t, [T0, A - 14, A - 6, A + 5, A + 9, B - 7, B - 3, B + 6, B + 11, C - 11, C - 6, C + 5, C + 8, D - 9, D - 5, D + 6, D + 14, T1], [8, 5, 1.6, 1.6, 3.2, 3.2, 1.1, 1.1, 5.5, 5.5, 1.1, 1.1, 3.2, 3.2, 1.6, 1.6, 5, 8.0]); q = np.r_[0, np.cumsum(.25 / pas[1:])]; lz = np.interp(np.linspace(0, q[-1], int(math.ceil(q[-1])) + 1), q, g); nz = len(lz); tz = S.t(lz)
    P, Ds, Lz, nr, ouv = S.rangs(tz); R = len(P); No = np.array([S.sn * S.N.n(Lz[j], np.clip(Ds[j], .004, .996)) for j in range(R)])
    # normales : moyenne des faces voisines ponderee par leur aire ; celles de la nappe ordinaire aux deux bouts du morceau
    f = np.cross(P[1:, :-1] - P[:-1, 1:], P[1:, 1:] - P[:-1, :-1]); f = f * np.sign((f[:3] * (No[:3, :-1] + No[1:4, 1:])).sum()); Ac = np.zeros_like(P); Ac[:-1, :-1] += f; Ac[1:, :-1] += f; Ac[:-1, 1:] += f; Ac[1:, 1:] += f; Nn = _u(Ac); mb = (_s(tz, T0 + 4, T0 + 14) * (1 - _s(tz, T1 - 18, T1 - 6)))[None, :, None]; Nn = _u(Nn * mb + No * (1 - mb))
    tot = 12 * (n + 1); z = lambda j, i: tot + (j - 1) * nz + i; Z = np.arange(ia, ib + 1); s = np.r_[np.zeros((1, nz)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)] * IN; U = np.stack([Lz[1:], s[1:]], -1).reshape(-1, 2)
    VV, NN, UU = np.r_[m.V, P[1:].reshape(-1, 3)], np.r_[m.N, Nn[1:].reshape(-1, 3)], np.r_[m.UV, U]; E = _couture([st(0, i) for i in Z], [z(1, i) for i in range(nz)], l[Z], Lz[1], 1)
    for c0, c, k, w in ((ia - 1, ia, 0, 1), (ib + 1, ib, nz - 1, -1)): ub = Ds[:, k].copy(); ub[0], ub[-1] = 0, 1; E += _couture([st(j, c0) for j in range(12)], [st(0, c)] + [z(j, k) for j in range(1, R)], np.linspace(0, 1, 12) ** 1.25, np.maximum.accumulate(ub), w)
    F += E; T += [MAT] * len(E); noir = np.minimum(ouv[:-1], ouv[1:]) > .45
    for j in range(1, R - 1):
        for i in range(nz - 1): F.append([z(j, i), z(j, i + 1), z(j + 1, i + 1), z(j + 1, i)]); T.append(NOIR if nr[j] and noir[i] else MAT)
    r = _oriente(_soude(Maille(VV, NN, np.array(F), UU, np.array(T, object)))); r = PF.assemble(r, n, PF.perce(cote, m, l, x)); return K.detend(r)


'''+t[j:]
i=t.index("def mesures():"); t=t[:i]+'''def mesures():
    r = {}
    for c in (1, -1):
        if ("S", c) not in _M: continue
        S = _M["S", c]; r[c] = dict(hauteur_levre=H_L, epaisseur_levre=2 * E_B, longueur_levre=round((BOUT_L[2] - BOUT_L[1]) * ECH[c], 1), longueur_au_pied=round((BOUT_L[3] - BOUT_L[0]) * ECH[c], 1), ebrasement=round(float(S.large(np.array([(S.lg[0] + S.lg[-1]) / 2]))[0]), 1))
    return r
'''
open(f,"w",encoding="utf-8",newline="").write(t.replace("\n","\r\n") if crlf else t); print("ecrit")
