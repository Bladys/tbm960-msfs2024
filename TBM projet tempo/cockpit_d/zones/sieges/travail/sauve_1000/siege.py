# -*- coding: utf-8 -*-
"""siege.py : la forme basse du siege en cuir, en quadrangles, avec pour chaque coin son panneau et ses coordonnees (t, q) sur la nappe d'origine.

Chaque Panneau connait la surface exacte S(t, q) dont il sort : la cuisson et la forme haute la relisent. Rendu : dict noeud -> liste de panneaux.
Reperes : les noeuds de l'assise sont dans S ; ceux du dossier dans D (X, h, f), poses ensuite par pose_dossier()."""
import numpy as np
from noyau import *
import cuirs as C


def pas_courbure(c, n, a=0.0, b=None, k0=.004, force=()):
    """n + 1 abscisses serrees la ou la courbe tourne (ecart de corde egal), avec des abscisses imposees."""
    b = c.L if b is None else b; s = np.linspace(a, b, 3000); T = c.T(s); k = np.linalg.norm(np.gradient(T, s, axis=0), axis=1); k = np.convolve(np.pad(k, 40, mode="edge"), np.ones(81) / 81, "valid"); w = np.sqrt(k + k0 * .25); F = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(s))]; x = np.interp(np.linspace(0, F[-1], n + 1), F, s)
    for f in sorted(force):
        i = int(np.argmin(np.abs(x - f)))
        if i in (0, n): x = np.sort(np.r_[x, f])
        else: x[i] = f
    return np.unique(np.round(x, 5))


class Panneau:
    """Grille basse d'une nappe. F(t, q) : points ; ts, qs : lignes de la grille ; retourne : sens des faces ; genre : ce qu'il faut peindre dessus ; miroir : copie cote allee (x -> -x) qui partage ses pixels ; densite : poids des pixels."""

    def __init__(s, nom, F, ts, qs, genre, retourne=False, miroir=False, densite=1.0, normale=None, trous=None, info=None, F0=None, Fp=None):
        s.F0, s.Fp = F0, Fp                              # F0 : cuir tendu, pour les normales des sommets ; Fp : cuir complet (fronces, plis), pour la peinture
        s.nom, s.F, s.ts, s.qs, s.genre, s.ret, s.miroir, s.densite, s.fn, s.info = nom, F, np.asarray(ts, float), np.asarray(qs, float), genre, retourne, miroir, densite, normale, info or {}; s.trous = trous

    def grille(s, kt=1, kq=1):
        ts, qs = raffine(s.ts, kt) if kt > 1 else s.ts, raffine(s.qs, kq) if kq > 1 else s.qs; T, Q = np.meshgrid(ts, qs, indexing="ij"); f = grille(len(ts), len(qs), s.ret)
        if s.trous is not None:
            i, j = np.divmod(np.arange((len(ts) - 1) * (len(qs) - 1)), len(qs) - 1); f = f[~s.trous((ts[i] + ts[i + 1]) / 2, (qs[j] + qs[j + 1]) / 2)]
        return T.ravel(), Q.ravel(), f

    def Ns(s, t, q): return s.N(t, q, getattr(s, "F0", None))

    def Np(s, t, q): return s.N(t, q, getattr(s, "Fp", None))

    def N(s, t, q, F=None):
        """Normale exacte, vers l'exterieur du volume. La ou la nappe se pince (pole d'une joue, pointe d'un flanc), elle est lue un peu plus loin du bord."""
        F = F or s.F; t, q = np.asarray(t, float), np.asarray(q, float)
        if s.fn is not None: return s.fn(t, q)
        t, q = np.broadcast_arrays(t, q); lo, hi = s.ts.min(), s.ts.max(); dq = .01 * np.ptp(s.qs); b0 = np.maximum(q - dq, s.qs.min()); b1 = np.minimum(q + dq, s.qs.max()); large = np.linalg.norm(F(t, b1) - F(t, b0), axis=-1) / np.maximum(b1 - b0, 1e-9) * np.ptp(s.qs)
        t = np.where(large < .8, t + np.sign((lo + hi) / 2 - t) * .006 * (hi - lo), t)
        dt, dq = .02 * max(np.ptp(s.ts) / 100, 1e-3), .02 * max(np.ptp(s.qs) / 100, 1e-5); lo, hi = s.ts.min(), s.ts.max(); a = F(np.minimum(t + dt, hi), q) - F(np.maximum(t - dt, lo), q); lo, hi = s.qs.min(), s.qs.max(); b = F(t, np.minimum(q + dq, hi)) - F(t, np.maximum(q - dq, lo)); n = np.cross(a, b); return u(n) * (-1 if s.ret else 1)


QB = [1, 1.05, 1.16, 1.33, 1.5, 1.62, 1.72, 1.80, 1.87, 1.94, 2.0]      # colonnes du bourrelet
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


def bavette(c):
    """Bande de cuir au fond du pli entre l'assise et le dossier : on ne voit pas a travers le siege. Elle part juste sous le bord arriere arrondi et s'arrete a 2 mm du dossier."""
    from scipy.interpolate import LinearNDInterpolator
    d = C.dossier(); t, q = np.meshgrid(np.linspace(0, 130, 70), np.linspace(-2, 2, 121), indexing="ij"); S = C.pose_dossier(d.dessus(t, q, 0)).reshape(-1, 3); I = LinearNDInterpolator(S[:, :2], S[:, 2]); b = c.dessus(np.zeros(241), np.linspace(-2, 2, 241), 0); X = np.linspace(-196, 196, 137); yf = np.interp(X, b[:, 0], b[:, 1]) - 2.0 - 5.0 * lisse(np.abs(X), 118, 138); yr = np.maximum(yf - 6.0, -160.0); zr = I(np.clip(X, -186, 186), np.maximum(yr, -150)) + 2.0; assert np.isfinite(zr).all()
    def F(x, w):
        x, w = np.broadcast_arrays(np.asarray(x, float), np.asarray(w, float)); g = lambda a: np.interp(x, X, a); return np.stack([x, g(yf) * (1 - w) + g(yr) * w, (C.Z_ARR - .4) * (1 - w) + g(zr) * w], -1)
    return Panneau("assise_bavette", F, [-194, -172, -138, -118, -60, 0, 60, 118, 138, 172, 194], [0, 1], "coque", False, densite=.35)


def assise():
    c = C.assise(); tc, S = c.t_couture, c.t_sillons; R = c.bout[0]; ts = np.r_[[0, .035 * R, .16 * R, .48 * R], R + pas_courbure(c.E, 27, force=(tc,))[1:] * (1 - R / c.L)]; i = int(np.argmin(np.abs(ts - tc))); ts[i] = tc; ts = np.unique(np.r_[ts, R, tc - 6, tc + 6]); ts = ts[(np.abs(ts - tc) < 1e-6) | (np.abs(np.abs(ts - tc) - 6) < 1e-6) | (np.abs(ts - tc) > 11)]; ts, mil = rangs_fronces(ts, S)
    tb = ts[np.argmin(np.abs(ts - c.E.abscisse(1, -150.0, 320)))]; P = volume(c, "assise", ts, [tc], coupe_=tb, milieux=mil); L = c.L
    xb = lambda t: c.flanc(t, 1.0)[..., 0]
    def dessous(t, x):                                    # du bout du bec vers l'arriere
        t, x = np.broadcast_arrays(np.asarray(t, float), np.asarray(x, float)); p = c.flanc(t, 1.0); return np.stack([p[..., 0] * x, p[..., 1], p[..., 2]], -1)
    P.append(Panneau("assise_dessous", dessous, ts, [-1, 1], "cache", True, densite=.15))
    q = np.r_[-np.array(QR[::-1]), -np.array(QB[::-1][1:]), QC[1:-1], QB, QR[1:]]; w = np.array(WF); mir = np.array([-1, 1, 1])
    def boucle(t0):
        A = c.dessus(np.full(len(q), t0), q); D = c.flanc(np.full(len(w), t0), w); B = dessous(np.full(2, t0), np.array([1, -1])); return np.vstack([A, D, B, (D * mir)[::-1]])
    P.append(bavette(c)); return c, ts, P, [("assise_bec", boucle(L), (0, -.8, -.6)), ("assise_arriere", boucle(0.0), (0, 0, -1))]


XC = [-1, -.985, -.93, -.80, 0, .80, .93, .985, 1]      # colonnes de la coque


WD = [0, .05, .16, .42, .72, .90, .97, 1.0]                             # lignes du flanc du dossier


def dossier():
    c = C.dossier(); t1, t2 = c.t_reins, c.t_travers; ts = pas_courbure(c.E, 34, force=(t1, t2)); ts = np.unique(np.r_[ts, t1 - 6, t1 + 6, t2 - 6, t2 + 6]); g = lambda x: np.minimum(np.abs(x - t1), np.abs(x - t2)); ts = ts[(g(ts) < 1e-3) | (np.abs(g(ts) - 6) < 1e-3) | (g(ts) > 11)]; ts, mil = rangs_fronces(ts, c.t_sillons); P = volume(c, "dossier", ts, [t1, t2], milieux=mil, wf=WD); xb = lambda t: c.flanc(t, 1.0)[..., 0]
    def coque(t, x):
        """Dos : un creux de jonction au bord, puis un fond presque plat que recouvre le corps rigide (quincaillerie.dos_rigide)."""
        t, x = np.broadcast_arrays(np.asarray(t, float), np.asarray(x, float)); p = c.flanc(t, 1.0); d = np.abs(x); b = lisse(p[..., 1], -30, 60) * (1 - .55 * lisse(p[..., 1], 420, 580)); f = p[..., 2] - (3.5 * lisse(d, 1.0, .985) + 2.5 * lisse(d, .985, .93) + 1.5 * b * lisse(d, .93, .80)); return np.stack([p[..., 0] * x, p[..., 1], f], -1)
    P.append(Panneau("dossier_coque", coque, ts, XC[2:-2], "coque", False, densite=.28)); P.append(Panneau("dossier_coque_bord", coque, ts, XC[-3:], "coque", False, miroir=True, densite=.70)); q = np.r_[-np.array(QR[::-1]), -np.array(QB[::-1][1:]), QC[1:-1], QB, QR[1:]]; w = np.array(WD); mir = np.array([-1, 1, 1]); xc = np.array(XC)
    def boucle(t0):
        A = c.dessus(np.full(len(q), t0), q); D = c.flanc(np.full(len(w), t0), w); return np.vstack([A, D, coque(np.full(len(xc), t0), xc[::-1]), (D * mir)[::-1]])
    return c, ts, P, [("dossier_haut", boucle(c.L), (0, 0, -1), .7, "coque"), ("dossier_bas", boucle(0.0), (0, -1, 0))]


# ------------------------------------------------------------------ appuie-tete
def _quart(a, t0, t1, n, k0=.0016):
    """n + 1 abscisses entre t0 et t1 sur le contour de l'appuie-tete, serrees dans les virages."""
    t = np.linspace(t0, t1, 1500); p = a.boucle(t); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; T = u(np.gradient(p, s, axis=0)); k = np.linalg.norm(np.gradient(T, s, axis=0), axis=1); k = np.minimum(np.convolve(np.pad(k, 50, mode="edge"), np.ones(101) / 101, "valid"), .05); w = np.sqrt(k + k0); F = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(s))]; return np.interp(np.linspace(0, F[-1], n + 1), F, t)


XB = [-1, -.84, -.66, -.33, 0, .33, .66, .84, 1]          # colonnes de la bande


def appuie_tete(nr=7):
    """Bande en boucle fermee (devant, dessus, dos, dessous) et deux joues en grille carree ; entaille du devant pour les harnais."""
    a = C.AppuieTete(); n = 2 * nr; tt = np.linspace(0, .86, 4001); P = a.boucle(tt); trouve = lambda f, h, lo=0, hi=.86: float(tt[np.argmin(np.where((tt >= lo) & (tt <= hi), np.hypot(P[:, 0] - f, P[:, 1] - h), 1e9))])
    c0, c1, c2, c3 = trouve(88, 581), trouve(30, 713), trouve(-74, 698), trouve(-99, 583); entre = .86 + .14 * (12 + 44) / 78; haut = trouve(96, 612); q0 = _quart(a, c0, c1, n); i = 1 + int(np.argmin(np.abs(q0[1:-1] - haut))); q0[i] = haut
    q3 = _quart(a, c3, 1 + c0, n); i = 1 + int(np.argmin(np.abs(q3[1:-1] - entre))); q3[i] = entre; ts = np.r_[q0[:-1], _quart(a, c1, c2, n)[:-1], _quart(a, c2, c3, n)[:-1], q3]      # de c0 a 1 + c0
    B = lambda t, x: a.bande(np.asarray(t, float) % 1.0, x); vide = lambda t, x: (np.abs(x) < .66) & ((t < haut) | (t > entre)); pn = [Panneau("tete_bande", B, ts, XB, "tete", True, trous=vide, densite=.82, info=dict(a=a))]
    # joue : grille carree d'anneaux emboites, meme bord que la bande
    I, J = np.meshgrid(np.arange(-nr, nr + 1), np.arange(-nr, nr + 1), indexing="ij"); k = np.maximum(np.abs(I), np.abs(J)); per = np.where(J == -k, I + k, np.where(I == k, 2 * k + J + k, np.where(J == k, 4 * k + k - I, 6 * k + k - J))) % np.maximum(8 * k, 1); pos = per * nr / np.maximum(k, 1); T = np.interp(pos, np.arange(8 * nr + 1), ts); A = k / nr * np.pi / 2; T = T.ravel(); A = A.ravel()
    pn.append(Libre("tete_joue", lambda t, x: a.joue(x, np.asarray(t, float) % 1.0), T, A, grille(2 * nr + 1, 2 * nr + 1, True), "joue", miroir=True, densite=.8, info=dict(a=a), normale=lambda t, x: _nj(a, t, x)))
    # entaille : plafond incline et deux cotes
    xs = np.array([-.66, -.33, 0, .33, .66]); av, ar = a.bande(np.full(5, haut), xs), a.bande(np.full(5, entre), xs); m1 = av + np.array([0, 2.5, -4.0]); ent = lambda w, i: np.where((w <= .1)[..., None], av[i.astype(int)] + (m1 - av)[i.astype(int)] * (w / .1)[..., None], m1[i.astype(int)] + (ar - m1)[i.astype(int)] * ((w - .1) / .9)[..., None]); pn.append(Panneau("tete_entaille", lambda w, i: ent(np.asarray(w, float), np.rint(i)), [0, .1, .55, 1], np.arange(5), "entaille", False, densite=.5, normale=lambda w, i: np.broadcast_to(u(np.array([0, -.85, .45])), np.broadcast(w, i).shape + (3,))))
    r = np.r_[ts[ts >= entre - 1e-9], 1 + ts[(ts <= haut + 1e-9)][1:]]; r = np.unique(np.round(r, 9)); r = r[r <= 1 + haut + 1e-9]; bo = lambda sg: np.vstack([a.bande(r % 1.0, np.full(len(r), sg * .66)), ent(np.array([.1, .55]), np.full(2, 4 if sg > 0 else 0))]); return a, ts, pn, [("tete_entaille_d", bo(1), (-1, 0, 0)), ("tete_entaille_g", bo(-1), (1, 0, 0))]


def _nj(a, t, x):
    x = np.clip(np.asarray(x, float), 1e-3, np.pi / 2 - 1e-3); t = np.asarray(t, float); d1 = a.joue(x + 5e-4, t % 1.0) - a.joue(x - 5e-4, t % 1.0); d2 = a.joue(x, (t + 2e-4) % 1.0) - a.joue(x, (t - 2e-4) % 1.0); return -u(np.cross(d1, d2))


class Libre(Panneau):
    """Panneau dont les sommets ne sont pas en lignes et colonnes : (t, q) par sommet et faces donnees."""

    def __init__(s, nom, F, T, Q, f, genre, miroir=False, densite=1.0, normale=None, info=None):
        s.nom, s.F, s.T, s.Q, s.f, s.genre, s.miroir, s.densite, s.fn, s.info = nom, F, T, Q, f, genre, miroir, densite, normale, info or {}; s.ret = False; s.trous = None; s.ts, s.qs = np.unique(T), np.unique(Q)

    def grille(s, kt=1, kq=1): return s.T, s.Q, s.f


# ------------------------------------------------------------------ accoudoir
def accoudoir():
    a = C.Accoudoir(); m = a.H.abscisse(1, 0.0, 150.0); t = np.r_[np.linspace(0, .075, 5), .16, .30, .46, .62, .76, .86, .91, np.linspace(.94, 1, 5)]; ts = np.r_[t * m, (a.L - t[::-1] * (a.L - m))[1:]]; xs = [-1, -.8, -.35, .35, .8, 1]; pn = [Panneau("bras_bande", a.bande, ts, xs, "bras", False, densite=.9, info=dict(a=a))]
    w = [0, .04, .14, .5, .86, .96, 1]; pn.append(Panneau("bras_joue", a.joue, t, w, "bras_joue", False, miroir=True, densite=.9, info=dict(a=a))); return a, ts, pn, []
