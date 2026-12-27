# -*- coding: utf-8 -*-
"""Refonte du 25/12 : siege.py suit les nouvelles nappes (bande cousue de 20 mm, flanc bombe, fronces du coin avant avec des rangs locaux, arriere arrondi)."""
import os
f = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/siege.py"; t = open(f, encoding="utf8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:80]); t = t.replace(a, b)
rem('''trous=None, info=None):
        s.nom, s.F,''', '''trous=None, info=None, F0=None, Fp=None):
        s.F0, s.Fp = F0, Fp                              # F0 : cuir tendu, pour les normales des sommets ; Fp : cuir complet (fronces, plis), pour la peinture
        s.nom, s.F,''')
rem('''    def N(s, t, q):
        """Normale exacte, vers''', '''    def Ns(s, t, q): return s.N(t, q, getattr(s, "F0", None))

    def Np(s, t, q): return s.N(t, q, getattr(s, "Fp", None))

    def N(s, t, q, F=None):
        """Normale exacte, vers''')
rem("t, q = np.asarray(t, float), np.asarray(q, float)\n        if s.fn is not None", "F = F or s.F; t, q = np.asarray(t, float), np.asarray(q, float)\n        if s.fn is not None")
i = t.index("        t, q = np.broadcast_arrays(t, q); lo, hi = s.ts.min()"); j = t.index("QB = ["); t = t[:i] + t[i:j].replace("s.F(", "F(") + t[j:]
i = t.index("QB = ["); j = t.index("def bavette("); t = t[:i] + '''QB = [1, 1.05, 1.16, 1.33, 1.5, 1.62, 1.72, 1.80, 1.87, 1.94, 2.0]      # colonnes du bourrelet
QR = [2.0, 2.175, 2.5, 2.825, 3.0]                                       # colonnes de la bande : bords, creux des deux rangs de points, dos du ruban
QC2 = [0, .48, .82, .95, 1]                                              # demi-panneau central, en miroir
QC = [-1, -.95, -.82, -.48, 0, .48, .82, .95, 1]                         # panneau central entier (bouchons)
WF = [0, .08, .24, .48, .72, .88, .96, 1.0]                              # lignes du flanc : bombe, puis bord roule
QFIN = 1.72                                                              # les rangs de plus des fronces commencent ici sur le bourrelet


def nappe_fine(nom, F, ts, qs, milieux, q0, q1, genre, ret, densite, info, F0, Fp, large):
    """Grille ts x qs avec un rang de plus, au milieu de certains intervalles, entre les colonnes q0 et q1 : la maille suit les fronces sans alourdir le reste. Raccords en triangles, aucune arete ouverte."""
    ts, qs = np.asarray(ts, float), np.asarray(qs, float); nt, nq = len(ts), len(qs); T, Q = [x.ravel().tolist() for x in np.meshgrid(ts, qs, indexing="ij")]; act = (qs >= q0 - 1e-9) & (qs <= q1 + 1e-9); M = {}
    for i, m in milieux.items():
        for j in np.nonzero(act)[0]: M[i, int(j)] = len(T); T.append(float(m)); Q.append(float(qs[j]))
    f = []
    for i in range(nt - 1):
        for j in range(nq - 1):
            a, b, c, d = i * nq + j, (i + 1) * nq + j, (i + 1) * nq + j + 1, i * nq + j + 1; g, h = M.get((i, j)), M.get((i, j + 1))
            if g is not None and h is not None: f += [(a, g, h, d), (g, b, c, h)]
            elif h is not None: f += [(a, b, h, h), (b, c, h, h), (h, d, a, a)]
            elif g is not None: f += [(a, g, d, d), (g, c, d, d), (g, b, c, c)]
            else: f.append((a, b, c, d))
    f = np.array(f); f = f[:, ::-1] if ret else f; p = Libre(nom, F, np.array(T), np.array(Q), f, genre, miroir=True, densite=densite, info=info); p.ret = ret; p.F0, p.Fp = F0, Fp; p.depart = lambda t, q: np.stack([np.asarray(q, float) * large, np.asarray(t, float)], 1); p.pleine = (ts, qs); return p


def volume(c, nom, ts, h_couture, coupe_=None, milieux=None, dens=(1.0, .82), dens_bande=1.4, dens_flanc=.76, wf=WF):
    """Panneaux d'un coussin ferme : centre, bourrelet, bande du ruban, flanc ; chaque moitie est le miroir de l'autre et partage ses pixels.
    coupe_ : abscisse au-dela de laquelle le cuir est vu de plus loin (bec de l'assise) : autre ilot, un peu moins dense. milieux : abscisses des rangs de plus (fronces)."""
    r = c.sens < 0; P = []; Z = [("", ts, dens[0])] if coupe_ is None else [("", ts[ts <= coupe_ + 1e-6], dens[0]), ("_bec", ts[ts >= coupe_ - 1e-6], dens[1])]; F0, Fp = (lambda t, q: c.dessus(t, q, 0)), (lambda t, q: c.dessus(t, q, 2)); ml = np.asarray(sorted(milieux if milieux is not None else []))
    for s, tt, d in Z:
        i = dict((int(np.searchsorted(tt, m) - 1), m) for m in ml if tt[0] < m < tt[-1])
        P.append(Panneau(nom + "_centre" + s, c.dessus, tt, QC2, "centre", r, miroir=True, densite=d, info=dict(c=c, couture=h_couture), F0=F0, Fp=Fp))
        P.append(nappe_fine(nom + "_bourrelet" + s, c.dessus, tt, QB, i, QFIN, 2.0, "bourrelet", r, d, dict(c=c, couture=h_couture), F0, Fp, 105.0))
        P.append(nappe_fine(nom + "_ruban" + s, c.dessus, tt, QR, i, 2.0, 2.0, "ruban", r, d * dens_bande, dict(c=c), F0, Fp, C.BANDE))
        P.append(Panneau(nom + "_flanc" + s, c.flanc, tt, wf, "flanc", r, miroir=True, densite=d * dens_flanc, info=dict(c=c)))
    return P


def rangs_fronces(ts, S, n0=1.0):
    """Met les sillons des fronces sur des rangs de la grille ; rend les rangs et le milieu de chaque fronce."""
    ts = ts[(ts < S[0] - 5) | (ts > S[-1] + 5)]; return np.unique(np.r_[ts, S]), (S[1:] + S[:-1]) / 2


''' + t[j:]
# bavette : part du bord arriere arrondi
i = t.index("def bavette("); j = t.index("def assise("); t = t[:i] + '''def bavette(c):
    """Bande de cuir au fond du pli entre l'assise et le dossier : on ne voit pas a travers le siege. Elle part juste sous le bord arriere arrondi et s'arrete a 2 mm du dossier."""
    from scipy.interpolate import LinearNDInterpolator
    d = C.dossier(); t, q = np.meshgrid(np.linspace(0, 130, 70), np.linspace(-2, 2, 121), indexing="ij"); S = C.pose_dossier(d.dessus(t, q, 0)).reshape(-1, 3); I = LinearNDInterpolator(S[:, :2], S[:, 2]); b = c.dessus(np.zeros(241), np.linspace(-2, 2, 241), 0); X = np.linspace(-196, 196, 137); yf = np.interp(X, b[:, 0], b[:, 1]) - 2.0 - 5.0 * lisse(np.abs(X), 118, 138); yr = np.maximum(yf - 6.0, -160.0); zr = I(np.clip(X, -186, 186), np.maximum(yr, -150)) + 2.0; assert np.isfinite(zr).all()
    def F(x, w):
        x, w = np.broadcast_arrays(np.asarray(x, float), np.asarray(w, float)); g = lambda a: np.interp(x, X, a); return np.stack([x, g(yf) * (1 - w) + g(yr) * w, (C.Z_ARR - .4) * (1 - w) + g(zr) * w], -1)
    return Panneau("assise_bavette", F, [-194, -172, -138, -118, -60, 0, 60, 118, 138, 172, 194], [0, 1], "coque", False, densite=.35)


''' + t[j:]
i = t.index("def assise("); j = t.index("    xb = lambda t: c.flanc(t, 1.0)[..., 0]\n    def dessous"); t = t[:i] + '''def assise():
    c = C.assise(); tc, S = c.t_couture, c.t_sillons; R = c.bout[0]; ts = np.r_[[0, .035 * R, .16 * R, .48 * R], R + pas_courbure(c.E, 27, force=(tc,))[1:] * (1 - R / c.L)]; i = int(np.argmin(np.abs(ts - tc))); ts[i] = tc; ts = np.unique(np.r_[ts, R, tc - 6, tc + 6]); ts = ts[(np.abs(ts - tc) < 1e-6) | (np.abs(np.abs(ts - tc) - 6) < 1e-6) | (np.abs(ts - tc) > 11)]; ts, mil = rangs_fronces(ts, S)
    tb = ts[np.argmin(np.abs(ts - c.E.abscisse(1, -150.0, 320)))]; P = volume(c, "assise", ts, [tc], coupe_=tb, milieux=mil); L = c.L
''' + t[j:]
rem("        A = c.dessus(np.full(len(q), t0), q); D = c.flanc(np.full(len(w), t0), w); B = dessous(np.full(2, t0), np.array([1, -1]))", "        A = c.dessus(np.full(len(q), t0), q); D = c.flanc(np.full(len(w), t0), w); B = dessous(np.full(2, t0), np.array([1, -1]))")
i = t.index("def dossier():"); j = t.index("    def coque(t, x):"); t = t[:i] + '''WD = [0, .05, .16, .42, .72, .90, .97, 1.0]                             # lignes du flanc du dossier


def dossier():
    c = C.dossier(); t1, t2 = c.t_reins, c.t_travers; ts = pas_courbure(c.E, 34, force=(t1, t2)); ts = np.unique(np.r_[ts, t1 - 6, t1 + 6, t2 - 6, t2 + 6]); g = lambda x: np.minimum(np.abs(x - t1), np.abs(x - t2)); ts = ts[(g(ts) < 1e-3) | (np.abs(g(ts) - 6) < 1e-3) | (g(ts) > 11)]; ts, mil = rangs_fronces(ts, c.t_sillons); P = volume(c, "dossier", ts, [t1, t2], milieux=mil, wf=WD); xb = lambda t: c.flanc(t, 1.0)[..., 0]
''' + t[j:]
rem("q = np.r_[-np.array(QR[::-1]), -np.array(QB[::-1][1:]), QC[1:-1], QB, QR[1:]]; w = np.array(WF); mir = np.array([-1, 1, 1]); xc = np.array(XC)", "q = np.r_[-np.array(QR[::-1]), -np.array(QB[::-1][1:]), QC[1:-1], QB, QR[1:]]; w = np.array(WD); mir = np.array([-1, 1, 1]); xc = np.array(XC)")
open(f + ".neuf", "w", encoding="utf8", newline="\n").write(t); os.replace(f + ".neuf", f); print("siege.py ecrit", len(t))
# mailles : normales tendues aux sommets, depliage des nappes libres depuis leurs coordonnees
f = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/mailles.py"; t = open(f, encoding="utf8").read()
rem("T, Q, f = p.grille(); V = p.F(T, Q); N = p.N(T, Q); uv, sv", "T, Q, f = p.grille(); V = p.F(T, Q); N = p.Ns(T, Q) if hasattr(p, \"Ns\") else p.N(T, Q); uv, sv")
rem("    if libre: uv0 = V[:, [2, 1]].copy()", "    if libre: uv0 = p.depart(T, Q) if hasattr(p, \"depart\") else V[:, [2, 1]].copy()")
rem("ref = V[:, 1] if libre else T;", "ref = V[:, 1] if libre and not hasattr(p, \"depart\") else T;")
open(f + ".neuf", "w", encoding="utf8", newline="\n").write(t); os.replace(f + ".neuf", f); print("mailles.py ecrit")
