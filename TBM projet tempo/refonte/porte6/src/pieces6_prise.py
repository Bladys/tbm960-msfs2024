# -*- coding: utf-8 -*-
"""Prises de main des deux montants obliques, VERSION 8 (27/12, 1 h), d'apres le vrai 960 N1253C (refs/video_n1253c, images 02, 24, 20, 05, 06). Versions d'avant : pieces6_prise_v1.py a _v7.py.
AUCUNE ouverture dans la face interieure du montant. L'arete du montant file droit, sans interruption ; une languette moulee nait SOUS elle, sur l'ebrasement, RETRAIT mm derriere la face, et depasse VERS LA VITRE : en plan, un trapeze (depart haut court, long bord droit parallele au montant, bout bas en pente douce, angles ronds) ; les doigts passent derriere, cote vitre, dans une poche sombre. La meme a droite, sur le montant fixe.
  contour()          -> Courbe : ouverture de la glace de porte dans la garniture (vitre_porte, elargie au coin avant bas par pieces6_fente). pieces6_porte.vitre_poignee() la rend.
  ebrasement(cote)   -> Maille : tour complet de la glace (1 : porte ; -1 : glace droite), avec la languette et la fente de desembuage. Memes stations que le panneau, donc bord a bord.
  etiquette_prise()  -> dict de DECORS (pose_decor), image pp_etiquette_prise : « HANDLE HERE », a plat sur la face CABINE du montant, au-dessus de la languette, pointe vers elle.      dessine(dossier) ecrit l'image (Pillow, hors de Blender).
  decolle(etiquette, garniture) : ecarte l'etiquette de 0,32 mm au moins de la garniture. APPLIQUE TOUT SEUL : etiquette_prise() branche _branche() sur atlas.pose_decor.
  mesures()          -> chiffres de controle.
Reperes : x = abscisse mm le long de la courbe commune (a gauche elle croit vers le haut du montant, a droite vers le bas) ; en coupe, w = mm vers la vitre depuis le bord de l'ouverture, d = mm sous la face."""
import math
import numpy as np
import peau as K
from peau import Maille, Courbe, IN

HAUT_X = {1: (465.0, -1), -1: (1597.0, 1)}                                            # x du depart haut de la languette, sens de la descente : 32 % du bord oblique depuis le haut
LONG, AVANCE = {1: 196.0, -1: 182.0}, {1: 35.5, -1: 32.0}                             # un tiers du bord oblique ; avance comptee du bord de l'ouverture : 6 a 6,5 % de la longueur du bord oblique (fiche : 6 %)
P_H, P_B = 60.0, 32.0                                                                 # pentes (degres) des deux bouts : haut court, bas doux
R_L = 5.0                                                                             # mm : arrondi du bord libre ; la languette a deux fois cette epaisseur
R_C = 4.0                                                                             # conge du fond de la poche
CREUX = .5                                                                            # leger creux de la face, borde d'un bourrelet
RETRAIT, K_R = 3.0, 3.5                                                               # la face de la languette est a RETRAIT mm sous celle du montant ; K_R : douceur du pli concave entre l'arete du montant et elle
RA, RB, RC_, RD = 13, 10, 9, 10                                                        # rangs : face, bord rond, dessous et conge, reste de l'ebrasement
MAT, NOIR = "z_sable", "noir_mat"
_M = {}


def _s(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * t * (10 - 15 * t + 6 * t * t)
def _u(v): return K._unit(np.asarray(v, float))


def contour():
    if "ct" not in _M: c = K.C("vitre_porte"); l = c.l[:len(c.q)]; import pieces6_fente as PF; g = PF.recul(l, 1); q = c.q.copy(); k = np.flatnonzero(g > 1e-6); q[k] += c.normale(l[k], 4.0) * (g[k] / IN)[:, None]; q = np.roll(q, -int(np.argmin(abs(l - 1000.0))), 0); _M["ct"] = Courbe(q, True, "vitre_porte6")          # la courbe part du haut arriere : le coin avant bas (fente) et la prise de main sont loin de sa couture
    return _M["ct"]


def _ordinaire(cote=1):
    """la nappe de K.ebrasement sans detente, ses stations, leur abscisse sur la courbe commune, leur nombre"""
    if cote not in _M:
        import pieces6_porte as M, pieces6_fente as PF
        c, nom, co = (M.vitre_poignee(), "vitre_porte6", "vitre_porte") if cote > 0 else (PF.contour_droite(), "vitre_droite6", "vitre_droite"); l = c.stations(24); x = K.C(co).proche(c.a(l))[0]; _M[cote] = (K.ebrasement(nom, 12.0, bord_mm=PF.bords(x, cote), rangs=11, pas_mm=24, tendre=False), l, x, len(l))
    return _M[cote]


# ------------------------------------------------------------------ languette
def avance(x, cote):
    """de 0 a 1 : avance de la languette le long du montant ; trapeze aux angles arrondis par une moyenne glissante de 40 mm (nul net aux deux bouts)"""
    x0, s = HAUT_X[cote]; A, L = AVANCE[cote], LONG[cote]; t = (np.asarray(x, float) - x0) * s; g = np.linspace(-20, 20, 41); w = np.cos(g / 40 * math.pi) ** 2; w /= w.sum(); u = t[..., None] + g; f = np.interp(u, [0, A / math.tan(math.radians(P_H)), L - A / math.tan(math.radians(P_B)), L], [0, 1, 1, 0]); return (f * w).sum(-1)


class Languette:
    def __init__(s, cote):
        import pieces6_fente as PF
        m, l, x, n = _ordinaire(cote); s.cote = cote; x0, sg = HAUT_X[cote]; a, b = sorted((x0 - sg * 12, x0 + sg * (LONG[cote] + 12))); co = K.C("vitre_porte" if cote > 0 else "vitre_droite"); s.c = contour() if cote > 0 else PF.contour_droite(); s.G = m.V.reshape(12, n + 1, 3); s.NG = m.N.reshape(12, n + 1, 3); ok = np.flatnonzero((x > a - 120) & (x < b + 120)); assert (np.diff(ok) == 1).all(); s.ia, s.ib = np.flatnonzero(x[ok] <= a)[-1] + ok[0], np.flatnonzero(x[ok] >= b)[0] + ok[0]; s.l, s.x = l, x
        i0, i1 = s.ia - 3, s.ib + 4; s.N = PF.Nappe(s.G, l, None, i0, i1); assert s.N.e < .02, s.N.e
        s.lg = np.arange(l[s.ia] - 3, l[s.ib] + 3.1, 1.0); U = np.linspace(0, 1, 90) ** 1.5; W, D, Q = [], [], []          # ebrasement ordinaire en (w, d), colonne par colonne
        q0, nn = s.c.a(s.lg), -s.c.normale(s.lg)
        P = np.stack([s.N.p(s.lg, np.full(len(s.lg), u)) for u in U]); q, h = K.vers_carte(P.reshape(-1, 3)); w = -s.c.proche(q)[1].reshape(len(U), -1); q = q.reshape(len(U), -1, 2); D = -h.reshape(len(U), -1); D = np.maximum.accumulate(np.maximum(D, 0), 0); s.W, s.D, s.U = w, D, U; s.q0, s.nn = q0, nn; s.R = q - (q0 + nn * (w / IN)[..., None]); s.dm = D[-1]
        s.A = AVANCE[cote]; s.dj = RETRAIT + 2 * R_L + R_C
    def m(s, l): return avance(np.interp(l, s.l[s.ia - 1:s.ib + 2], s.x[s.ia - 1:s.ib + 2]), s.cote)
    def _col(s, T, l, d):
        """valeur du tableau T(u, l) de l'ebrasement ordinaire a la profondeur d, pour chaque (l, d)"""
        f = np.clip(l - s.lg[0], 0, len(s.lg) - 1.001); i = f.astype(int); f = f - i; r = []
        for k in range(len(l)): a, b = (np.interp(d[k], s.D[:, j], T[:, j]) for j in (i[k], i[k] + 1)); r.append(a * (1 - f[k]) + b * f[k])
        return np.array(r)
    def _face(s, l, w):
        """profondeur de la face de la languette a w mm du bord de l'ouverture : l'arrondi ordinaire du montant, puis un plan a RETRAIT sous la face, raccordes par un pli doux"""
        f = np.clip(l - s.lg[0], 0, len(s.lg) - 1.001); i = f.astype(int); f = f - i; W = np.maximum.accumulate(s.W, 0); r = [np.interp(w[k], W[:, i[k]], s.D[:, i[k]], right=99.) * (1 - f[k]) + np.interp(w[k], W[:, i[k] + 1], s.D[:, i[k] + 1], right=99.) * f[k] for k in range(len(l))]; r = np.array(r); h = np.maximum(K_R - np.abs(r - RETRAIT), 0) / K_R; return np.minimum(r, RETRAIT) - h ** 3 * K_R / 6
    def coupe(s, l, v):
        """(w, d) de la coupe complete, pleine avance ; v : 0..1 face, 1..2 bord rond, 2..3 dessous et conge, 3..4 ebrasement"""
        A, r = s.A, R_L; dj = s.dj; wj = s._col(s.W, l, np.full(len(l), dj)); dm = np.interp(l, s.lg, s.dm); w, d = np.zeros(len(l)), np.zeros(len(l)); a, b, c, e = v <= 1, (v > 1) & (v <= 2), (v > 2) & (v <= 3), v > 3
        w[a] = v[a] * (A - r); d[a] = s._face(l[a], w[a]); t = (v[b] - 1) * math.pi; w[b], d[b] = A - r + r * np.sin(t), RETRAIT + r - r * np.cos(t)
        g = A - r - wj[c] - R_C; q = R_C * math.pi / 2; z = (v[c] - 2) * (g + q); t = np.clip(z - g, 0, None) / R_C; w[c] = np.where(z < g, A - r - z, wj[c] + R_C - R_C * np.sin(t)); d[c] = RETRAIT + np.where(z < g, 2 * r, 2 * r + R_C - R_C * np.cos(t)); d[e] = dj + (dm[e] - dj) * (v[e] - 3); return w, d
    def p(s, l, v):
        l, v = np.broadcast_arrays(np.asarray(l, float), np.asarray(v, float)); l, v = l.ravel(), np.clip(v.ravel(), 0, 4); wt, d = s.coupe(l, v); m = s.m(l); w0 = s._col(s.W, l, d); w0 = np.where(v <= 0, 0, w0); w = np.where(v > 3, w0, w0 + m * (wt - w0)); f = np.clip(l - s.lg[0], 0, len(s.lg) - 1.001); q = s.c.a(l) - s.c.normale(l) * (w / IN)[:, None]
        q = q + np.stack([s._col(s.R[..., k], l, d) for k in (0, 1)], 1); W = s.A - R_L; cr = CREUX * _s(wt, 7., 17.) * (1 - _s(wt, W - 9., W - .5)) * _s(m, .30, .99) * (v <= 1); return K.point(q, -(d + cr))
    def n(s, l, v, h=.4, k=.01):
        v = np.asarray(v, float); a, b = np.clip(v - k, 0, 4), np.clip(v + k, 0, 4); g = np.cross(s.p(l, b) - s.p(l, a), s.p(l + h, v) - s.p(l - h, v)); return g


def _couture(A, B, a, b, sens):
    """bande de triangles entre deux files de points (numeros A, B ; abscisses a, b croissantes)"""
    p = q = 0; F = []
    while p < len(A) - 1 or q < len(B) - 1:
        if q == len(B) - 1 or (p < len(A) - 1 and a[p + 1] + a[p] <= b[q + 1] + b[q]): t = [A[p], B[q], A[p + 1]]; p += 1
        else: t = [A[p], B[q], B[q + 1]]; q += 1
        F.append([int(k) for k in (t if sens > 0 else t[::-1])] + [-1])
    return F


def _oriente(m):
    """chaque face tournee du cote de ses normales, sans changer les numeros des points"""
    F = m.F.copy(); V = m.V; g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); s = (g * (m.N[F[:, 0]] + m.N[F[:, 1]] + m.N[F[:, 2]])).sum(1) < 0; q = F[:, 3] >= 0; F[s & q] = F[s & q][:, [0, 3, 2, 1]]; F[s & ~q, :3] = F[s & ~q][:, [0, 2, 1]]; return Maille(V, m.N, F, m.UV, m.T)


def _soude(m, tol=.06, tours=4):
    """aux deux bouts de la languette le pli se referme : les points a moins de tol mm d'un meme cote n'en font plus qu'un (le plus petit numero, les points de la nappe ordinaire ne bougent donc pas), les faces ecrasees disparaissent sans laisser de fente"""
    F = m.F.copy(); T = m.T
    for _ in range(tours):
        r = np.arange(len(m.V)); G = np.where(F < 0, F[:, :1], F); e = np.concatenate([np.stack([G[:, k], G[:, (k + 1) % 4]], 1) for k in range(4)]); e = np.unique(np.sort(e[e[:, 0] != e[:, 1]], 1), axis=0); c = e[np.linalg.norm(m.V[e[:, 0]] - m.V[e[:, 1]], axis=1) * IN < tol]
        if not len(c): break
        for a, b in c:
            while r[a] != a: a = r[a]
            while r[b] != b: b = r[b]
            r[max(a, b)] = min(a, b)
        while (r[r] != r).any(): r = r[r]
        H, k = [], []
        for i, f in enumerate(F):
            g = [int(r[j]) for j in f if j >= 0]; g = [v for j, v in enumerate(g) if v != g[j - 1]]
            if len(g) >= 3 and len(set(g)) == len(g): H.append(g + [-1] * (4 - len(g))); k.append(i)
        F, T = np.array(H), T[k]
    return Maille(m.V, m.N, F, m.UV, T)


def ebrasement(cote=1):
    import pieces6_fente as PF
    m, l, x, n = _ordinaire(cote); S = Languette(cote); _M["S", cote] = S; ia, ib = S.ia, S.ib; st = lambda j, i: j * (n + 1) + i; F = [[st(j, i), st(j, i + 1), st(j + 1, i + 1), st(j + 1, i)] for i in range(n) if not (ia - 1 <= i <= ib) for j in range(11)]; T = [MAT] * len(F)
    a, b = l[ia], l[ib]; g = np.arange(a, b + .1, .5); mm = S.m(g); pas = np.where((mm > .001) & (mm < .999), 3.2, 9.0); pas = np.minimum.reduce([np.roll(pas, k) for k in range(-12, 13)]); q = np.r_[0, np.cumsum(.5 / pas[1:])]; lz = np.interp(np.linspace(0, q[-1], int(math.ceil(q[-1])) + 1), q, g); nz = len(lz)
    V_ = np.r_[np.linspace(0, 1, RA + 1), 1 + np.linspace(0, 1, RB + 1)[1:], 2 + np.r_[.3, .6, np.linspace(.7, 1, 6)][:RC_], 3 + np.linspace(0, 1, RD + 1)[1:]]; w1 = float(np.mean([S.A - R_L - S._col(S.W, np.array([(a + b) / 2]), np.array([S.dj]))[0] - R_C])); f0 = w1 / (w1 + R_C * math.pi / 2); V_[RA + RB + 1:RA + RB + 9] = 2 + np.r_[f0 / 2, f0, f0 + (1 - f0) * np.linspace(0, 1, 7)[1:]]; R = len(V_)
    P = np.stack([S.p(lz, np.full(nz, v)) for v in V_]); Nn = np.stack([S.n(lz, np.full(nz, v)) for v in V_]); ref = _u(K.normale(S.c.a(lz))); L_ = np.linalg.norm(Nn, axis=2, keepdims=True); med = np.median(L_); s1 = np.sign((Nn[RA // 2] * ref).sum(1).sum()); Nn = np.where(L_ > med * 1e-3, Nn * s1 / np.maximum(L_, 1e-30), ref[None]); Nn[0] = ref
    sg = 1.0 if (S.N.n(lz[nz // 2:nz // 2 + 1], np.array([.02]))[0] @ ref[nz // 2]) > 0 else -1.0; mb = _s(S.m(lz), .0, .06)[:, None]          # aux deux bouts, ou la languette s'efface, les normales rejoignent celles de l'ebrasement
    for j in range(1, R): dj = S.coupe(lz, np.full(nz, V_[j]))[1]; ub = np.array([np.interp(t, S.D[:, min(int(round(x_ - S.lg[0])), len(S.lg) - 1)], S.U) for t, x_ in zip(dj, lz)]); Nn[j] = _u(Nn[j] * mb + (1 - mb) * sg * S.N.n(lz, ub))
    # la ou la languette n'est pas encore sortie, le premier rang suit la corde du panneau (et non la courbe, a 0,03 mm d'elle) : sinon une bande de 24 x 0,03 mm, vue de profil, fait un point noir
    i = np.clip(np.searchsorted(l[Z_ := np.arange(ia, ib + 1)], lz, "right") - 1, 0, ib - ia - 1); A_, B_ = m.V[Z_[i]], m.V[Z_[i + 1]]; t = ((P[1] - A_) * (B_ - A_)).sum(1) / ((B_ - A_) ** 2).sum(1); C_ = A_ + t[:, None] * (B_ - A_); g = (np.linalg.norm(P[1] - C_, axis=1) * IN < .1) & (S.m(lz) < .03); g[[0, -1]] = False
    q_ = S.c.a(lz); la = _u(K.point(q_ - S.c.normale(lz) * (1 / IN), 0.0) - K.point(q_, 0.0)); P[1][g] = (C_ + la * (.02 / IN))[g]
    s = np.r_[np.zeros((1, nz)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)] * IN; tot = 12 * (n + 1); z = lambda j, i: tot + (j - 1) * nz + i; Z = np.arange(ia, ib + 1); U = np.stack([np.broadcast_to(lz, (R - 1, nz)), s[1:]], -1).reshape(-1, 2)
    VV, NN, UU = np.r_[m.V, P[1:].reshape(-1, 3)], np.r_[m.N, Nn[1:].reshape(-1, 3)], np.r_[m.UV, U]; E = _couture([st(0, i) for i in Z], [z(1, i) for i in range(nz)], l[Z], lz, 1)
    for c0, c, k, f in ((ia - 1, ia, 0, 1), (ib + 1, ib, nz - 1, -1)):
        d = S.coupe(np.full(R, lz[k]), V_)[1]; d[0] = 0; ub = np.array([np.interp(t, S.D[:, int(round(lz[k] - S.lg[0]))], S.U) for t in d]); ub[-1] = 1; E += _couture([st(j, c0) for j in range(12)], [st(0, c)] + [z(j, k) for j in range(1, R)], np.linspace(0, 1, 12) ** 1.25, np.maximum.accumulate(ub), f)
    F += E; T += [MAT] * len(E); mz = S.m(lz); noir = np.array([S.m(np.linspace(p - 12, q + 12, 9)).min() > .985 for p, q in zip(lz[:-1], lz[1:])])          # la poche n'est noire que loin des bouts : on ne la voit pas depuis la cabine
    for j in range(1, R - 1):
        for i in range(nz - 1): F.append([z(j, i), z(j, i + 1), z(j + 1, i + 1), z(j + 1, i)]); T.append(NOIR if noir[i] and RA + RB <= j < RA + RB + 9 else MAT)
    F, T = np.array(F), np.array(T, object);          # souder AVANT de trier : trier d'abord ouvrait une fente en bout de languette
    r = _oriente(_soude(Maille(VV, NN, F, UU, T))); r = PF.assemble(r, n, PF.perce(cote, m, l, x)); return K.detend(r)


# ------------------------------------------------------------------ etiquette
L_ET, H_PL, H_PT = 33.0, 24.2, 4.95                                                    # plaque, et pointe tournee vers la languette (mm) : moins de la moitie de la largeur du montant (photo 07)
REDRESSE = .62                                                                       # part du chemin entre « d'equerre au montant » (0) et « de niveau vue du siege » (1)
X_ET = 496.0                                                                          # milieu de l'image le long du montant : la pointe a 17 mm de la languette


def _branche():
    """dans Blender : atlas.pose_decor, que tous les assemblages appellent, passe par decolle() pour cette etiquette-ci et par pieces6_porte.deroule() pour la plaque des limites (les autres ne changent pas)"""
    try: import bpy, atlas
    except ImportError: return False
    f = atlas.pose_decor
    if getattr(f, "prise", False): return True

    def pose_decor(o, d, M, *a, **k):
        r = f(o, d, M, *a, **k)
        if d["nom"] == "pp_etiquette_prise": bpy.context.view_layer.update(); decolle(r, o)
        if d["nom"] in ("pp_limites_h", "pp_limites_b"): import pieces6_porte; pieces6_porte.deroule(r, d)
        return r
    pose_decor.prise = True; pose_decor.__doc__ = f.__doc__; atlas.pose_decor = pose_decor; return True


def etiquette_prise():
    """HANDLE HERE : a plat sur la face CABINE du montant, tournee vers le pilote, au-dessus de la joue ; haut des lettres vers le haut du montant, pointe vers le creux"""
    _branche(); c = K.C("vitre_porte"); po = K.C("porte_pilote"); f = lambda x, d: K.point(c.a(np.array([x])) + c.normale(np.array([x])) * (d / IN))[0]
    t = np.arange(20., 110.); la = float(t[int(np.argmax(po.proche(c.a(np.array([X_ET])) + c.normale(np.array([X_ET])) * (t[:, None] / IN))[1] > -2.0))]); d = 13.0 + L_ET / 2; o = f(X_ET, d); haut = _u(f(X_ET + 25, d) - f(X_ET - 25, d)); z = K.normale(c.a(np.array([X_ET])) + c.normale(np.array([X_ET])) * (d / IN))[0]; z = z * np.sign(z @ (np.array([.32, .566, -3.62]) / .0254 - o)); z = _u(z - (z @ haut) * haut); xx = _u(np.cross(haut, z))
    ray = _u(o - np.array([.32, .566, -3.62]) / .0254); hc = _u(np.array([0, 1., 0]) - ray[1] * ray); x1 = _u(np.cross(hc, z)); x1 = x1 * np.sign(x1 @ xx); g = math.atan2(np.cross(xx, x1) @ z, xx @ x1) * REDRESSE; xx = _u(xx * math.cos(g) + np.cross(z, xx) * math.sin(g))          # lignes presque de niveau, vues de l'oeil du pilote (photo 07)
    return dict(nom="pp_etiquette_prise", sur="PP_GARNITURE_HAUT", o=tuple(o), n=tuple(z), x=tuple(xx), l=L_ET / IN, h=(H_PL + H_PT) / IN, forme="rect", libelle="Étiquette HANDLE HERE : prise de main du montant, face au pilote", ref="Retour de l'utilisateur du 26/12 sur la copie 6, dessin à nous")


def decolle(etiquette, garniture, mm=.36, mini=.32):
    """a appeler dans Blender apres pose_decor, qui pose tout a 0,25 mm suivant l'axe de l'image (0,11 au plus pres sur la paroi courbe) : chaque sommet a mm de la garniture suivant sa normale, puis releve la ou le milieu d'un triangle passerait a moins de mini"""
    from mathutils.bvhtree import BVHTree
    e, g = etiquette, garniture; W = e.matrix_world; b = BVHTree.FromPolygons([g.matrix_world @ v.co for v in g.data.vertices], [tuple(p.vertices) for p in g.data.polygons]); e.data.calc_loop_triangles(); T = [tuple(t.vertices) for t in e.data.loop_triangles]; ax = sum((W.to_3x3() @ p.normal for p in e.data.polygons), (W @ e.data.vertices[0].co) * 0).normalized(); P = [W @ v.co for v in e.data.vertices]

    def pied(p): q, n, _, _ = b.find_nearest(p); return q, n if n.dot(ax) > 0 else -n
    for i, p in enumerate(P): q, n = pied(p); P[i] = q + n * (mm / 1000)
    for _ in range(12):
        lev = [0.0] * len(P)
        for t in T:
            for a in range(7):
                for c in range(7 - a): w = (1 - (a + c) / 6, a / 6, c / 6); p = P[t[0]] * w[0] + P[t[1]] * w[1] + P[t[2]] * w[2]; q, n = pied(p); m = mini - (p - q).dot(n) * 1000; [lev.__setitem__(k, max(lev[k], m * .6)) for k, u in zip(t, w) if m > 0 and u > .15]
        if max(lev) <= 0: break
        P = [p + ax * (d / 1000) for p, d in zip(P, lev)]
    i = W.inverted()
    for v, p in zip(e.data.vertices, P): v.co = i @ p
    e.data.update()


def dessine(dossier):
    """pp_etiquette_prise.png, 500 points par pouce : plaque noire a coins ronds, deux lignes de capitales claires, pointe en bas"""
    import os
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); q = 500 / IN * 4; L, H, Hp = 60.0, 44.0, 9.0; w, h = L, H + Hp;          # dessinee en 60 x 53, posee a L_ET x (H_PL + H_PT), meme rapport
    im = Image.new("RGBA", (round(w * q), round(h * q)), (20, 20, 22, 0)); d = ImageDraw.Draw(im); no, bl = (20, 20, 22, 255), (232, 232, 227, 255); P = lambda *v: [round(k * q) for k in v]
    d.rounded_rectangle(P(0, 0, w, H), round(1.8 * q), fill=no); d.polygon(P(w / 2 - 9.5, H - .1, w / 2 + 9.5, H - .1, w / 2, h - .15), fill=no); pol = r"C:\Windows\Fonts\arial.ttf"
    b = ImageFont.truetype(pol, 1000).getbbox("H", anchor="ls")
    for t, y, cap, larg in (("HANDLE", 20.6, 13.4, 52.0), ("HERE", 38.6, 13.4, 34.5)):
        f = ImageFont.truetype(pol, round(cap * q * 1000 / (b[3] - b[1]))); e = round(.22 * q); g = Image.new("L", (round(f.getlength(t)) + 80, round(cap * q * 1.3)), 0); ImageDraw.Draw(g).text((40, round(cap * q * 1.15)), t, font=f, fill=255, anchor="ls", stroke_width=e, stroke_fill=255); g = g.crop(g.getbbox()); g = g.resize((round(larg * q), g.size[1]), Image.LANCZOS); im.paste(Image.new("RGBA", g.size, bl), (round(w / 2 * q - g.size[0] / 2), round(y * q - g.size[1])), g)
    im = im.resize((round(w / IN * 500), round(h / IN * 500)), Image.LANCZOS); im.save(os.path.join(dossier, "pp_etiquette_prise.png")); return im


def mesures():
    r = {}
    for c in (1, -1):
        S = _M["S", c]; lm = np.array([S.l[S.ia] + (S.l[S.ib] - S.l[S.ia]) / 2]); X = np.arange(150., 700.) if c > 0 else np.arange(1450., 1950.); a = avance(X, c); r[c] = dict(avance_mm=round(S.A * float(a.max()), 1), longueur=float((a > .02).sum()), plein=float((a > .98).sum()), ebrasement_sous_la_languette_w=round(float(S._col(S.W, lm, np.array([S.dj]))[0]), 1), bout_du_bord_de_glace_w=round(float(S.W[-1].mean()), 1), profondeur_glace=round(float(S.dm.mean()), 1))
    return r
