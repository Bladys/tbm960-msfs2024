# -*- coding: utf-8 -*-
"""Niveaux de detail du fuselage vus de loin (1 a 4), module par module. numpy seul : l'exporteur (Blender) et les essais (python) s'en servent de la meme facon.

Idee : un niveau allege ne se montre jamais a moins de 7 m. On cherche d'abord ce qui se voit de si loin, portes fermees, ouvertes et a moitie (vues.py) ; tout le reste part sans que personne le remarque.
Ensuite tout le module est allege d'un coup (reduction.py), la ou l'ecart en millimetres est le plus petit : plus de reglage piece par piece, donc rien a refaire quand les pieces changent."""
import hashlib, os
import numpy as np
import decoupe as DC, gltf_np as GN, reduction as RD, vues as VU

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


ALLEE = ((0, .3, -4.5), (0, .5, -4.0), (0, .4, -5.6), (0, .4, -3.6))              # places toujours vides de la cabine (metres) : l'oeil part de la et va partout ou il passe
OUVRANTS = ("cabine", "pilote", "soute", "gpu", "issue", "oxygene")
OEIL = [dict(dict.fromkeys(OUVRANTS, f), **c) for f, c in ((0.0, {}), (1.0, {}), (.1, dict(direction=20.0, profondeur=-8.0, tab_dir=9.0, tab_prof=-12.0)), (.25, dict(direction=-20.0, profondeur=20.0, tab_dir=-9.0, tab_prof=12.0)), (.5, dict(direction=10.0, profondeur=10.0)), (.75, dict(direction=-10.0, profondeur=-4.0)))] + [{k: 1.0} for k in OUVRANTS]      # positions des ouvrants : tous ensemble, puis chacun seul


def decor(dossier, noms):
    """triangles des autres modules deja exportes (niveau 0, au repos), en metres ; rien si le module manque"""
    L = []
    for n in noms:
        f = os.path.join(dossier, "TBM960_%s_LOD0.gltf" % n)
        if os.path.exists(f): L += [X[I] for noeud, _, m, X, I in GN.Modele(f).morceaux() if not m.get("name", "").endswith(("ZONE_DE_CLIC", "COLLISION"))]
        else: print("ATTENTION : %s absent, le volume ou un oeil peut aller sera trop grand" % os.path.basename(f))
    return np.concatenate(L) if L else np.zeros((0, 3, 3))


def vus_par_un_oeil(g, etat, perce, modeles, dossier, cache=None, marge=2, fils=6, dit=print):
    """preuve face par face du niveau 0 : une face dite cachee est gardee si un rayon parti d'elle atteint une place ou un oeil peut aller, dans l'une des douze positions des ouvrants. Les appareils au hasard de vus_de_pres laissaient
    partir des faces vues par une fente ou d'une place basse. modeles : dossier des autres modules ; ils ferment le volume, et les ailes cachent aussi la vue (sans elles, un oeil entrerait par l'emplanture)."""
    B, C = decor(modeles, ("CAPOT", "MOTEUR", "POSTE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT")), decor(modeles, ("AILE_GAUCHE", "AILE_DROITE")); signe = g.signe("oeil2", OEIL, marge, sorted(perce), ALLEE, *(hashlib.blake2b(np.ascontiguousarray(x, np.float32).tobytes()).hexdigest() for x in (B, C))); R = _cache(cache, signe)
    if R is not None: return R > 0
    voile = getattr(g, "voile", np.zeros(len(g.C), bool)); base = _drap(g, perce) | np.where(voile, 16, 0); noms, os_ = np.unique(g.os, return_inverse=True); corps = np.r_[os_.reshape(-1), np.full(len(B) + len(C), noms.tolist().index("FUSELAGE"))]      # les ailes tiennent a la carlingue
    reste = ~g.vu & (g.aire > 1e-10); R = np.zeros(len(g.C), np.int64)
    for k, e in enumerate(OEIL):
        X = np.concatenate([_pose(g, etat(**e)), B, C]); d = np.r_[base | np.where(reste, 4, 0), np.full(len(B), 34), np.full(len(C), 32)].astype(np.uint8); v, t = VU.oeil(X, d, ALLEE, marge=marge, corps=corps, fils=fils, dossier=dossier); v = v[:len(g.C)]; R = np.maximum(R, v); reste &= v == 0; dit("   oeil, position %d : %s" % (k, t.splitlines()[-1]), flush=True)
    if cache: np.savez_compressed(cache, signature=signe, pixels=R)
    return R > 0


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


VUE = (0, 20, 80, 300, 0)                                                         # ... sauf ceux dont la surface qui se voit sous un angle au moins depasse cela (cm2) : le sac rouge de la soute ne se montre que d'un cote, porte ouverte, mais son absence se remarque


def abandons(g, tous, px, m, groupe, montre, vue=0):
    """triangles des morceaux qui montrent moins de `montre` cm2, comptes en vues reelles (visserie, rivets, bouts de fil), et moins de `vue` cm2 en tout, sous tous les angles reunis. m : pixels par cm2 d'une tole bien degagee."""
    i = np.nonzero(tous & g.vu)[0]; r = np.zeros(len(g.C), bool)
    if len(i) and montre: X, T = _soude(g, i, groupe); c = RD.morceaux(T); r[i] = ((np.bincount(c, px[i]) / m < montre) & (np.bincount(c, g.aire[i] * 1e4 * (px[i] > 0)) < (vue or 1e9)))[c]
    return r


OPTIONS = {1: dict(libre=1), 2: dict(libre=1), 3: dict(libre=1, bord=1, couture=.2, image=.1)}      # libre : deux morceaux qui se touchent peuvent fusionner, l'ecart de forme baisse (au niveau 3, de 19 a 2 mm) ; de pres, bords et coutures d'image tenus serres ; au-dela de 70 m, un pixel fait 4 cm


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


def dernier(g, tous, px, dens, budget, dossier, force=None, pas=.06, part=.25, fils=6, dit=print, bord=.3):
    """dernier niveau : la silhouette, portes fermees, en `budget` sommets au plus. A la distance ou il se montre, un pixel fait 4 a 10 cm : la tole bien degagee est d'abord resoudee par carreaux de 6 cm (plus de tole double, plus de
    recoins qui arretent l'outil), puis allegee, puis chaque triangle reprend l'image de l'ilot qu'il couvre le plus, pris dans les planches principales : une ou deux matieres. dens : (densite, repere) ; force : triangles pris
    d'office (vitres)."""
    d, m = dens; f = np.zeros(len(g.C), bool) if force is None else force; o = np.nonzero(tous & g.vu & (px > 0))[0]; o = o[np.argsort(d[o])]; c = np.cumsum(px[o]); m = min(m, float(d[o[np.searchsorted(c, .5 * c[-1])]]))      # la cabine, vue a travers ses glaces, se compare a elle-meme
    i = np.nonzero(tous & g.vu & (((px > 0) & (d >= part * m)) | f))[0]; Y, s = decoupe(g.X[i].reshape(-1, 3), np.arange(3 * len(i)).reshape(-1, 3), pas); X, T, k = carreaux(Y, pas); s = i[s[k]]; F = X[T]; a = np.linalg.norm(np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]), axis=1) / 2; c = RD.morceaux(T); gros = (np.bincount(c, a) > 6 * pas ** 2)[c]; T, s = T[gros], s[gros]; cible = 1.5 * budget; a = np.bincount(g.M[i], g.aire[i]); i = i[(a > .1 * a.sum())[g.M[i]] | f[i]]
    B = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (2, 2, .3), (.3, 2, 2), (2, .3, 2)], float); B /= B.sum(1)[:, None]
    for essai in range(16):
        r = RD.allege(X, T, g.N[s], g.U[s], np.zeros(len(T), int), None, None, None, dossier, cible=int(cible), fils=fils, bord=bord, couture=0, image=0, pli=60, libre=1); F = r["P"][r["T"]].astype(float); n = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); a = np.linalg.norm(n, axis=1); F, n = F[a > 1e-7], (n / np.maximum(a, 1e-30)[:, None])[a > 1e-7]; q = np.einsum("kj,tjc->tkc", B, F).reshape(-1, 3)
        t = RD.proches(g.X[i], g.case[i], q, np.repeat(n, len(B), 0), None, 50, fils, dossier)[0].reshape(-1, len(B)); case = np.array([np.bincount(x).argmax() for x in g.case[i][t]]); b, w, _ = RD.proches(g.X[i], g.case[i], (F + .02 * (F.mean(1, keepdims=True) - F)).reshape(-1, 3), np.repeat(n, 3, 0), np.repeat(case, 3), 50, fils, dossier); b = i[b]
        N, U = np.einsum("pj,pjc->pc", w, g.N[b].reshape(-1, 3, 3)), np.einsum("pj,pjc->pc", w, g.U[b].reshape(-1, 3, 2)); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); P = F.reshape(-1, 3); v = np.c_[np.round(P * 1e4), np.repeat(case, 3)].astype(np.int64); _, o, v = np.unique(v, axis=0, return_index=True, return_inverse=True); v = v.reshape(-1); z = np.bincount(v); U = np.stack([np.bincount(v, U[:, k]) / z for k in range(2)], 1); N = np.stack([np.bincount(v, N[:, k]) for k in range(3)], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        dit("      silhouette, essai %d : %d triangles, %d par carreaux, %d gardes, %d sommets" % (essai, len(i), len(T), len(F), len(o)), flush=True)
        if len(o) <= budget or cible < 60: break
        cible *= max(.5, min(.97, budget / len(o) * .99))
    return dict(P=P[o], N=N, U=U, T=v.reshape(-1, 3), source=b[::3], texte=r["texte"], avant=len(i))


# ------------------------------------------------------------------ dernier niveau d'un seul tenant : une coque fermee, coupee aux limites des modules
def _pas(o, a, s):
    """le volume o decale d'un carreau le long de l'axe a (s = 1 ou -1), sans repasser par l'autre bord"""
    r = np.zeros_like(o); c = [slice(None)] * 3; d = [slice(None)] * 3; c[a], d[a] = (slice(1, None), slice(None, -1)) if s > 0 else (slice(None, -1), slice(1, None)); r[tuple(c)] = o[tuple(d)]; return r


def _grossit(o, n, libre=None):
    """le volume o grossi de n carreaux (six voisins), sans entrer dans ce qui n'est pas libre"""
    for _ in range(n):
        r = o.copy()
        for a in range(3): r |= _pas(o, a, 1) | _pas(o, a, -1)
        o = r if libre is None else r & libre
    return o


def _dehors(plein):
    """carreaux vides relies au bord du volume : chaque ligne de carreaux vides prend la valeur de ses voisines, axe par axe, jusqu'a ce que plus rien ne change"""
    libre = ~plein; o = np.zeros_like(plein); o[0] = o[-1] = True; o[:, 0] = o[:, -1] = True; o[:, :, 0] = o[:, :, -1] = True; o &= libre; n = -1
    while n != (m := int(o.sum())):
        n = m
        for a in range(3): q = np.moveaxis(plein, a, 2); k = np.cumsum(q, 2, dtype=np.int32); k += (np.arange(q.shape[0] * q.shape[1], dtype=np.int32) * (q.shape[2] + 1)).reshape(q.shape[0], q.shape[1], 1); v = np.moveaxis(o, a, 2); h = np.zeros(int(k.max()) + 1, bool); h[k[v]] = True; o = np.moveaxis(h[k] & ~q, 2, a)
    return o


def coque(X, pas=.04, ferme=5):
    """surface fermee autour des triangles X (n, 3, 3) : tout ce qui ne se rejoint pas depuis le dehors est plein ; les ouvertures de moins de 2 x ferme carreaux sont bouchees. Rend sommets et triangles, tournes vers le dehors."""
    lo = X.min((0, 1)) - (ferme + 3) * pas; n = np.ceil((X.max((0, 1)) - lo) / pas).astype(int) + ferme + 4; Y = decoupe(X.reshape(-1, 3), np.arange(3 * len(X)).reshape(-1, 3), .7 * pas)[0]; k = np.floor((np.concatenate([Y.reshape(-1, 3), Y.mean(1)]) - lo) / pas).astype(np.int64); o = np.zeros(n, bool); o[k[:, 0], k[:, 1], k[:, 2]] = True
    S = ~_grossit(_dehors(_grossit(o, ferme)), ferme, ~o); T, C = [], []; m = n + 1; num = lambda a: (a[:, 0] * m[1] + a[:, 1]) * m[2] + a[:, 2]
    for a in range(3):                                                           # une face par paire de carreaux voisins, l'un plein, l'autre vide
        c, d = [slice(None)] * 3, [slice(None)] * 3; c[a], d[a] = slice(None, -1), slice(1, None); p, q = S[tuple(c)], S[tuple(d)]; f = np.argwhere(p != q); vers = p[f[:, 0], f[:, 1], f[:, 2]]; f[:, a] += 1; e = np.eye(3, dtype=np.int64); u, v = e[(a + 1) % 3], e[(a + 2) % 3]; Q = np.stack([num(f), num(f + u), num(f + u + v), num(f + v)], 1); Q[~vers] = Q[~vers][:, ::-1]; T.append(Q); C.append(f + .5 * (u + v))
    T, C = np.concatenate(T), np.concatenate(C) * pas + lo; v, T = np.unique(T, return_inverse=True); T = T.reshape(-1, 4); z = np.bincount(T.ravel(), minlength=len(v)); P = np.stack([np.bincount(T.ravel(), np.repeat(C[:, j], 4)) / z for j in range(3)], 1); C = P[T].mean(1); P = np.stack([np.bincount(T.ravel(), np.repeat(C[:, j], 4)) / z for j in range(3)], 1); return P, np.concatenate([T[:, (0, 1, 2)], T[:, (0, 2, 3)]]), int(S.sum())


def _normales(P, T):
    X = P[T]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); s = np.stack([np.bincount(T.ravel(), np.repeat(n[:, j], 3), len(P)) for j in range(3)], 1); return s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-15), .5 * np.linalg.norm(n, axis=1)


def _voisines(T):
    """paires de triangles qui se touchent par une arete"""
    n = int(T.max()) + 1; c = (np.sort(np.concatenate([T[:, (0, 1)], T[:, (1, 2)], T[:, (2, 0)]]), 1) @ np.array([n, 1], np.int64)); t = np.tile(np.arange(len(T)), 3); o = np.argsort(c, kind="stable"); m = c[o][1:] == c[o][:-1]; return np.c_[t[o][:-1][m], t[o][1:][m]]


def _sans_ilots(e, E, aire, mini):
    """etiquettes des triangles, ou tout ilot de moins de `mini` metres carres prend l'etiquette de ce qui l'entoure"""
    for _ in range(8):
        c = np.unique(RD.reunis(len(e), E[e[E[:, 0]] == e[E[:, 1]]]), return_inverse=True)[1].reshape(-1); a = np.bincount(c, aire); petit = a[c] < mini
        if not petit.any(): break
        F = np.concatenate([E, E[:, ::-1]]); F = F[petit[F[:, 0]] & (e[F[:, 0]] != e[F[:, 1]]) & (a[c[F[:, 1]]] > a[c[F[:, 0]]])]
        if not len(F): break
        z = np.zeros((c.max() + 1, e.max() + 1)); np.add.at(z, (c[F[:, 0]], e[F[:, 1]]), 1); w = petit & (z.sum(1) > 0)[c]; e = np.where(w, z.argmax(1)[c], e)
    return e


def habille(g, F, i, dossier, fils=6):
    """pose sur chaque triangle F (n, 3, 3) l'image de l'ilot qu'il couvre le plus, parmi les triangles i, ou celui de ses voisins s'il le couvre aussi : chaque changement d'ilot double les sommets. Rend P, N, U, T, triangle source."""
    B = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (2, 2, .3), (.3, 2, 2), (2, .3, 2)], float); B /= B.sum(1)[:, None]; n = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-30)[:, None]; q = np.einsum("kj,tjc->tkc", B, F).reshape(-1, 3)
    t = RD.proches(g.X[i], g.case[i], q, np.repeat(n, len(B), 0), None, 50, fils, dossier)[0].reshape(-1, len(B)); cs, k = np.unique(g.case[i][t], return_inverse=True); z = np.zeros((len(F), len(cs))); np.add.at(z, (np.repeat(np.arange(len(F)), len(B)), k.reshape(-1)), 1.0)
    P = F.reshape(-1, 3); k = np.unique(np.round(P * 1e4).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1, 3); E = _voisines(k); E = np.concatenate([E, E[:, ::-1]]); c = z.argmax(1)
    for _ in range(6): y = np.zeros_like(z); np.add.at(y, (E[:, 0], c[E[:, 1]]), 1.0); c = np.where(z > 0, z + 2.5 * y, -1).argmax(1)
    case = cs[c]; b, w, _ = RD.proches(g.X[i], g.case[i], (F + .02 * (F.mean(1, keepdims=True) - F)).reshape(-1, 3), np.repeat(n, 3, 0), np.repeat(case, 3), 50, fils, dossier); b = i[b]
    N, U = np.einsum("pj,pjc->pc", w, g.N[b].reshape(-1, 3, 3)), np.einsum("pj,pjc->pc", w, g.U[b].reshape(-1, 3, 2)); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); v = np.c_[np.round(P * 1e4), np.repeat(case, 3)].astype(np.int64); _, o, v = np.unique(v, axis=0, return_index=True, return_inverse=True); v = v.reshape(-1); z = np.bincount(v); U = np.stack([np.bincount(v, U[:, k]) / z for k in range(2)], 1); N = np.stack([np.bincount(v, N[:, k]) for k in range(3)], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    return dict(P=P[o], N=N, U=U, T=v.reshape(-1, 3), source=b[::3])


def _hublots(g, j, mini, maxi):
    """petites vitres du masque j : pour chacune, un rectangle de meme aire et de meme place. Rend [(modele, 4 coins, normale, triangle source)] et le masque des grandes vitres."""
    i = np.nonzero(j)[0]; grand = np.zeros(len(g.C), bool); R = []
    if not len(i): return R, grand
    X, T = _soude(g, i, np.zeros(len(g.C), int)); c = RD.morceaux(T); a = np.bincount(c, g.aire[i]); grand[i] = a[c] > maxi
    for k in np.argsort(-a):
        if not mini < a[k] <= maxi: continue
        w = i[c == k]; n = (g.normale[w] * g.aire[w][:, None]).sum(0); n /= np.linalg.norm(n); Y = g.X[w].reshape(-1, 3); o = np.average(g.X[w].mean(1), axis=0, weights=g.aire[w]); u = np.array([0, 0, 1.0]) if abs(n[2]) < .8 else np.array([1.0, 0, 0]); u -= n * (u @ n); u /= np.linalg.norm(u); v = np.cross(n, u); s, h = (Y - o) @ u, (Y - o) @ v; o = o + u * (s.max() + s.min()) / 2 + v * (h.max() + h.min()) / 2; s, h = np.ptp(s) / 2, np.ptp(h) / 2; f = np.sqrt(a[k] / (4 * s * h))
        double = [x for x, q in enumerate(R) if np.linalg.norm(q[1].mean(0) - o) < .10]      # vitre interieure de la meme fenetre : on garde celle du dehors
        q = (g.modele[w[0]], np.array([o + f * (x * s * u + y * h * v) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), n, w[0])
        if not double: R.append(q)
        elif (o - R[double[0]][1].mean(0)) @ n > 0: R[double[0]] = q
    return R, grand


def silhouette(g, tous, vitres, px, modeles, budgets, dossier, pas=.04, ferme=5, mini=.6, couture=.03, ilot=.02, vitre=.2, cache=.05, fils=6, dit=print):
    """dernier niveau des modules `modeles`, portes fermees, d'un seul tenant : la coque fermee de l'ensemble, posee sur la tole qui se voit, reduite avec les limites entre modules (et le tour des vitres) comme coutures, puis coupee.
    Aucun bord libre ne recule, aucune fente ne s'ouvre entre deux modules. Les petits hublots (moins de `vitre` metres carres) sont des rectangles poses 2 cm au-dessus. tous : triangles opaques ; vitres : triangles de vitre tournes vers le dehors ; budgets : sommets au plus par module. Rend {module: P, N, U, T, source}."""
    ici = np.isin(g.modele, modeles) & g.vu; j = np.nonzero(ici & (tous | vitres))[0]; X, T = _soude(g, j, np.zeros(len(g.C), int)); c = RD.morceaux(T); lo, hi = np.full((c.max() + 1, 3), 1e9), np.full((c.max() + 1, 3), -1e9); np.minimum.at(lo, c, g.X[j].min(1)); np.maximum.at(hi, c, g.X[j].max(1)); j = j[(np.linalg.norm(hi - lo, axis=1) > mini)[c]]      # antennes et ferrures : une pointe par piece couterait plus que la tole
    petits, grand = _hublots(g, ici & vitres, .02, vitre); budgets = [b - 4 * sum(x[0] == m for x in petits) for m, b in zip(modeles, budgets)]; P, T, plein = coque(g.X[j], pas, ferme); vis = np.nonzero(ici & ((tous & (px > 0)) | vitres))[0]; N = _normales(P, T)[0]; r, w, e = RD.proches(g.X[vis], np.zeros(len(vis), int), P, N, None, 50, fils, dossier); Y = np.einsum("pj,pjc->pc", w, g.X[vis][r]); P = np.where((e < 1.8 * pas)[:, None], Y, P - .5 * pas * N); a = _normales(P, T)[1]; T = T[a > 1e-9]
    n, a = _normales(P, T); X = P[T]; f = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); f /= np.maximum(np.linalg.norm(f, axis=1), 1e-30)[:, None]; r, _, z = RD.proches(g.X[vis], np.zeros(len(vis), int), X.mean(1), f, None, 50, fils, dossier); r = vis[r]; e = 2 * np.array([modeles.index(m) for m in g.modele[r]]); E = _voisines(T); e = _sans_ilots(e, E, a, .05); e = _sans_ilots(e + grand[r], E, a, .02); libre = np.where(z > 1.8 * pas, cache, 1.0)      # bouchons d'ouverture : le capot et l'aile les couvrent
    dit("      coque fermee : %d carreaux pleins, %d triangles, %.1f m2 ; par module %s" % (plein, len(T), a.sum(), [int((e // 2 == k).sum()) for k in range(len(modeles))]), flush=True)
    poids, vise, bon = np.ones(len(modeles)), 1.45 * np.array(budgets, float), None
    for essai in range(48):
        R = RD.allege(P, T, n[T].reshape(-1, 9), np.zeros((len(T), 6)), e, poids[e // 2] * libre, None, None, dossier, cible=int(vise.sum()), fils=fils, bord=1, couture=couture, image=0, pli=60, libre=1); F = R["P"][R["T"]].astype(float); k = e[R["source"]]; ok = np.linalg.norm(np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]), axis=1) > 1e-7; F, k = F[ok], k[ok]; S = {}
        for i, m in enumerate(modeles):
            L = []
            for v in (0, 1):
                w = k == 2 * i + v
                if not w.any(): continue
                h = np.nonzero(ici & (g.modele == m) & (grand if v else tous & (px > 0)))[0]
                if not v: z = np.bincount(g.M[h], g.aire[h]); h = h[(z > .1 * z.sum())[g.M[h]]]; z = np.bincount(g.case[h], g.aire[h]); h = h[(z > ilot * z.sum())[g.case[h]]]      # une ou deux matieres, sans les petits ilots
                L.append(habille(g, F[w], h, dossier, fils))
            d = np.cumsum([0] + [len(x["P"]) for x in L]); S[m] = dict(P=np.concatenate([x["P"] for x in L]), N=np.concatenate([x["N"] for x in L]), U=np.concatenate([x["U"] for x in L]), T=np.concatenate([x["T"] + y for x, y in zip(L, d)]), source=np.concatenate([x["source"] for x in L]), texte=R["texte"], avant=int((e // 2 == i).sum()))
        ns, nt = np.array([len(S[m]["P"]) for m in modeles]), np.array([len(S[m]["T"]) for m in modeles]); trop = ns / np.array(budgets, float); dit("      silhouette, essai %d : %s triangles, %s sommets, ecart %.0f mm" % (essai, nt.tolist(), ns.tolist(), R["ecart"]), flush=True)
        if (trop <= 1).all() and (bon is None or nt.sum() > sum(len(x["T"]) for x in bon.values())): bon = S
        if bon is not None and (essai > 9 or trop.min() > .94): break
        f = np.clip((.985 - .004 * max(0, essai - 4) - .01 * max(0, essai - 22)) / trop, .5, 1.6); vise = nt * f ** (1 if essai < 3 else .8); poids *= f ** (1.6 if essai < 3 else 1.0); poids = np.maximum(poids / poids.max(), .01)      # aucun module ne s'affaisse pour nourrir les autres : ecart permis dix fois plus grand au plus
    assert bon is not None, "silhouette : budget de sommets jamais tenu"; F = np.concatenate([x["P"][x["T"]] for x in bon.values()]).astype(float)
    for m, C, n, s in petits:
        q = np.concatenate([C, C.mean(0)[None], (C + C[(1, 2, 3, 0), :]) / 2]); r, w, _ = RD.proches(F, np.zeros(len(F), int), q, np.tile(n, (len(q), 1)), None, 50, fils, dossier); e = max(0.0, float(((np.einsum("pj,pjc->pc", w, F[r]) - q) @ n).max())) + .02; x = bon[m]; k = len(x["P"]); x["P"] = np.concatenate([x["P"], C + e * n]); x["N"] = np.concatenate([x["N"], np.tile(n, (4, 1))]); x["U"] = np.concatenate([x["U"], np.repeat(g.U[s].reshape(3, 2)[:1], 4, 0)]); x["T"] = np.concatenate([x["T"], [(k, k + 1, k + 2), (k, k + 2, k + 3)]]); x["source"] = np.concatenate([x["source"], [s, s]])
    if petits: dit("      hublots : %d rectangles" % len(petits), flush=True)
    return bon
