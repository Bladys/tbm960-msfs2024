# -*- coding: utf-8 -*-
"""Tour 1 (suite) : reseau du maillage des peaux sans aiguille (contours allegés, bouts de lignes poses sur les points du bord, cadre autour du bouchon) ; bandes en simples quadrilateres posees sur la maille."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "aile"); essai = "essai" in sys.argv

BANDES = '''def sur_tole(faces, P):
    """points de la maille d'une tole (faces_carte) aux places P (n, 2) de la carte ; arret si une place est hors de la tole"""
    U, X = faces; P = np.asarray(P, float); a, e1, e2 = U[:, 0], U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; d = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; d = np.where(np.abs(d) < 1e-12, 1e-12, d); R = np.zeros((len(P), 3))
    for k in range(0, len(P), 500):
        w = P[k:k + 500, None] - a[None]; b1, b2 = (w[..., 0] * e2[:, 1] - w[..., 1] * e2[:, 0]) / d, (e1[:, 0] * w[..., 1] - e1[:, 1] * w[..., 0]) / d; m = np.minimum(np.minimum(b1, b2), 1 - b1 - b2); j = m.argmax(1); i = np.arange(len(j))
        if m[i, j].min() < -.02: z = int(m[i, j].argmin()); raise ValueError("bande hors de la tole vers x %.2f, v %.2f" % (-P[k + z, 0], P[k + z, 1]))
        s, t = b1[i, j][:, None], b2[i, j][:, None]; R[k:k + 500] = X[j, 0] * (1 - s - t) + X[j, 1] * s + X[j, 2] * t
    return R


_GR = np.array([(s, t) for s in (0, .25, .5, .75, 1) for t in (0, .5, 1)])
def bandes(nom, faces, lignes, vis=(), carte=PEAU, leve=.005):
    """joints, rivets et vis en bandes de la planche TOLE (rubans.py), posees sur la maille meme de la tole (faces_carte) : coins a leve au-dessus d'elle, et plus haut juste ce qu'il faut la ou une arete de la maille passe sous la bande. lignes : [(points (n, 2) de la carte, bande, ferme)] ; vis : [(points (n, 2), bande)], un motif isole par point. Normales de la surface lisse"""
    V, F, NC, UV, M = [], [], [], [], []

    def exces(Q):      # Q (n, 4, 2) : combien la maille depasse le quadrilatere tendu entre ses coins
        w = np.stack([(1 - _GR[:, 0]) * (1 - _GR[:, 1]), _GR[:, 0] * (1 - _GR[:, 1]), _GR[:, 0] * _GR[:, 1], (1 - _GR[:, 0]) * _GR[:, 1]], 1); X = sur_tole(faces, Q.reshape(-1, 2)).reshape(-1, 4, 3); P = sur_tole(faces, np.einsum("gk,nkc->ngc", w, Q).reshape(-1, 2)).reshape(len(Q), -1, 3); n = carte.normale(Q.mean(1)); return np.maximum(((P - np.einsum("gk,nkc->ngc", w, X)) * n[:, None]).sum(2).max(1), 0)

    def pose(Q, S, H, fin):      # Q (n, 4, 2), S (n, 4, 2) image, H (n, 4) hauteurs
        X = sur_tole(faces, Q.reshape(-1, 2)); n = carte.normale(Q.reshape(-1, 2)); X = (X + H.reshape(-1, 1) * n).reshape(-1, 4, 3); n = n.reshape(-1, 4, 3)
        for x, m, s in zip(X, n, S):
            o = [0, 1, 2, 3] if np.cross(x[1] - x[0], x[3] - x[0]) @ m[0] > 0 else [3, 2, 1, 0]; k = len(V); V.extend(x[o]); F.append((k, k + 1, k + 2, k + 3)); NC.extend(m[o]); UV.extend(np.asarray(s)[o]); M.append(fin)
    for C, b, ferme in lignes:
        C = np.asarray(C, float); g = RB.B[b]; h = g["haut_mm"] / 50.8
        for tour in range(5):
            W = T._dehors(C, ferme) * h; n = len(C); a = np.arange(n if ferme else n - 1); k = (a + 1) % n; Q = np.stack([C[a] - W[a], C[k] - W[k], C[k] + W[k], C[a] + W[a]], 1); e = exces(Q); z = np.nonzero(e > .006)[0]
            if ferme or not len(z) or tour == 4: break
            C = np.insert(C, z + 1, .5 * (C[z] + C[z + 1]), axis=0)
        l = T.longueur(C, ferme) * 25.4 / g["tuile_mm"]; m = g.get("motifs", 32); l = l * (max(1, round(l[-1] * m)) / m / l[-1]) if ferme else l; H = np.zeros(n); np.maximum.at(H, a, e); np.maximum.at(H, k, e); H = leve + H; u0, u1 = l[a], l[a + 1]; v0, v1 = np.full(len(a), g["v0"]), np.full(len(a), g["v1"]); pose(Q, np.stack([np.stack([u0, v0], 1), np.stack([u1, v0], 1), np.stack([u1, v1], 1), np.stack([u0, v1], 1)], 1), np.stack([H[a], H[k], H[k], H[a]], 1), RB.FIN[g["lettre"]])
    for C, b in vis:
        g = RB.B[b]; C = np.asarray(C, float); i = np.arange(len(C)); h = g["haut_mm"] / 50.8; pas = 1.0 / g["motifs"]; du = g["haut_mm"] / 2 / g["tuile_mm"]; t = np.radians(i * 137.5); x, y = np.stack([np.cos(t), np.sin(t)], 1) * h, np.stack([-np.sin(t), np.cos(t)], 1) * h; u = (i % g["motifs"] + .5) * pas; Q = np.stack([C - x - y, C + x - y, C + x + y, C - x + y], 1); v0, v1 = np.full(len(C), g["v0"]), np.full(len(C), g["v1"]); pose(Q, np.stack([np.stack([u - du, v0], 1), np.stack([u + du, v0], 1), np.stack([u + du, v1], 1), np.stack([u - du, v1], 1)], 1), np.repeat((leve + exces(Q))[:, None], 4, 1), RB.FIN[g["lettre"]])
    o = T._objet(nom, np.array(V), F, np.array(NC), np.array(UV), M); o["ouvert"] = 1; return o
'''

RESEAU = '''def allege(C, tol=.004, carte=PEAU):
    """contour ferme dont on retire les points inutiles : la ligne brisee reste a moins de tol (dans l'espace) du contour d'origine"""
    C = T.propre(np.asarray(C, float)); X = carte.point(C); n = len(C); j = int(np.linalg.norm(X - X[0], axis=1).argmax()); g = {0, j}; pile = [(0, j), (j, n)]
    while pile:
        a, b = pile.pop()
        if b - a < 2: continue
        i = np.arange(a + 1, b); A, B = X[a], X[b % n]; d = B - A; t = np.clip(((X[i] - A) @ d) / max(d @ d, 1e-12), 0, 1); e = np.linalg.norm(X[i] - A - t[:, None] * d, axis=1); k = int(e.argmax())
        if e[k] > tol: g.add(int(i[k])); pile += [(a, int(i[k])), (int(i[k]), b)]
    return C[sorted(g)]


def _croise(Q, B):
    """abscisses le long de la ligne Q ou elle coupe le contour ferme B"""
    s = T.longueur(Q, False); A, D = Q[:-1], np.diff(Q, axis=0); E, G_ = B, np.roll(B, -1, 0) - B; d = D[:, None, 0] * G_[None, :, 1] - D[:, None, 1] * G_[None, :, 0]; d = np.where(np.abs(d) < 1e-14, 1e-14, d); w = E[None] - A[:, None]; t = (w[..., 0] * G_[None, :, 1] - w[..., 1] * G_[None, :, 0]) / d; r = (w[..., 0] * D[:, None, 1] - w[..., 1] * D[:, None, 0]) / d; i, j = np.nonzero((t >= 0) & (t < 1) & (r >= 0) & (r < 1)); return s[i] + t[i, j] * (s[i + 1] - s[i])


def _troncons(Q, C, trous, marge=.42):
    """morceaux de la ligne Q dans la tole : [(points, bout pose sur un bord ?, idem a la fin)]. Une ligne qui coupe franchement un bord va jusqu'a lui ; une ligne qui le longe s'arrete avant"""
    B = [C] + list(trous); s = T.longueur(Q, False); L = s[-1]; pt_ = lambda z: np.stack([np.interp(z, s, Q[:, i]) for i in (0, 1)], 1); X = np.unique(np.round(np.concatenate([[0, L]] + [_croise(Q, b) for b in B]), 6)); R = []
    for a, b in zip(X[:-1], X[1:]):
        if b - a < .3: continue
        m = pt_(np.array([.5 * (a + b)]))
        if not T.dedans(m, C)[0] or any(T.dedans(m, t)[0] for t in trous): continue
        z = lin(a, b, max(12, int((b - a) / .08)) + 1); d = np.min([T.distance(pt_(z), t) for t in B], 0); e = np.minimum(z - a if a > 0 else 99.0, b - z if b < L else 99.0); ok = d >= np.minimum(marge, .42 * e) - 1e-6
        for q in np.split(np.arange(len(z)), np.nonzero(np.diff(ok.astype(int)))[0] + 1):
            if not ok[q[0]] or z[q[-1]] - z[q[0]] < .9: continue
            z0, z1 = z[q[0]], z[q[-1]]; R.append((pt_(np.r_[z0, s[(s > z0 + .5) & (s < z1 - .5)], z1]), z0 == a and a > 0, z1 == b and b < L))
    return R


def _pose_bouts(B, q, ferme, tol=.45, fleche=.008):
    """insere dans le contour B les bouts de lignes q. Un bout arrive pres d'un coin ou d'un autre bout le rejoint ; un point presque aligne tout pres d'un bout s'efface. Rend le contour et la place finale de chaque bout ; ferme : bouts qu'on ne deplace pas"""
    B = np.asarray(B, float); n = len(B); s = T.longueur(B); L = s[-1]; D = np.roll(B, -1, 0) - B; e = np.roll(D, 1, 0); an = np.abs(np.arctan2(e[:, 0] * D[:, 1] - e[:, 1] * D[:, 0], (e * D).sum(1))); mort = np.zeros(n, bool); P = []; out = np.array(q, float).reshape(-1, 2); ec = lambda a, b: np.minimum(np.abs(a - b), L - np.abs(a - b))
    for i in sorted(range(len(out)), key=lambda i: not ferme[i]):
        w = out[i] - B; t = np.clip((w * D).sum(1) / np.maximum((D * D).sum(1), 1e-12), 0, 1); X = B + t[:, None] * D; k = int(np.linalg.norm(X - out[i], axis=1).argmin()); si = s[k] + t[k] * (s[k + 1] - s[k])
        if P and not ferme[i]:
            d = np.array([ec(si, p[0]) for p in P]); j = int(d.argmin())
            if d[j] < tol: out[i] = P[j][1]; continue
        d = ec(s[:-1], si); pres = np.nonzero((d < tol) & ~mort)[0]; dur = [j for j in pres if an[j] * d[j] > fleche]
        if dur and not ferme[i]: j = min(dur, key=lambda j: d[j]); out[i] = B[j]; P.append((s[j], B[j])); continue
        mort[[j for j in pres if j not in dur]] = True; out[i] = X[k]; P.append((si, X[k]))
    N = [(s[j], B[j]) for j in range(n) if not mort[j]] + [p for p in P if min([9.0] + [ec(p[0], s[j]) for j in range(n) if not mort[j]]) > 1e-6]; N.sort(key=lambda p: p[0]); return np.array([p[1] for p in N]), out


def grille(C, trous, rangs, cols, face, cadres=(), coupe=None):
    """reseau du maillage d'une peau : rangs d'un bout a l'autre, colonnes du boudin a la levre ; leurs croisements sont des noeuds communs, leurs bouts sont des points du bord. cadres : {numero du trou: ligne fermee autour} ou les lignes s'arretent ; coupe : abscisse de la colonne ou l'image est coupee, droite d'un bord a l'autre. Rend contour, trous, aretes. Au-dela du boudin (x > 231) le bord avant de la tole recule"""
    f = lambda x, a: uv(float(x), float(a), face)[0]; av = lambda x: 99.0 if x < 231 else -139.7 - .53 * (x - 230.7); Z = {(i, j): f(x, a_rang(r, x, face)) for i, r in enumerate(rangs) for j, x in enumerate(cols) if a_rang(r, x, face) < av(x)}; C = allege(C); trous = [allege(t) if k not in dict(cadres) else np.asarray(t, float) for k, t in enumerate(trous)]; cad = dict(cadres); bords = [C] + [np.asarray(cad.get(k, t), float) for k, t in enumerate(trous)]; L = []
    for i in range(len(rangs)):
        Q = np.array([Z[i, j] for j in range(len(cols)) if (i, j) in Z]); d0, d1 = Q[0] - Q[1], Q[-1] - Q[-2]; L += [(q, a, b, False) for q, a, b in _troncons(np.vstack([Q[0] + d0 / np.linalg.norm(d0) * 3.0, Q, Q[-1] + d1 / np.linalg.norm(d1) * 6.0]), bords[0], bords[1:])]
    for j, x in enumerate(cols):
        Q = np.array([f(x, min(a_rang(-.02, x, face), av(x) + .8))] + [Z[i, j] for i in range(len(rangs)) if (i, j) in Z] + [f(x, a_rang(1.02, x, face))]); L += [(q, a, b, x == coupe) for q, a, b in _troncons(Q, bords[0], bords[1:])]
    qui = [[] for b in bords]
    for n, (q, a, b, d) in enumerate(L):
        for k, pose in ((0, a), (-1, b)):
            if pose: qui[int(np.argmin([T.distance(q[k][None], t)[0] for t in bords]))].append((n, k))
    for m, Q in enumerate(qui):
        if not Q: continue
        bords[m], X = _pose_bouts(bords[m], [L[n][0][k] for n, k in Q], [L[n][3] for n, k in Q])
        for (n, k), x in zip(Q, X): L[n][0][k] = x
    ar = [l[0] for l in L]; tr = []
    for k, t in enumerate(trous):
        if k in cad: tr.append(t); ar.append(np.vstack([bords[k + 1], bords[k + 1][:1]]))
        else: tr.append(bords[k + 1])
    return bords[0], tr, ar
'''

PEAUX = '''def peaux():
    m = dict(d0=-EPL, maille=(2000.0, 400.0), bord=(1e4, 1e4), dos=False); B = G.BOUCHON
    C, tr, ar = grille(contour_extrados(), [ligne(trou_spoiler() + trou_spoiler()[:1], "h", 4.0)[:-1], rond(B["x"], B["a"], "h", B["trou"], 48)], RANGS_H, COLS_H, "h", {1: rond(B["x"], B["a"], "h", B["trou"] + .62, 24)}, G.X_JOINT_PEAU); h = coupe_uv(T.tole("AILE_EXTRADOS", PEAU, C, tr, aretes=ar, **m), G.X_JOINT_PEAU)
    C, tr, ar = grille(contour_intrados(), [ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b", 2.5)[:-1]], RANGS_B, COLS_B, "b", {}, 109.0); b = coupe_uv(T.tole("AILE_INTRADOS", PEAU, C, tr, aretes=ar, **m), 109.0)
    sans_rainure(h); sans_rainure(b); chant_noir(h, G.AILERON_H); chant_noir(b, G.AILERON_B0)
    return [dict(p=h, nom="AILE_EXTRADOS", libelle="Peau d'extrados, mastiquée et peinte, avec le logement du spoiler et le trou du bouchon de carburant", ref="[M] plan d'usine, photos 900 à 980", eclate=(0, 12, 0), atlas="W", niv=5, ouvert=1),
            dict(p=b, nom="AILE_INTRADOS", libelle="Peau d'intrados, avec l'ouverture du train et les découpes des rails de volet ; les plaques de visite, à fleur, sont en bandes", ref="[M] RIAT 2019, D-FBNV", eclate=(0, -12, 0), atlas="W", niv=5, ouvert=1)]
'''
change(A + "/pieces_aile_peau.py", neufs={"bandes": BANDES, "_dans_la_tole": RESEAU, "grille": "", "peaux": PEAUX}, essai=essai)
