# -*- coding: utf-8 -*-
"""Niveaux de detail du fuselage vus de loin (1 a 4), module par module. numpy seul : l'exporteur (Blender) et les essais (python) s'en servent de la meme facon.

Idee : un niveau allege ne se montre jamais a moins de 7 m. On cherche d'abord ce qui se voit de si loin, portes fermees, ouvertes et a moitie (vues.py) ; tout le reste part sans que personne le remarque.
Ensuite tout le module est allege d'un coup (reduction.py), la ou l'ecart en millimetres est le plus petit : plus de reglage piece par piece, donc rien a refaire quand les pieces changent."""
import hashlib, os
import numpy as np
import decoupe as DC, reduction as RD, vues as VU

CADRE = 3.0                                                                       # largeur vue par chaque appareil (metres) : 6 mm par pixel
PASSES = {1: (7.0, 30.0, 300), 2: (14.0, 60.0, 120), 3: (35.0, 150.0, 120)}       # distances ou chaque niveau peut se montrer (metres), appareils par etat, deux fois (tout l'avion, puis cabine et portes)
ETATS = ({}, dict(cabine=1.0, pilote=1.0, soute=1.0, gpu=1.0, issue=1.0, oxygene=1.0), dict(cabine=.5, pilote=.5, soute=.5, gpu=.5, issue=.5, direction=20.0, profondeur=-8.0, tab_dir=9.0, tab_prof=-12.0), dict(cabine=1.0, pilote=1.0, direction=-20.0, profondeur=20.0))
MONTRE = (0, .25, 2.5, 60.0, 0)                                                   # morceaux qui montrent moins de surface que cela (cm2, comptee en vues reelles) : abandonnes, un pixel ou deux a la distance ou le niveau s'affiche


class Geo:
    """Triangles de toutes les pieces, portes fermees, en metres (x a gauche, y en haut, z vers le nez).
    pieces : dict(nom, atlas, os, porteur, modele) ; P sommets ; C (t, 3) ; N (t, 9) ; U (t, 6) ; Q piece de chaque triangle ; vu : triangle garde au niveau 0."""

    def __init__(s, pieces, P, C, N, U, Q, vu):
        s.pieces, s.P, s.C, s.N, s.U, s.Q, s.vu = pieces, np.asarray(P, float), np.asarray(C, np.int64), N, U, np.asarray(Q, np.int64), np.asarray(vu, bool); X = s.P[s.C]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); l = np.linalg.norm(n, axis=1)
        s.X, s.aire, s.normale = X, l / 2, n / np.maximum(l, 1e-15)[:, None]; s.atlas = np.array([p["atlas"] for p in pieces])[s.Q]; s.modele = np.array([p["modele"] for p in pieces])[s.Q]; s.os = np.array([p["os"] for p in pieces])[s.Q]

    def signe(s, *autre):
        h = hashlib.blake2b(digest_size=12)
        for x in (s.P.astype(np.float32), s.C, s.Q, s.vu, s.modele): h.update(np.ascontiguousarray(x).tobytes())
        h.update(repr(autre).encode()); return h.hexdigest()


def _pose(g, M):
    """triangles poses par les matrices des groupes (pouces)"""
    X = g.X.copy(); IN = .0254
    for o in np.unique(g.os): i = g.os == o; X[i] = (g.X[i] / IN @ M[o][:3, :3].T + M[o][:3, 3]) * IN
    return X


def _cache(f, signe):
    if f and os.path.exists(f):
        z = np.load(f)
        if str(z["signature"]) == signe: return z["pixels"]


def _drap(g, perce): return np.where(np.isin(g.atlas, list(perce)) | getattr(g, "voile", False), 2, 0).astype(np.uint8)      # g.voile : pieces cachees par defaut dans le jeu, elles ne cachent rien


def vus_de_loin(g, etat, perce, dossier, q=1, ote=None, cache=None, semis=None, fils=6, dit=print):
    """pixels recus par chaque triangle aux distances du niveau q, etat par etat (ligne 0 : tout ferme). etat(e) : matrices des groupes, en pouces ; perce : planches qui n'arretent pas la vue ; ote : triangles deja abandonnes,
    ce qui se voit a travers eux est compte. Les faces declarees cachees restent dans la scene : l'exporteur garde celles qui se voient quand meme."""
    pres, loin, n = PASSES[q]; n = semis or n; signe = g.signe("loin4", ETATS, n, pres, loin, CADRE, sorted(perce), None if ote is None else hashlib.blake2b(ote.tobytes()).hexdigest()); R = _cache(cache, signe)
    if R is not None: return R
    la = np.ones(len(g.C), bool) if ote is None else ~ote; drap = _drap(g, perce)[la]; R = []
    for k, e in enumerate(ETATS):
        X = _pose(g, etat(**e)); v = np.zeros(len(X), np.int64); C = [VU.autour(X[choix], n, pres, loin, CADRE, 10 * k + but) for but, choix in enumerate((g.vu & la, g.vu & la & np.isin(g.modele, DC.MODELES[2:]))) if choix.any()]      # un seul appel par etat : la file d'attente est commune a tous les agents
        p, t = VU.pixels(X[la], drap, np.vstack(C), 512, fils, dossier); v[la] = p; dit("   niveau %d, etat %d : %s" % (q, k, t.splitlines()[-1]), flush=True); R.append(v)
    R = np.array(R)
    if cache: np.savez_compressed(cache, signature=signe, pixels=R)
    return R


def vus_de_pres(g, etat, perce, points, dossier, cache=None, fils=6, dit=print):
    """contre-epreuve du niveau 0 : pixels recus par chaque triangle depuis des appareils places au hasard autour de l'avion (0,6 a 7 m) et dans la cabine et les embrasures. points : une liste de places (pouces) par etat."""
    signe = g.signe("pres3", ETATS, sorted(perce), [np.asarray(p).round(3).tolist() for p in points]); R = _cache(cache, signe)
    if R is not None: return R
    drap = _drap(g, perce); R = np.zeros(len(g.C), np.int64)
    for k, e in enumerate(ETATS):
        X = _pose(g, etat(**e)); r = np.random.default_rng(50 + k); C = VU.autour(X[g.vu], 700, .6, 7.0, 1.0, 100 + k, -.9); C[:, 9] = .55; C = C[VU.dehors(X, np.where(g.atlas == "V", 0, drap), C[:, :3], dossier=dossier, fils=fils)]; L = [C]; p = np.asarray(points[k], float).reshape(-1, 3)
        if len(p): p = np.repeat(p, 6, 0); d = r.normal(size=p.shape); d[:, 1] *= .7; o = (p + r.uniform(-2, 2, p.shape)) * .0254; L.append(VU.camera(o, o + d / np.linalg.norm(d, axis=1, keepdims=True), 1.0))
        L = np.vstack(L); bon = VU.possibles(X, drap, L, dossier=dossier, fils=fils); c, t = VU.pixels(X, drap, L[bon], 400, fils, dossier); R += c; dit("   de pres, etat %d : %d places possibles sur %d ; %s" % (k, bon.sum(), len(L), t.splitlines()[-1]), flush=True)
    if cache: np.savez_compressed(cache, signature=signe, pixels=R)
    return R


def densite(g, px):
    """pixels par centimetre carre, moyenne sur le voisinage (3 cm, meme piece, meme orientation) : ce qui ne s'apercoit qu'a travers une vitre ou une fente compte moins."""
    a = np.abs(g.normale).argmax(1); s = np.take_along_axis(g.normale, a[:, None], 1)[:, 0] > 0; k = np.unique(np.c_[g.Q, np.floor(g.X.mean(1) / .03).astype(np.int64), 2 * a + s], axis=0, return_inverse=True)[1].reshape(-1); return (np.bincount(k, px) / np.maximum(np.bincount(k, g.aire * 1e4), 1e-9))[k]


def reperes(g, px):
    """(densite de chaque triangle, densite d'une tole exterieure bien degagee)"""
    d = densite(g, px); return d, float(np.median(d[(px > 0) & (g.modele == DC.MODELES[0])]))


def exigence(d, m, repere=.25, mini=.06):
    """exigence de chaque triangle : 1 pour ce qui se voit bien, jusqu'a .06 (ecart permis quatre fois plus grand) pour ce qui s'apercoit rarement."""
    return np.clip(d / (repere * m), mini, 1.0)


def voisins(T, vus, attendu):
    """ajoute aux triangles vus ceux qui les touchent par une arete et qui sont trop petits pour que leur absence sur les images prouve quelque chose (moins de 4 pixels attendus) : aucun trou d'aiguille."""
    n = int(T.max()) + 1; c = np.sort(np.stack([T[:, (0, 1)], T[:, (1, 2)], T[:, (2, 0)]], 1), 2) @ np.array([n, 1], np.int64); return vus | ((attendu < 4) & np.isin(c, c[vus]).any(1))


def _soude(g, i, groupe): return RD.soude(g.P, g.C[i], groupe[i])


def abandons(g, tous, px, m, groupe, montre):
    """triangles des morceaux qui montrent moins de `montre` cm2, comptes en vues reelles : visserie, rivets, bouts de fil. m : pixels par cm2 d'une tole bien degagee."""
    i = np.nonzero(tous & g.vu)[0]; r = np.zeros(len(g.C), bool)
    if len(i) and montre: X, T = _soude(g, i, groupe); c = RD.morceaux(T); r[i] = (np.bincount(c, px[i]) / m)[c] < montre
    return r


OPTIONS = {1: {}, 2: {}, 3: dict(bord=1, couture=.2, image=.1)}      # de pres, bords et coutures d'image tenus serres ; au-dela de 70 m, un pixel fait 4 cm


def niveau(g, tous, px, dens, groupe, q, cible, peint, dossier, ote=None, force=None, fils=6, **options):
    """allege au niveau q. tous : triangles du module (masque) ; px, dens : pixels recus et (densite, repere) ; groupe : numero du porteur de chaque triangle ; cible : triangles voulus ; peint : planches dont les coutures
    d'image comptent en plein ; ote : morceaux abandonnes ; force : triangles gardes sans preuve (pieces cachees par defaut dans le jeu). Rend les tableaux de reduction.py, source en numeros de g."""
    d, m = dens; i = np.nonzero(tous & (True if ote is None else ~ote))[0]; X, T = _soude(g, i, groupe); f = np.zeros(len(i), bool) if force is None else force[i]; garde = ((px[i] > 0) | f) & g.vu[i]
    garde = voisins(T, garde, np.where(g.vu[i], d[i] * g.aire[i] * 1e4, 1e9)) & (g.aire[i] > 1e-13); j = i[garde]; ex = np.where(f[garde], .3, exigence(d[j], m))
    r = RD.allege(X, T[garde], g.N[j], g.U[j], g.case[j], ex, np.where(np.isin(g.atlas[j], list(peint)), 1.0, .3), RD.coupes(T, garde), dossier, cible=cible, fils=fils, **dict(OPTIONS[q], **options)); r["source"] = j[r["source"]]; r["avant"], r["morceaux"] = len(j), int(RD.morceaux(T[garde]).max() + 1); return r


def compte(r): return len(np.unique(r["T"])) if len(r["T"]) else 0


def decoupe(X, T, pas):
    """triangles aux aretes de longueur `pas` au plus, coupees en deux en leur milieu ; rend aussi le triangle d'origine de chacun. Une arete commune est coupee aux memes endroits des deux cotes."""
    Y = X[T].astype(float); src = np.arange(len(T)); fini, fs = [], []
    while len(Y):
        l = np.linalg.norm(Y[:, (1, 2, 0)] - Y, axis=2); k = l.argmax(1); long_ = l.max(1) > pas; fini.append(Y[~long_]); fs.append(src[~long_]); Y, src, k = Y[long_], src[long_], k[long_]; i = np.arange(len(Y)); a, b, c = Y[i, k], Y[i, (k + 1) % 3], Y[i, (k + 2) % 3]; m = .5 * (a + b); Y = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)]); src = np.concatenate([src, src])
    return np.concatenate(fini), np.concatenate(fs)


def carreaux(Y, pas):
    """soude les sommets d'un meme carreau de cote `pas` a leur moyenne : tole double, montants, joints et recoins ne font plus qu'une peau. Rend sommets et triangles, sans ceux qui se sont ecrases ni les doubles."""
    a = np.linalg.norm(np.cross(Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0]), axis=1); P = Y.reshape(-1, 3); k = np.unique(np.floor(P / pas).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); w = np.repeat(a + 1e-12, 3); s = np.bincount(k, w); X = np.stack([np.bincount(k, w * P[:, j]) / s for j in range(3)], 1); T = k.reshape(-1, 3)
    i = np.nonzero((T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]))[0]; d = T[i].argmin(1); T_ = np.stack([T[i, (d + j) % 3] for j in range(3)], 1); u = np.unique(T_, axis=0, return_index=True)[1]; return X, T[i[u]], i[u]


def _proches(p, n, X, N, k=.05):
    """pour chaque point p (normale n) : triangle de X le plus proche, un ecart d'orientation comptant comme de la distance. Rend le triangle et ses trois poids au point le plus proche."""
    A, u, v = X[:, 0], X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]; c = X.mean(1); r = np.linalg.norm(X - c[:, None], axis=2).max(1); R = np.zeros(len(p), int); W = np.zeros((len(p), 3)); uu, uv, vv = (u * u).sum(1), (u * v).sum(1), (v * v).sum(1); de = np.maximum(uu * vv - uv * uv, 1e-30)
    for i in range(len(p)):
        d = np.linalg.norm(c - p[i], axis=1); o = k * (1 - N @ n[i]); j = np.nonzero(np.maximum(d - r, 0) + o <= (d + o).min() + 1e-9)[0]; w = p[i] - A[j]; wu, wv = (w * u[j]).sum(1), (w * v[j]).sum(1); s, t = (vv[j] * wu - uv[j] * wv) / de[j], (uu[j] * wv - uv[j] * wu) / de[j]; L = []
        L.append(np.stack([s, t], 1)); L[0][(s < 0) | (t < 0) | (s + t > 1)] = np.nan; x = np.clip(wu / np.maximum(uu[j], 1e-30), 0, 1); L.append(np.stack([x, 0 * x], 1)); x = np.clip(wv / np.maximum(vv[j], 1e-30), 0, 1); L.append(np.stack([0 * x, x], 1)); x = np.clip((((w - u[j]) * (v[j] - u[j])).sum(1)) / np.maximum(((v[j] - u[j]) ** 2).sum(1), 1e-30), 0, 1); L.append(np.stack([1 - x, x], 1))
        L = np.stack(L, 1); q = np.linalg.norm(w[:, None] - L[:, :, :1] * u[j][:, None] - L[:, :, 1:] * v[j][:, None], axis=2); q = np.where(np.isnan(q), 1e9, q); b = q.argmin(1); z = int((q.min(1) + o[j]).argmin()); st = L[z, b[z]]; R[i] = j[z]; W[i] = 1 - st.sum(), st[0], st[1]
    return R, W


def decoupe(X, T, pas):
    """triangles aux aretes de longueur `pas` au plus, coupees en deux en leur milieu ; rend aussi le triangle d'origine de chacun. Une arete commune est coupee aux memes endroits des deux cotes."""
    Y = X[T].astype(float); src = np.arange(len(T)); fini, fs = [], []
    while len(Y):
        l = np.linalg.norm(Y[:, (1, 2, 0)] - Y, axis=2); k = l.argmax(1); long_ = l.max(1) > pas; fini.append(Y[~long_]); fs.append(src[~long_]); Y, src, k = Y[long_], src[long_], k[long_]; i = np.arange(len(Y)); a, b, c = Y[i, k], Y[i, (k + 1) % 3], Y[i, (k + 2) % 3]; m = .5 * (a + b); Y = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)]); src = np.concatenate([src, src])
    return np.concatenate(fini), np.concatenate(fs)


def carreaux(Y, pas):
    """soude les sommets d'un meme carreau de cote `pas` a leur moyenne : tole double, montants, joints et recoins ne font plus qu'une peau. Rend sommets et triangles, sans ceux qui se sont ecrases ni les doubles."""
    a = np.linalg.norm(np.cross(Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0]), axis=1); P = Y.reshape(-1, 3); k = np.unique(np.floor(P / pas).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); w = np.repeat(a + 1e-12, 3); s = np.bincount(k, w); X = np.stack([np.bincount(k, w * P[:, j]) / s for j in range(3)], 1); T = k.reshape(-1, 3)
    i = np.nonzero((T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]))[0]; d = T[i].argmin(1); T_ = np.stack([T[i, (d + j) % 3] for j in range(3)], 1); u = np.unique(T_, axis=0, return_index=True)[1]; return X, T[i[u]], i[u]


def dernier(g, tous, px, dens, budget, dossier, force=None, pas=.06, part=.25, fils=6, dit=print):
    """dernier niveau : la silhouette, portes fermees, en `budget` sommets au plus. A la distance ou il se montre, un pixel fait 4 a 10 cm : la tole bien degagee est d'abord resoudee par carreaux de 6 cm (plus de tole double, plus de
    recoins qui arretent l'outil), puis allegee, puis chaque triangle reprend l'image de l'ilot qu'il couvre le plus. dens : (densite, repere) ; force : triangles pris d'office (vitres)."""
    d, m = dens; f = np.zeros(len(g.C), bool) if force is None else force; i = np.nonzero(tous & g.vu & (((px > 0) & (d >= part * m)) | f))[0]; Y, s = decoupe(g.X[i].reshape(-1, 3), np.arange(3 * len(i)).reshape(-1, 3), pas); X, T, k = carreaux(Y, pas); s = i[s[k]]; F = X[T]; a = np.linalg.norm(np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]), axis=1) / 2; c = RD.morceaux(T); gros = (np.bincount(c, a) > 6 * pas ** 2)[c]; T, s = T[gros], s[gros]; cible = 1.5 * budget; nc = int(T.max()) + 1
    B = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (2, 2, .3), (.3, 2, 2), (2, .3, 2)], float); B /= B.sum(1)[:, None]
    for essai in range(16):
        r = RD.allege(X, T, g.N[s], g.U[s], np.zeros(len(T), int), None, None, None, dossier, cible=int(cible), fils=fils, bord=.3, couture=0, image=0, pli=60, libre=1); F = r["P"][r["T"]].astype(float); n = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); a = np.linalg.norm(n, axis=1); F, n = F[a > 1e-7], (n / np.maximum(a, 1e-30)[:, None])[a > 1e-7]; q = np.einsum("kj,tjc->tkc", B, F).reshape(-1, 3)
        t = RD.proches(g.X[i], g.case[i], q, np.repeat(n, len(B), 0), None, 50, fils, dossier)[0].reshape(-1, len(B)); case = np.array([np.bincount(x).argmax() for x in g.case[i][t]]); b, w, _ = RD.proches(g.X[i], g.case[i], (F + .02 * (F.mean(1, keepdims=True) - F)).reshape(-1, 3), np.repeat(n, 3, 0), np.repeat(case, 3), 50, fils, dossier); b = i[b]
        N, U = np.einsum("pj,pjc->pc", w, g.N[b].reshape(-1, 3, 3)), np.einsum("pj,pjc->pc", w, g.U[b].reshape(-1, 3, 2)); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); P = F.reshape(-1, 3); v = np.c_[np.round(P * 1e4), np.repeat(case, 3)].astype(np.int64); _, o, v = np.unique(v, axis=0, return_index=True, return_inverse=True); v = v.reshape(-1); z = np.bincount(v); U = np.stack([np.bincount(v, U[:, k]) / z for k in range(2)], 1); N = np.stack([np.bincount(v, N[:, k]) for k in range(3)], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        dit("      silhouette, essai %d : %d triangles, %d par carreaux, %d gardes, %d sommets" % (essai, len(i), len(T), len(F), len(o)), flush=True)
        if len(o) <= budget or cible < 60: break
        cible *= max(.5, min(.97, budget / len(o) * .99))
    return dict(P=P[o], N=N, U=U, T=v.reshape(-1, 3), source=b[::3], texte=r["texte"], avant=len(i))
