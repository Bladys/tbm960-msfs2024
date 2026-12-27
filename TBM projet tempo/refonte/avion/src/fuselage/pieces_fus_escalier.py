# -*- coding: utf-8 -*-
"""Escalier de cabine, main courante et marchepied du pilote (TBM 960).

Chaque mecanisme est dessine DEPLOYE, dans les reperes de mouv_fus_escalier.py (= K), puis ramene a l'etat releve par K.FERME[groupe].
  escalier    : repere local (u vers l'exterieur, v vers le haut, f vers l'avant) ; |f| = 7,11 a 8,05 pour les limons, 6,5 pour les marches
  main courante, marchepied : plan (x, y) de l'avion, a = epaisseur
Cotes relevees par cameras calees sur N960DH et F-HAHF (960) et sur N2PD (930, meme escalier, photo de pres) ; mecanisme : manuel, figures 7.3.11 a 7.3.13."""
import math, os
import numpy as np
from geo import *
from formes import repere, rect, adouci, rentre, bloc, enveloppe, balaye, coude, souple, propre, bombee
from geo import tessellate_polygon, Vector
import cotes_fuselage as F
import rubans as RB
import mouv_fus_escalier as K
import mouv_fus_porte_cabine as MPC      # coupe de la tole de seuil, ou se posent les charnieres

POLI, NOIR, LAITON, VIS = "alu_poli_ext", "peinture_noire", "cadmium_jaune", "visserie"
GARNI, FIL_GARNI = {"claire": ("z_cuir_paroi", "couture_claire"), "sombre": ("z_cuir_ebene", "couture_sombre")}[os.environ.get("TBM_PAROI_BASSE", "claire")]          # escalier replie : meme cuir que le bas des parois (guide Daher, planche London)
CHROMES = ("ESC_LIMON_AV", "ESC_LIMON_AR", "ESC_BARRES", "ESC_POIGNEE", "ESC_MARCHE_MI_NEZ", "ESC_MARCHE_BAS_NEZ", "ESC_PALIER_ARETE")          # chromes sur le vrai : limons, barres, poignee, nez
CAOUT, CHAMP = "caoutchouc_noir", "nickel"                       # tapis des marches ; tetes de goupille champagne pale du 960
MIR = np.diag([1.0, 1.0, -1.0, 1.0])


# ================================================================== outils
def _tri(boucles, z, haut, fin, du):
    """face plane percee : boucles[0] le bord, les suivantes les trous."""
    plat = [q for b in boucles for q in b]; Fa, U = [], []
    for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in boucles]):
        a, b, c = (plat[i] for i in t); s = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(s) < 1e-11: continue
        t = tuple(t) if (s > 0) == haut else (t[0], t[2], t[1]); Fa.append(t); U.append([((1 if haut else -1) * plat[i][0] + du, plat[i][1]) for i in t])
    return Piece().ajoute([(x, y, z) for x, y in plat], Fa, U, fin)


def _mur(A, B, za, zb, fin, du, ferme=True):
    """bande entre deux boucles de meme taille : A a la cote za, B a la cote zb."""
    m = len(A); Fa, U = [], []; arc = 0.0; dec = du
    for i in range(m if ferme else m - 1):
        j = (i + 1) % m; l = max(math.dist(A[i], A[j]), math.dist(B[i], B[j])); h = max(abs(zb - za), math.dist(A[i], B[i]))
        if arc > 9.0: arc = 0.0; dec += 14.0
        Fa.append((i, j, m + j, m + i)); U.append([(dec + arc, za), (dec + arc + l, za), (dec + arc + l, za + h), (dec + arc, za + h)]); arc += l
    return Piece().ajoute([(x, y, za) for x, y in A] + [(x, y, zb) for x, y in B], Fa, U, fin)


def manteau(N, fin, du):
    """parois d'une plaque : boucles [(contour, z), ...] de meme taille, de bas en haut, dans une seule bande de texture (les anneaux voisins partagent leurs sommets)."""
    m = len(N[0][0]); L_ = [max(math.dist(C[i], C[(i + 1) % m]) for C, _ in N) for i in range(m)]; Fa, U = [], []; v = [0.0]
    for (A, za), (B, zb) in zip(N[:-1], N[1:]): v.append(v[-1] + max(math.hypot(zb - za, *(np.subtract(A[i], B[i]))) for i in range(m)))
    arc_ = 0.0; dec = du
    for i in range(m):
        if arc_ > 9.0: arc_ = 0.0; dec += 14.0
        j = (i + 1) % m
        for k in range(len(N) - 1): Fa.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); U.append([(dec + arc_, v[k]), (dec + arc_ + L_[i], v[k]), (dec + arc_ + L_[i], v[k + 1]), (dec + arc_, v[k + 1])])
        arc_ += L_[i]
    return Piece().ajoute([(x, y, z) for C, z in N for x, y in C], Fa, U, fin)


def recarte(p, seuil=52.0, haut=.30):
    """Rattache a la carte de chaque face plane les chanfreins, conges et petits rebords qui la touchent sous moins de `seuil` degres : la matiere passe l'arete sans couture et le fichier du jeu perd un quart de ses sommets. La forme ne change pas."""
    n = len(p.f)
    if n < 5: return p
    v = np.asarray(p.v, float); ids = np.unique(np.round(v * 1e4 + .137).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); N = np.zeros((n, 3)); E = {}
    for i, f in enumerate(p.f):
        q = v[list(f)]; N[i] = np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0) / 2
        for k in range(len(f)):
            a, b = int(ids[f[k]]), int(ids[f[(k + 1) % len(f)]])
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append((i, k, a < b))
    A = np.linalg.norm(N, axis=1); U = N / np.maximum(A, 1e-12)[:, None]; vois = [[] for _ in range(n)]; pere = list(range(n))
    def racine(i):
        while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
        return i
    for q in E.values():
        if len(q) != 2: continue
        (i, k, s), (j, l, t) = q
        if i == j or s == t or p.m[i] != p.m[j]: continue
        vois[i].append(j); vois[j].append(i); a, b, c, d = p.uv[i][k], p.uv[i][(k + 1) % len(p.f[i])], p.uv[j][l], p.uv[j][(l + 1) % len(p.f[j])]
        if max(abs(a[0] - d[0]), abs(a[1] - d[1]), abs(b[0] - c[0]), abs(b[1] - c[1])) < 2e-4: pere[racine(i)] = racine(j)
    G = {}; bases = []
    for i in range(n): G.setdefault(racine(i), []).append(i)
    for g in G.values():      # ilots plans dont la carte est a l'echelle : les bases
        s, a = N[g].sum(0), A[g].sum()
        if a < 1e-5 or np.linalg.norm(s) < .9999 * a: continue
        z = s / np.linalg.norm(s); x = np.eye(3)[int(np.argmin(np.abs(z)))]; x = x - (x @ z) * z; x /= np.linalg.norm(x); y = np.cross(z, x); q = np.concatenate([v[list(p.f[i])] for i in g]); u = np.concatenate([np.asarray(p.uv[i], float) for i in g]); o = q[0]; B = np.c_[(q - o) @ x, (q - o) @ y, np.ones(len(q))]; X = np.linalg.lstsq(B, u, rcond=None)[0]
        if np.abs(B @ X - u).max() < 2e-3 and .6 < abs(np.linalg.det(X[:2])) < 1.6: bases.append((a, g, z, o, x, y, X))
    bases.sort(key=lambda b: -b[0]); pris = np.zeros(n, bool); aire_ = {i: b[0] for b in bases for i in b[1]}; c = math.cos(math.radians(seuil)); uv = list(p.uv)
    for a, g, z, o, x, y, X in bases:
        file = [i for i in g if not pris[i]]; pris[file] = True
        while file:
            for j in vois[file.pop()]:
                if pris[j] or aire_.get(j, 0) > .5 * a or U[j] @ z < c: continue
                q = v[list(p.f[j])] - o
                if np.abs(q @ z).max() > haut: continue
                pris[j] = True; uv[j] = [tuple(w) for w in np.c_[q @ x, q @ y, np.ones(len(q))] @ X]; file.append(j)
    p.uv = uv; aligne(p)
    if not hasattr(p, "angle"): p.angle = 50.0
    return p


def aligne(p):
    """tourne la carte de chaque ilot pour que ses plus longues aretes suivent la grille des pixels : en biais, un chanfrein plus etroit qu'un pixel est rendu en dents de corde."""
    n = len(p.f); v = np.asarray(p.v, float); ids = np.unique(np.round(v * 1e4 + .137).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); E = {}; pere = list(range(n)); N = np.zeros((n, 3))
    def racine(i):
        while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
        return i
    for i, f in enumerate(p.f):
        q = v[list(f)]; w = np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0); N[i] = w / max(np.linalg.norm(w), 1e-12)
        for k in range(len(f)):
            a, b = int(ids[f[k]]), int(ids[f[(k + 1) % len(f)]])
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append((i, k, a < b))
    interne = set()
    for q in E.values():
        for x in range(len(q)):
            for y in range(x + 1, len(q)):
                (i, k, s), (j, l, t) = q[x], q[y]; a, b, c, d = p.uv[i][k], p.uv[i][(k + 1) % len(p.f[i])], p.uv[j][l], p.uv[j][(l + 1) % len(p.f[j])]
                if s == t: c, d = d, c
                if i != j and max(abs(a[0] - d[0]), abs(a[1] - d[1]), abs(b[0] - c[0]), abs(b[1] - c[1])) < 2e-4:
                    pere[racine(i)] = racine(j)
                    if N[i] @ N[j] > .985: interne |= {(i, k), (j, l)}      # arete lisse : elle ne marque rien
    G = {}
    for i in range(n): G.setdefault(racine(i), []).append(i)
    uv = list(p.uv)
    for g in G.values():
        U = [np.asarray(uv[i], float) for i in g]; S = np.array([[*u[k], *u[(k + 1) % len(u)]] for i, u in zip(g, U) for k in range(len(u)) if (i, k) not in interne]).reshape(-1, 4); d = S[:, 2:] - S[:, :2]; l = np.linalg.norm(d, axis=1); d, l = d[l > 1e-6], l[l > 1e-6]
        if not len(l): continue
        t = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 90.0; c = t[l > .3 * l.max()]; e = np.abs((t[None] - c[:, None] + 45.0) % 90.0 - 45.0); s = (l * l * np.clip(1 - e / 1.5, 0, 1)).sum(1); k = int(s.argmax())
        if s[k] < .2 * (l * l).sum(): continue
        w = c[k] if c[k] < 45 else c[k] - 90.0; m = np.abs((t - c[k] + 45.0) % 90.0 - 45.0) < 1.5; w += float((((t[m] - c[k] + 45.0) % 90.0 - 45.0) * l[m] ** 2).sum() / (l[m] ** 2).sum())
        if abs(w) < .1: continue
        a = math.radians(-w); R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]); o = np.concatenate(U).mean(0)
        for i, u in zip(g, U): uv[i] = [tuple(x) for x in (u - o) @ R + o]
    p.uv = uv; return p


def tetes(poses, d, bande="vis_inox"):
    """tetes de vis affleurantes, en decalcomanie : [(point, normale[, tour]), ...] au diametre d (pouces) ; dans l'image, la tete fait 6,5 mm."""
    p = RB.pastille(poses, bande); k = d * 25.4 / (6.5 if bande != "rivets" else 4.3); q = p.v.reshape(-1, 4, 3); c = q.mean(1, keepdims=True); p.v = (c + (q - c) * k).reshape(-1, 3); return p


def direct(C): C = [tuple(map(float, q)) for q in C]; return C if aire(C) > 0 else C[::-1]


def dalle(C, z0, z1, c=.03, b=0.0, poches=(), fin=POLI, fin_cote=None, pans=1):
    """Plaque de contour C entre z0 et z1, aretes chanfreinees : c dessus, b dessous (arrondies si pans > 1). poches : (contour, cote du fond ou None si le trou traverse, chanfrein, finition du fond ou None[, conge du fond])."""
    P = direct(C); Q = rentre(P, c) if c else P; B = rentre(P, b) if b else P; fc = fin_cote or fin; R = Piece(); H = [(direct(q[0]), *q[1:4]) for q in poches]; cg = [q[4] if len(q) > 4 else 0 for q in poches]
    haut = [Q] + [rentre(h, -ch) if ch else h for h, _, ch, _ in H]; bas = [B] + [rentre(h, -ch) if ch else h for h, zf, ch, _ in H if zf is None]
    R = R + _tri(haut, z1, True, fin, 0) + _tri(bas, z0, False, fin, 1000)
    j = [math.pi / 2 * k / pans for k in range(1, pans)]; N = ([(z0, B)] + [(z0 + b - b * math.sin(t), rentre(P, b * (1 - math.cos(t)))) for t in j[::-1]] if b else []) + [(z0 + b, P), (z1 - c, P)] + ([(z1 - c + c * math.sin(t), rentre(P, c * (1 - math.cos(t)))) for t in j] + [(z1, Q)] if c else [])
    R = R + manteau([(C_, z) for z, C_ in N], fc, 2000)
    for k, (h, zf, ch, ff) in enumerate(H):
        g = h[::-1]; t = haut[1 + k][::-1]; du = 4000 + 120 * k
        haut_ = [(g, z1 - ch), (t, z1)] if ch else [(g, z1)]
        if zf is None: R = R + manteau(([(t, z0), (g, z0 + ch)] if ch else [(g, z0)]) + haut_, fin, du)
        elif cg[k]:      # conge arrondi au pied des parois
            r = cg[k]; b_ = [math.pi / 2 * i / 3 for i in range(1, 3)] if r < .16 else [math.pi / 2 * i / 4 for i in range(1, 4)]
            R = R + manteau([(rentre(h, r)[::-1], zf)] + [(rentre(h, r * (1 - math.sin(a_)))[::-1], zf + r * (1 - math.cos(a_))) for a_ in b_] + [(g, zf + r)] + haut_, fin, du) + _tri([rentre(h, r)], zf, True, ff or fin, du + 80)
        else: R = R + manteau([(g, zf)] + haut_, fin, du) + _tri([h], zf, True, ff or fin, du + 80)
    return propre(R)


def loft(S, fin=POLI, bouts=True):
    """Volume ferme passant par des sections (n, 3) de meme taille."""
    S = [np.asarray(s, float) for s in S]; m = len(S[0]); V = np.concatenate(S); Fa, U = [], []; L = np.r_[0, np.cumsum([np.linalg.norm(b.mean(0) - a.mean(0)) for a, b in zip(S[:-1], S[1:])])]; per = [np.r_[0, np.cumsum(np.linalg.norm(np.roll(s, -1, 0) - s, axis=1))] for s in S]; per = [q - q[-1] / 2 for q in per]      # chaque section a sa propre largeur : la texture ne s'etire pas
    for i in range(len(S) - 1):
        for j in range(m): k = (j + 1) % m; Fa.append((i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j)); U.append([(per[i][j], L[i]), (per[i][j + 1], L[i]), (per[i + 1][j + 1], L[i + 1]), (per[i + 1][j], L[i + 1])])
    R = Piece().ajoute(V, Fa, U, fin)
    if bouts:
        for s, haut, du in ((S[0], False, 300.0), (S[-1], True, 340.0)):
            n = np.cross(np.roll(s, -1, 0) - s.mean(0), s - s.mean(0)).sum(0) * -1; M = repere(s.mean(0), n, s[1] - s[0]); q = (np.c_[s, np.ones(m)] @ np.linalg.inv(M).T)[:, :2]; R = R + _tri([[tuple(p) for p in q]], 0, haut, fin, du).T(M)
        if sum(np.dot(R.v[f[0]], np.cross(R.v[f[i]], R.v[f[i + 1]])) for f in R.f for i in range(1, len(f) - 1)) < 0: R.f = [f[::-1] for f in R.f]; R.uv = [u[::-1] for u in R.uv]      # faces vers l'exterieur
    return R


def couche(p, deg):
    """tourne les deux grandes faces d'une dalle dans la texture, pour y ranger dans sa longueur une piece posee en biais."""
    def t(u, v, o, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return (o + (u - o) * c - v * s, (u - o) * s + v * c)
    for i, q in enumerate(p.uv):
        m = sum(u for u, _ in q) / len(q)
        if abs(m) < 100 or abs(m - 1000) < 100: p.uv[i] = [t(u, v, 0 if m < 500 else 1000, deg if m < 500 else -deg) for u, v in q]
    return p


def decale(P, d):
    """polyligne ouverte decalee de d vers la droite du sens de marche."""
    P = np.asarray(P, float); e = np.diff(P, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; n = np.stack([e[:, 1], -e[:, 0]], 1); m = np.concatenate([n[:1], n[1:] + n[:-1], n[-1:]]); m /= np.linalg.norm(m, axis=1)[:, None]
    m /= np.concatenate([[1], np.maximum((m[1:-1] * n[1:]).sum(1), .4), [1]])[:, None]; return P + d * m


def arc(c, r, a0, a1, n=None):
    """points d'un arc, angles en degres."""
    n = n or max(2, int(abs(a1 - a0) / 18)); t = np.radians(np.linspace(a0, a1, n + 1)); return [(c[0] + r * math.cos(x), c[1] + r * math.sin(x)) for x in t]


def rond(u, v, r, n, dec=.13):
    """cercle dont les points ne sont alignes avec ceux d'aucun autre trou."""
    return [(u + r * math.cos(dec + 2 * math.pi * k / n), v + r * math.sin(dec + 2 * math.pi * k / n)) for k in range(n)]


def tete(d, h, empreinte="croix", fin=VIS, n=12, prof=None, fond="fond_vis", bombe=.35):
    """Tete de vis fermee, base a z = 0. empreinte : croix, six, fente, rien."""
    r = d / 2; prof = prof or .55 * h
    if empreinte == "croix": l, w, q = .60 * r, .18 * r, .12 * r; E = [(l, -q), (l, q), (w, w), (q, l), (-q, l), (-w, w), (-l, q), (-l, -q), (-w, -w), (-q, -l), (q, -l), (w, -w)]
    elif empreinte == "six": E = rond(0, 0, .52 * r, 6, .21)
    elif empreinte == "fente": l = min(.80 * r, r - bombe * h - .015); E = [(l, -.13 * r), (l, .13 * r), (-l, .13 * r), (-l, -.13 * r)]
    else: E = None
    return dalle(cercle(0, 0, r, n), 0, h, bombe * h, 0, [(E, h - prof, 0, fond)] if E else [], fin)


def ecrou(plat, h, fin=VIS, bout=0.0):
    """ecrou six pans avec bout de vis."""
    p = dalle(cercle(0, 0, plat / math.sqrt(3), 6), 0, h, .12 * plat, 0, [], fin); return p + tige(h - .01, h + bout, .27 * plat, 10, fin, min(.03, .4 * (bout + .01))) if bout else p


def gauche_droite(f):
    """la meme piece des deux cotes de l'escalier (z = |f|)."""
    return f(1) + f(-1).T(MIR)


L = []


def met(p, nom, os_, libelle, ref="[M] [P]", eclate=(0, 0, 0), M=None, **k):
    """range une piece dessinee deployee : M = place dans H de l'etat deploye, si la piece n'est pas deja dans le repere de son groupe."""
    if nom in CHROMES: p.m = ["chrome" if m == POLI else m for m in p.m]
    if os_ in K.FERME: p2 = p.T(K.FERME[os_] @ (M if M is not None else np.eye(4)))
    else: p2 = p.T(M) if M is not None else p
    for a in ("angle", "sens"):
        if hasattr(p, a): setattr(p2, a, getattr(p, a))
    d = dict(p=p2, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, atlas="T"); d.update(k)      # planche T : escalier et coffre, jamais repeinte par une livree
    if d["atlas"] == "T": recarte(p2)
    else: p2.sens = True
    if d["atlas"] == "U": d.setdefault("niv", 2)
    L.append(d)


# ================================================================== 1. escalier de cabine
E_ = "ESCALIER"; ZI, ZA, ZE = 7.11, 7.40, 8.05                    # bord interieur de la semelle, ame, face exterieure des limons
CHAR_AV, CHAR_AR, R_CV, R_CH = K.AXE_AV, K.AXE_AR, .42, .46      # tourillons et rayons de leurs bossages
_col = lambda C, S, r: coude([(*q, 0) for q in S[:1]] + [(*C, 0)] + [(*S[1], 0)], [r], 15)[:, :2]
BORD_AV = np.concatenate([_col((3.90, .15), [(-.92, 1.17), (4.70, -1.625)], .42), [(5.5, -3.4), (12.4, -10.45), (16.0, -14.71)]])          # face avant de la semelle, limon avant [M]
BORD_AR = np.concatenate([_col((4.17, .40), [(-1.20, 1.17), (4.75, -1.215)], .42), [(5.33, -2.83), (6.83, -5.17), (9.0, -8.42), (10.67, -10.0), (12.17, -11.5), (13.83, -13.33), (15.42, -15.33)]])          # limon arriere [M]
P1, P2, B1, B2 = K.P1, K.P2, K.B1, K.B2


def semelle(bord, e=.20, z0=ZI, z1=ZE + .012):
    return dalle([tuple(q) for q in bord] + [tuple(q) for q in decale(bord, e)[::-1]], z0, z1, .035, .035)


FOND, CADRE = 7.58, ZE - .02                                     # face exterieure de l'ame mince ; dessus des nervures


def nervures(pts, r=.07): return adouci(pts, r)


VIS8 = ((11.46, -11.64), (10.89, -12.29), (11.59, -12.31), (11.11, -12.93), (12.36, -12.84), (11.89, -13.50), (12.58, -13.52), (12.09, -14.12))      # huit fixations au fond de la grande poche du limon avant [M]


def limon_avant():
    """Limon avant : semelle polie en saillie, ame mince poli-miroir cote marches, nervures en treillis cote exterieur (960) [M] N960DH, F-HAHF ; dos et pied [M] N2PD.
    Les poches et les huit fixations sont relevees par rayons ; la profondeur vient de l'ecart entre les deux photos."""
    i0 = int(np.argmin(np.abs(BORD_AV[:, 0] - 3.05) + 9 * (BORD_AV[:, 1] < .12))); iK = len(BORD_AV) - 3; K0, K1 = BORD_AV[iK - 1], BORD_AV[iK]; Kp = K1 - .12 * (K1 - K0) / np.linalg.norm(K1 - K0)
    bras, poig, bas = BORD_AV[:i0 + 1], np.vstack([BORD_AV[i0 - 1:iK], Kp]), np.vstack([Kp - .02 * (K1 - K0) / np.linalg.norm(K1 - K0), BORD_AV[iK:]])
    p = semelle(bras) + semelle(decale(poig, .07), .16, ZI + .07, ZE - .06) + semelle(bas)
    c = decale(BORD_AV, .16); haut = [tuple(q) for q in c[1:-1]]; dessous = [(3.36, -3.54), (2.86, -2.34), (2.55, -1.84), (1.42, -1.02), (1.05, .02), (.86, .12)] + arc(CHAR_AV, R_CV, -92, -262)      # passe au-dessus du coin du carenage
    pied = [(15.86, -14.86), (15.22, -15.60), (14.90, -16.15), (14.42, -17.05)]; dos = [(5.52, -7.21), (4.91, -6.22), (4.18, -4.84)]
    ame = haut + pied + arc(P2, .60, 8, -122) + [(12.76, -17.66), (12.46, -17.40), (12.38, -16.38), (12.06, -15.12), (11.78, -14.45), (9.60, -11.55), (7.60, -9.28), (6.10, -8.35)] + dos + dessous
    p = p + couche(dalle(ame, ZA, FOND, .015, .02), 52)
    cadre = haut + pied + arc(P2, .50, 8, -188) + [(13.28, -16.50), (12.94, -14.98), (12.32, -14.90), (11.88, -14.42), (9.70, -11.50), (7.68, -9.22), (6.15, -8.31)] + dos + dessous
    P = [([(8.45, -6.98), (9.70, -8.24), (7.92, -8.24)], .06), ([(7.95, -8.44), (9.90, -8.44), (11.22, -9.79), (10.04, -11.04), (9.60, -11.04), (7.96, -9.16)], .09), ([(11.38, -9.98), (12.44, -11.04), (10.34, -11.04)], .07),
         ([(9.88, -11.22), (12.60, -11.22), (13.90, -12.82), (12.72, -14.44), (12.16, -14.44)], .09), ([(14.08, -12.98), (15.30, -14.44), (12.98, -14.44)], .07), ([(14.46, -14.72), (15.44, -14.95), (14.92, -15.62), (14.52, -16.30)], .06)]
    p = p + couche(dalle(cadre, FOND - .02, CADRE, .035, 0, [(nervures(q, r + .05), FOND + .004, .018, "alu_brosse", .72 * (r + .05)) for q, r in P]), 52)      # fraisage : coins ronds, conge au pied des parois, fond satine
    p = p + dalle(arc(P1, .55, 60, 268) + [(7.36, -9.08), (10.72, -9.08), (9.52, -7.88), (7.98, -7.88)], 7.12, ZA + .02, .02, .05)                                       # bossage de l'axe de la marche du milieu [M]
    p = p + dalle(rond(*P1, .53, 28), 6.90, 7.14, .02, .035, [], NOIR)
    p = p + dalle([(15.80, -14.98), (15.18, -15.62), (14.86, -16.17), (14.40, -17.05)] + arc(P2, .52, 8, -200) + [(13.62, -16.62), (14.60, -15.86), (15.10, -15.18)], 7.12, ZA + .02, .02, .09)                           # pied epaissi, a facette [M]
    p = p + tube(ZA - .045, ZA + .02, .20, .31, 20, NOIR, .02).T(tra(13.90, -15.63, 0)) + tige(ZA - .10, ZA + .02, .205, 16, "alu_brosse", .02).T(tra(13.90, -15.63, 0))                                     # pion a bague noire [M]
    return p + tube(ZA - .10, ZE + .03, .20, R_CV - .03, 24, POLI, .03).T(tra(*CHAR_AV, 0))


def limon_arriere():
    """Limon arriere : plaque pleine en haut, poches et nervure en X, bras etroit qui porte le galet blanc [M] N2PD."""
    c = decale(BORD_AR, .15); C = [tuple(q) for q in c[1:-1]] + [(15.32, -15.46), (15.02, -16.02), (14.76, -16.52)] + arc((14.25, -17.00), .42, 30, -168) + [(13.72, -16.42), (13.02, -15.50), (12.80, -14.90), (12.66, -14.55), (10.33, -11.5), (8.0, -9.58), (7.08, -9.08), (6.67, -8.67), (5.17, -6.0), (4.0, -3.5), (3.5, -2.5), (2.75, -1.42), (1.35, -.42), (1.05, .04), (.86, .12)] + arc(CHAR_AR, R_CH, -92, -262)
    f = 7.55; poches = [(nervures([(8.92, -8.80), (10.38, -10.15), (10.50, -10.92), (10.25, -11.18), (8.16, -9.60)], .15), f, .02, "alu_brosse", .11),
              (nervures([(10.86, -10.86), (13.95, -13.96), (12.84, -14.46), (10.55, -11.78)], .14), f, .02, "alu_brosse", .11),
              (nervures([(14.18, -14.32), (14.72, -14.90), (14.58, -15.06), (13.30, -14.74)], .06), f, .02, "alu_brosse"),
              (nervures([(13.26, -15.04), (14.20, -15.24), (14.66, -15.46), (14.52, -15.86), (14.56, -16.10), (14.36, -16.28), (14.12, -16.24), (13.30, -15.46)], .07), f, .02, "alu_brosse"),
              (rond(14.95, -15.70, .135, 14), 7.80, .015, "fond_vis")]
    p = couche(dalle(C, ZA, CADRE, .035, .02, poches), 52) + semelle(BORD_AR)
    for u, v in ((11.08, -11.45), (12.23, -12.75), (13.32, -14.02)): p = p + dalle(rond(u, v, .19, 14), f - .02, CADRE - .07, .02, 0, [(rond(u, v, .105, 12, .3), f + .1, .012, "fond_vis")])      # bossages perces de la longue poche
    p = p + dalle(arc(P1, .55, 60, 268) + [(7.36, -9.08), (9.30, -9.08), (8.52, -7.88), (7.98, -7.88)], 7.12, ZA + .02, .02, .05) + dalle(rond(*P1, .53, 28), 6.90, 7.14, .02, .035, [], NOIR)
    return p + tube(ZA - .10, ZE + .03, .20, R_CH - .03, 24, POLI, .03).T(tra(*CHAR_AR, 0))


def galet():
    return revolution([(ZE - .06, 0), (ZE - .06, .52), (ZE - .02, .575), (ZE + .09, .575), (ZE + .135, .53), (ZE + .135, .30), (ZE + .105, .27), (ZE + .105, 0)], 36, "mastic_creme", seuil=50).T(tra(14.25, -17.00, 0)) + (tige(ZE + .095, ZE + .125, .235, 20, "inox", .012) + tete(.30, .085, "six", "acier_nu", 16).T(tra(0, 0, ZE + .120))).T(tra(14.25, -17.00, 0))      # galet de nylon ivoire, rondelle et axe a six pans creux


def petites_vis():
    """vis fraisees des limons, affleurantes, et fixations au fond de la grande poche avant : decalcomanies."""
    ar = tetes([((u, w, -CADRE), (0, 0, -1)) for u, w in ((3.58, -.08), (6.78, -5.45), (8.72, -8.52), (7.72, -9.36))], .25); av = tetes([((u, w, CADRE), (0, 0, 1)) for u, w in ((6.55, -5.35), (4.05, -1.35))], .25)
    p = ar + av + tetes([((u, w, FOND + .004), (0, 0, 1)) for u, w in VIS8], .24); p.sens = True; return p


def vis_limons():
    """gros boulons des bras, boulon noir de l'axe avant."""
    q = Piece()
    croix = [(x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)) for t in (0, math.pi / 2, math.pi, 3 * math.pi / 2) for x, y in ((.74, -.27), (.74, .27), (.46, .46))]
    boulon = dalle(croix, CADRE - .02, CADRE + .025, .015, 0, [], "alu_brut") + tube(CADRE + .005, CADRE + .075, .24, .40, 24, NOIR, .02) + tete(.46, .06, "six", LAITON, 16).T(tra(0, 0, CADRE + .005))
    p = (q + boulon.T(tra(2.30, -.36, 0)) + tete(.36, .03, "rien", "acier_nu", 16, bombe=.6).T(tra(*P1, CADRE - .012))).T(MIR)
    p = p + dalle(rond(*P1, .37, 6, .2), CADRE - .02, CADRE + .22, .05, 0, [], NOIR) + tige(CADRE - .02, CADRE + .33, .16, 12, NOIR, .03).T(tra(*P1, 0)); return p


def axes_marches():
    """Axes des deux marches : ecrou et rondelle de laiton cote marche, bague de bronze entre l'equerre de la marche et le bossage du limon [M] N2PD."""
    R = Piece()
    for i, (u, v) in enumerate((P1, P2)):
        q = tube(6.455, 7.14 if i else 6.92, .15, .30, 18, "bronze", .02) + dalle(rond(0, 0, .37, 20), 6.145, 6.215, .015, .015, [], "acier_usine") + dalle(rond(0, 0, .19, 6), 6.03, 6.16, .02, .045, [], "acier_nu") + tige(5.93, 7.60, .10, 10, "acier_nu", .03)
        if i: q = q + dalle(rond(0, 0, .27, 6, .1), 7.60, 7.92, .03, 0, [], VIS) + tige(7.5, 8.12, .13, 12, "acier_nu", .03)      # bout de boulon qui depasse du pied avant [M]
        R = R + q.T(tra(u, v, 0))
    return R


def axes_marches_ar():
    R = Piece()
    for i, (u, v) in enumerate((P1, P2)): R = R + (tube(6.455, 7.14 if i else 6.92, .15, .30, 18, "bronze", .02) + dalle(rond(0, 0, .37, 20), 6.145, 6.215, .015, .015, [], "acier_usine") + dalle(rond(0, 0, .19, 6), 6.03, 6.16, .02, .045, [], LAITON) + tige(5.93, 7.50, .10, 10, "acier_nu", .03)).T(tra(u, v, 0))
    return R.T(MIR)


def pied_arriere():
    """pied du limon arriere : piece epaisse, sous le bout de la semelle, qui porte l'axe de la marche basse [M] N2PD."""
    return dalle([(15.30, -15.42), (15.18, -15.70), (14.55, -16.28), (14.20, -17.30)] + arc(P2, .54, -4, -196) + [(13.42, -16.40), (14.05, -15.86), (14.55, -15.36)], 7.12, 7.66, .05, .07, [], POLI)


PL = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])      # plan horizontal : X = u, Y = w (vers l'arriere), Z = v
PAS = .485                                                       # pas des cotes du tapis [M]


def cotes_tapis(u0, n, w0, w1, v0, h=.105, larg=.40, saute=None):
    """cotes arrondies du tapis de caoutchouc, le long de w, separees par un sillon etroit [M] N2PD ; saute(i) rend la liste des troncons (w0, w1) de la cote i. Ouvertes dessous et couchees au bout jusqu'a la tole : le dessous n'est jamais vu."""
    l = larg / 2; prof = np.array([(-l, -.012), (-l, .52 * h), (-.68 * l, .90 * h), (0, h), (.68 * l, .90 * h), (l, .52 * h), (l, -.012)]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]; d -= d[-1] / 2; m = len(prof); R = Piece()
    for i in range(n):
        u = u0 + i * PAS
        for a, b in (saute(i) if saute else [(w0, w1)]):
            S = ((a, .72, .10), (a + .075, 1, 1), (b - .075, 1, 1), (b, .72, .10)); V = [(u + x * k, v0 - .012 + (y + .012) * k2, -w) for w, k, k2 in S for x, y in prof]
            R = R + Piece().ajoute(V, [(j * m + t, j * m + t + 1, (j + 1) * m + t + 1, (j + 1) * m + t) for j in range(3) for t in range(m - 1)], [[(S[j + e][0], d[t + f]) for e, f in ((0, 0), (0, 1), (1, 1), (1, 0))] for j in range(3) for t in range(m - 1)], "antiderapant")
    R.sens = True; R.angle = 70.0; return R


U_PAL0, U_PAL1 = -1.62, 3.62; ENC = (-2.62, .82, .55)            # palier : bords arriere et avant ; echancrure de la gache et du crochet de porte (w0, w1, fond u)
ENC2 = (1.02, 2.86, -1.02)                                       # seconde echancrure, autour des deux plaquettes vissees sur le seuil [P] TBM 910, N2PD


def palier():
    """Tole du palier, echancree autour de la gache de la porte et des plaquettes du seuil. Coin avant coupe et dessous delarde : une fois releve, ce bord passe devant la bande noire de la porte."""
    e, g = ENC, ENC2; C = [(U_PAL1, -7.04), (U_PAL1, 7.04), (-.95, 7.04), (-.95, 6.35), (U_PAL0, 5.62), (U_PAL0, g[1]), (g[2], g[1]), (g[2], g[0]), (U_PAL0 + .04, g[0]), (U_PAL0 + .04, e[1]), (e[2], e[1]), (e[2], e[0]), (U_PAL0, e[0]), (U_PAL0, -3.60), (-1.03, -7.04)]
    P = direct(adouci(C, [.05, .05, .06, .12, .12, .08, .1, .1, .05, .05, .2, .2, .08, .3, .1])); B = [(max(u, float(np.interp(w, [-7.04, -3.7, -1.7, .3, 2.3, 4.3, 6.3], [-.60, -1.17, -1.42, -1.44, -1.44, -1.40, -1.35])) + .25 * (u - U_PAL0)), w) for u, w in P]
    N = [(.10, rentre(B, .02)), (.12, B), (.26, P), (.285, rentre(P, .025))]; R = _tri([N[0][1]], .10, False, NOIR, 1000) + _tri([N[3][1]], .285, True, CAOUT, 0)      # le fond des sillons est du caoutchouc
    return propre(R + manteau([(C_, z) for z, C_ in N], NOIR, 2000)).T(PL)


def tapis_palier():
    n = 10; u0 = -1.28
    def tr(i):
        u = u0 + i * PAS; w0, w1 = -6.86 if i else -4.15, (6.86 if u > -.62 else 5.55 + (u + 1.62) * .75); q = [(w0, w1)]
        if u - .19 < ENC[2]: q = [(w0, ENC[0] - .08), ((ENC2[1] + .08 if u - .19 < ENC2[2] else ENC[1] + .08), w1)]
        return q
    return cotes_tapis(u0, n, 0, 0, .283, saute=tr)


def plaquettes():
    """deux plaquettes noires vissees cote a cote sur le seuil, au bord du palier [P] TBM 910 et N2PD."""
    R = Piece()
    for w in (1.56, 2.36):      # posees sur la tole inclinee, au droit de l'echancrure du palier
        q = K.E0 @ PL @ np.array([-1.62, w, 0, 1.0]); E_, t_, n_, l_ = MPC.seuil(q[2]); p = E_[0] + (E_[0][0] - q[0]) / -t_[0][0] * t_[0]; M = np.linalg.inv(K.E0) @ repere((*p, q[2]), (*n_[0], 0), (*-t_[0], 0)); R = R + dalle(rect(.92, .72, .07), 0, .55, .04, 0, [], NOIR).T(M) + tete(.27, .06, "croix", LAITON, 14).T(M @ tra(.08, 0, .535))
    return R


D_GRAIN = .7                                                     # toutes les garnitures grenees de la planche T ont la meme finesse
TAB = [(3.36, .270), (3.62, .315), (3.86, .235), (4.02, .08), (4.10, -.12), (4.20, -.62), (4.23, -.74), (4.33, -.92), (4.60, -2.55), (4.60, -2.88), (4.47, -3.05), (4.28, -3.05), (4.12, -2.88), (3.72, -.50), (3.36, .08)]


def tablier():
    """Face avant garnie du palier : le caoutchouc du tapis retombe sur l'arete, puis la garniture cousue [M] N2PD."""
    p = loft([[(3.98 + (u - 3.98) * k, v if k == 1 else -.9 + (v + .9) * .985, f) for u, v in TAB] for f, k in ((-6.97, .90), (-6.90, 1), (6.90, 1), (6.97, .90))], GARNI)
    p.m = ["antiderapant" if len(f) == 4 and np.mean([p.v[i][1] for i in f]) > -.66 and np.mean([p.v[i][0] for i in f]) > 3.6 else m for f, m in zip(p.f, p.m)]; return lisse(p, 50)


def arete():
    """jonc poli sur la face avant du palier : il descend de 0,18 vers l'arriere [M] N2PD."""
    return loft([[(4.10 + .165 * -(v + .12) / 1.0 * 1.2 + x, v + y, f) for x, y in ((-.05, .062), (.018, .058), (.045, .02), (.048, -.025), (.026, -.062), (-.045, -.062))] for f, v in ((-6.98, -.42), (6.98, -.24))])


def couture():
    """couture sellier : un rang de points sombres de part et d'autre du pli de la garniture [M] N2PD."""
    R = Piece()
    for a, b, t in (((4.10, -.12), (4.20, -.62), .86), ((4.33, -.92), (4.60, -2.55), .075)):
        a, b = np.array(a), np.array(b); q = a + t * (b - a); n = np.array([a[1] - b[1], b[0] - a[0]]); n /= np.linalg.norm(n); R = R + RB.ruban([(*q, f) for f in (-6.84, 6.84)], (*n, 0), FIL_GARNI, largeur=.17, leve=.004)
    R.sens = True; return R


# ------------------------------------------------------------------ contremarche
D_CTR = np.array([.857, .515]); O_CTR = np.array([11.87, -15.12]) + .10 * D_CTR + .06 * np.array([.515, -.857])
M_CTR = repere((*O_CTR, 0), (*D_CTR, 0), (0, 0, -1))              # X = w, Y = le long de la tole vers le haut, Z = vers l'exterieur


PLW = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])      # plan (X, Z) d'un bord plie : le contour (x, z) est extrude le long de Y


def contremarche():
    """tole noire a trois grands trous a bord tombe [M] N2PD, N960DH, F-HAHF."""
    h = 4.02; y0 = 2.13; w = 7.37
    p = dalle(rect(2 * w, h, .12, 0, h / 2), -.07, 0, .012, .012, [(rond(x, y0, 1.40, 40, .02 + .03 * i), None, 0, None) for i, x in enumerate((-4.19, 0.0, 4.05))] + [(rond(x, y, .085, 8, .2 + .1 * i), None, 0, None) for i, (x, y) in enumerate(((-2.08, 3.69), (1.75, .68), (-7.11, .91), (6.99, 3.50), (6.62, 3.51)))], NOIR)
    bord = revolution([(-.066, 1.41), (-.20, 1.36), (-.20, 1.325), (-.045, 1.332), (.004, 1.365), (.016, 1.41), (.006, 1.462), (-.008, 1.475)][::-1], 40, NOIR, ferme=False, seuil=75)
    for x in (-4.19, 0.0, 4.05): p = p + bord.T(tra(x, y0, 0))
    for a, b, z0 in ((.0, .06, -.48), (h - .06, h, -.40)): p = p + dalle([(-w + .05, -.02), (w - .05, -.02), (w - .05, z0), (-w + .05, z0)], a + .004, b - .004, .015, .015, [], NOIR).T(PLW)
    for s in (1, -1): p = p + dalle([(s * (w + .02), 0), (s * (w - .09), 0), (s * (w - .09), -.52), (s * (w + .02), -.52)], .35, h - .35, .02, .02, [], NOIR).T(PLW)      # cornieres de fixation contre les ames
    return p


def butees():
    """butees de caoutchouc clair et rivets de la contremarche."""
    q = revolution([(-.02, 0), (-.02, .265), (.10, .265), (.17, .20), (.17, 0)], 18, "caoutchouc_noir", seuil=30); R = q.T(tra(-6.88, .50, 0)) + q.T(tra(6.88, .50, 0)); r = tete(.15, .035, "rien", VIS, 10)
    for x, y in ((-1.70, 1.12), (3.0, .62)): R = R + r.T(tra(x, y, -.01))
    return R


# ------------------------------------------------------------------ marches : MI = marche du milieu, BA = marche basse
JZ = (6.21, 6.475)                                               # joues des marches : faces interieure et exterieure


def marche(nom, u0, u1, v, nez_bas, joue, n, u_tapis, garni, joue_av=None, plus=None, recul=0.0):
    """Tole, joues, tapis, nez poli a quatre vis, baguette, dessous garni. nez : face avant de (u1, v) a nez_bas ; garni : epaisseurs du dessous (avant, arriere) ; joue_av : joue du cote avant si elle differe ; plus : pieces ajoutees ; recul : longueur du dessous garni derriere la tole."""
    b = np.asarray(nez_bas, float); t = b - (u1, v); h = np.linalg.norm(t); t /= h; g = 6.23; corps = [(u0, v - .125), (u1 - .02, v - .125), (b[0] - .03, b[1] + .10), (b[0] - .22, b[1] + .05), (u0 + .35, v - .56), (u0, v - .46)]
    tole_ = loft([[(p, q, f) for p, q in corps] for f in (-g, g)], NOIR); tole_.m = [CAOUT if len(f) == 4 and all(abs(tole_.v[i][1] - v + .125) < 1e-6 for i in f) else m_ for f, m_ in zip(tole_.f, tole_.m)]      # dessus : le fond des sillons du tapis
    met(tole_ + gauche_droite(lambda s: dalle(joue_av if joue_av and s > 0 else joue, *JZ, .035, .02, [], NOIR)) + (plus or Piece()), "ESC_%s" % nom, "ESC_" + nom, LIB[nom][0], "[M] [P]", ECL[nom])
    met(cotes_tapis(u_tapis, n, -6.10, 6.10, v - .100), "ESC_%s_TAPIS" % nom, "ESC_" + nom, LIB[nom][1], "[M] [P]", tuple(np.array(ECL[nom]) * 1.35), densite=1.1)
    # nez : corniere polie roulee, coins du bas arrondis
    k = np.array([t[1], -t[0]]); k = -k if k[0] < 0 else k; e = .06; w = 6.48; rc = .20
    def nez(leve, rentre_):
        bb = b - leve * t; return [(u1 - .26, v - .135), (u1 - .26, v - .045), (u1 - .05 - rentre_, v - .012), (u1 + .03 - rentre_, v - .030), (u1 + .055 - rentre_, v - .075), tuple(bb + (e - rentre_) * k - .13 * t), tuple(bb + (e * .72 - rentre_) * k - .045 * t), tuple(bb + (e * .1 - rentre_) * k), tuple(bb - .20 * k - rentre_ * k), tuple(bb - .20 * k - .05 * t - rentre_ * k), (u1 - .05 - rentre_, v - .135)]
    N = [(-w, rc, .035)] + [(-w + rc * (1 - math.cos(q)), rc * (1 - math.sin(q)), 0) for q in (.35, .8, 1.2, math.pi / 2)]; N += [(-f, l, r) for f, l, r in N[::-1]]
    z = loft([[(p, q, f) for p, q in nez(l, r)] for f, l, r in N]) + loft([[(p, q, f) for p, q in ((u0 - .02, v - .20), (u0 + .10, v - .20), (u0 + .10, v - .055), (u0 + .02, v - .035), (u0 - .02, v - .06))] for f in (-g + .03, g - .03)])
    for s in (1, -1): z = z + loft([[(p, v + q, s * f) for q, f in ((-.13, 6.115), (-.075, 6.12), (-.066, 6.135), (-.066, 6.190), (-.075, 6.205), (-.13, 6.21))[::s]] for p in (u0 + .11, u1 - .27)])      # filet clair au bout des cotes, contre les joues [M] N2PD
    met(lisse(z, 50), "ESC_%s_NEZ" % nom, "ESC_" + nom, LIB[nom][2], "[M] [P]", tuple(np.array(ECL[nom]) + (4, 0, 0)))
    m = (np.array([u1, v]) + b) / 2 + e * k + .02 * t
    met(tetes([((*m, f), (*k, 0), 20 * f) for f in (-5.80, -1.93, 1.93, 5.80)], .37), "ESC_%s_VIS" % nom, "ESC_" + nom, LIB[nom][3], "[M] [P]", tuple(np.array(ECL[nom]) + (8, 0, 0)), atlas="U")
    # dessous garni, en coin : il rattrape le biais de l'escalier, si bien que rangee la garniture est parallele a la paroi de la cabine
    ga, gr = garni; f0, f1 = -g + .02, g - .02; P0 = np.array([u0 + .06 - recul, v - .44]); P1_ = np.array([b[0] - .24, b[1] + .06]); p, (cp, cn) = coussin(P0, P1_, f0, f1, gr, ga, TIRETTE if nom == "MARCHE_BAS" else None)
    met(p, "ESC_%s_DESSOUS" % nom, "ESC_" + nom, LIB[nom][4], "[M] bord roulé ; [E] gorge piquée", tuple(np.array(ECL[nom]) + (0, -5, 0)), detail="CUIR", densite=D_CUIR, ouvert=1)
    r = Piece()
    for c_ in cp: r = r + RB.ruban(c_, cn, FIL_GARNI, largeur=.20, leve=.006, ferme=True)
    r.sens = True; met(r, "ESC_%s_DESSOUS_COUTURE" % nom, "ESC_" + nom, "Double piqûre du dessous garni, de part et d'autre de la gorge", "[E]", tuple(np.array(ECL[nom]) + (0, -6, 0)), atlas="U", ouvert=1)


D_CUIR = .5                                                      # similicuir : meme finesse que les housses et l'issue (un seul carreau de grain par planche)
TIRETTE = (2.30, 4.35)                                           # place de la tirette : distance au bord arriere du dessous garni, station f [M] cab960_porte


def coussin(P0, P1_, f0, f1, gr, ga, trou=None):
    """dessous garni d'une marche : bord roule, marge plate, gorge piquee, milieu a peine rembourre ; ouvert au droit de la tirette. Rend la piece, puis les deux lignes de couture et leur normale."""
    l = float(np.linalg.norm(P1_ - P0)); d = (P1_ - P0) / l; n_ = np.array([d[1], -d[0]]); w = f1 - f0; ep = lambda f: gr + (ga - gr) * (np.asarray(f) - f0) / w

    def pt(q, h): q = np.asarray(q, float); e = ep(q[:, 1]) + h; return np.c_[P0 + q[:, :1] * d + e[:, None] * n_, q[:, 1]]

    def tour_(o, r0=.24):
        r = max(r0 - o, .10); x0, x1, y0, y1 = o, l - o, f0 + o, f1 - o; Q = []
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)): Q += [(cx + r * math.cos(math.radians(a0 + t)), cy + r * math.sin(math.radians(a0 + t))) for t in (0, 30, 60, 90)]
        return np.array(Q)
    prof = [(0, None), (0, -.105), (.018, -.050), (.055, -.014), (.115, 0), (.66, 0), (.705, -.010), (.735, -.050), (.765, -.010), (.81, .006), (1.05, .022)]; V, U = [], []
    for o, h in prof:
        q = tour_(o); z = -ep(q[:, 1]) + .01 if h is None else np.full(len(q), h); V.append(pt(q, z)); k = tour_(0) - tour_(.05); k = k / np.linalg.norm(k, axis=1)[:, None]; U.append(q + k * np.maximum(-z - .03, 0)[:, None] * (o < .05))
    n = len(V[0]); Fa, Uv = [], []
    for a in range(len(V) - 1):
        for i in range(n): c = [(a, i), (a, (i + 1) % n), (a + 1, (i + 1) % n), (a + 1, i)]; Fa.append(tuple(x * n + y for x, y in c)); Uv.append([tuple(U[x][y]) for x, y in c])
    P = np.concatenate(V); S = np.r_[n_, 0.0]; m = len(prof) - 2; q = P[[m * n, m * n + 1, (m + 1) * n + 1]]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ S < 0: Fa = [f[::-1] for f in Fa]; Uv = [u[::-1] for u in Uv]
    k = list(range(n)); q = P[k]; k = k[::-1] if np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0) @ S > 0 else k; Fa.append(tuple(k)); Uv.append([(60.0 + .25 * U[0][i][0], .25 * U[0][i][1]) for i in k])      # dessus ferme : au bord arriere de la marche du bas, l'oeil passe derriere le tapis et tombait sur l'envers du coussin
    R = Piece().ajoute(P, Fa, Uv, GARNI); dedans_ = [[tuple(x) for x in tour_(prof[-1][0])]]
    if trou: dedans_.append(rect(1.96, 1.20, .30, *trou))
    pl = np.array([x for b_ in dedans_ for x in b_]); W = pt(pl, prof[-1][1]); Fa, Uv = [], []
    for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in b_] for b_ in dedans_]):
        a, b_, c = W[list(t)]; k = np.cross(b_ - a, c - a)
        if np.linalg.norm(k) < 1e-9: continue
        t = tuple(t) if k @ S > 0 else tuple(t)[::-1]; Fa.append(t); Uv.append([tuple(pl[x]) for x in t])
    R = propre(R + Piece().ajoute(W, Fa, Uv, GARNI)); R.sens = True; R.angle = 60.0; T_ = [pt(tour_(o), h) for o, h in ((.52, 0), (.95, .016))]; return R, (T_, tuple(S))


LIB = {"MARCHE_MI": ("Marche intermédiaire : tôle noire, ses deux joues et leurs oreilles d'articulation", "Tapis à côtes de la marche intermédiaire", "Nez poli de la marche intermédiaire et baguette du bord arrière", "Quatre vis du nez de la marche intermédiaire", "Dessous garni de la marche intermédiaire, tourné vers la cabine quand l'escalier est relevé"),
       "MARCHE_BAS": ("Marche basse : tôle noire et ses deux bras courbes, articulés au bas des limons", "Tapis à côtes de la marche basse", "Nez poli de la marche basse et baguette du bord arrière", "Quatre vis du nez de la marche basse", "Dessous garni de la marche basse, en coin, tourné vers la cabine quand l'escalier est relevé")}
ECL = {"MARCHE_MI": (-6, 0, 0), "MARCHE_BAS": (-12, 2, 0)}


def marches():
    """bord haut des joues releve sur N2PD : il depasse le tapis de 0,45 devant et 0,75 pres de l'axe."""
    coin_ = lambda C, R: adouci(C, R, 18)[1:-1]      # coins ronds : le premier et le dernier point ne servent qu'a la direction
    jm = coin_([(12.0, -9.70), (13.20, -9.73), (13.25, -8.46), (11.76, -8.43), (9.83, -8.28), (8.10, -8.12)], [0, .16, .24, 2.5, 2.5, 0]) + [(8.10, -8.12)] + arc(P1, .56, 52, 205) + coin_([(6.36, -9.0), (6.42, -9.50), (12.0, -9.70)], [0, .26, 0])
    marche("MARCHE_MI", 5.95, 13.24, -8.90, (13.28, -9.76), jm, 14, 6.55, (.42, .16))
    dessus = coin_([(22.66, -19.0), (22.60, -18.43), (18.5, -18.33), (16.2, -18.17), (15.46, -17.85), (14.86, -17.35), (14.38, -16.98)], [0, .24, 3.0, 2.2, 1.6, 1.6, 0]) + [(14.38, -16.98)] + arc(P2, .50, 50, 188) + [(13.12, -17.75), (13.22, -18.60)]
    jb = dessus + coin_([(13.22, -18.60), (13.37, -19.87), (16.9, -19.72), (22.68, -19.49), (22.66, -19.0)], [0, .22, 4.0, .16, 0])
    ja = dessus + coin_([(13.22, -18.60), (13.34, -20.62), (22.64, -20.82), (22.60, -18.43)], [0, .22, .18, 0])      # du cote avant, la joue descend jusqu'au nu du dessous garni [P] F-HAHF, N960DH
    coin = dalle([(20.55, -19.54), (22.665, -19.54), (22.665, -20.68), (22.50, -20.85), (20.55, -20.81)], 6.470, 6.515, .015, .01, [], "plaque_alu") + dalle([(22.625, -19.56), (22.675, -19.56), (22.675, -20.66), (22.625, -20.66)], 5.95, 6.515, .012, .01, [], "plaque_alu")      # corniere claire a l'angle avant [P] N960DH
    marche("MARCHE_BAS", 13.92, 22.60, -18.80, (22.80, -19.49), jb, 17, 14.45, (1.36, .30), ja, coin, .60)
    met(tirette(), "ESC_TIRETTE", "ESC_MARCHE_BAS", "Tirette encastrée dans le dessous garni : cadre chromé, cuvette sombre, palette à charnière et patte de verrou", "[M] place et cadre, cab960_porte ; [E] mécanisme", (-10, -8, 6), densite=1.2)


def G_rotx(a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[1.0, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]])


def tirette():
    """tirette chromee encastree dans le dessous de la marche basse, du cote avant et pres du bord qui est en haut quand l'escalier est releve [P] TBM 910."""
    q = dalle(rect(2.16, 1.40, .38), .010, .075, .030, 0, [(rect(1.74, .98, .24), None, .030, None)], "chrome", pans=2) + dalle(rect(1.90, 1.14, .30), -.66, .030, 0, 0, [(rect(1.74, .98, .24), -.58, 0, "noir_mat", .10)], "noir_satin")      # cadre chrome a levre ronde, cuvette sombre
    pal = dalle(rect(1.40, .70, .16, 0, -.36), -.035, .035, .025, .025, [], "chrome", pans=2) + dalle(rect(1.30, .13, .05, 0, -.655), -.12, .02, .02, .04, [], "chrome"); q = q + pal.T(tra(0, .40, -.10) @ G_rotx(24)) + tige(-.86, .86, .055, 10, "acier_nu", .01).T(repere((0, .40, -.10), (1, 0, 0), (0, 1, 0)))      # palette basculante, son bec replie et son axe
    q = q + dalle([(-.16, -.50), (.16, -.50), (.12, -.30), (-.12, -.30)], -.46, -.36, .02, .02, [], "acier_nu")                                                      # patte de verrou, au fond
    ga, gr = 1.36, .30; s_, f = TIRETTE; e_ = gr + (ga - gr) * (f + 6.21) / 12.42 + .022; P0, P1_ = np.array([13.92 + .06 - .60, -18.80 - .44]), np.array([22.56, -19.43]); d = (P1_ - P0) / np.linalg.norm(P1_ - P0); n_ = np.array([d[1], -d[0]]); o = P0 + s_ * d + n_ * e_      # pres du bord arriere de la marche basse, qui est en haut quand l'escalier est releve [P] TBM 910
    pente = np.array([*(n_ * (ga - gr) / 12.42), 1.0]); pente /= np.linalg.norm(pente); z = np.cross(pente, (*d, 0)); z = z if z @ (*n_, 0) > 0 else -z; return q.T(repere((*o, f), z, (*d, 0)))


def barres():
    """Barres polies qui relient les nez des deux marches [M] N2PD : partie haute plus mince a une rainure, petite poche, cran, partie basse plus epaisse a deux rainures."""
    d = (B2 - B1) / np.linalg.norm(B2 - B1); l = float(np.linalg.norm(B2 - B1)); M = repere((*B1, 0), (0, 0, 1), (*d, 0)); a, b, z0, zh, zb = .225, .285, 6.60, 6.90, 7.055
    R = lambda x0, x1, y, h, r=.9: adouci([(x0, y - h), (x1, y - h), (x1, y + h), (x0, y + h)], h * r)
    haut = arc((0, 0), .29, 50, 310, 14) + [(.34, -a), (6.40, -a), (6.40, a), (.34, a)]; bas = arc((l, 0), .29, -72, 72, 8) + [(l - .30, b), (6.44, b), (6.20, a + .01), (6.02, a - .03), (6.02, -a + .03), (6.20, -a - .01), (6.44, -b), (l - .30, -b)]
    p = dalle(haut, z0, zh, .03, .025, [(R(.62, 4.95, 0, .105), zh - .15, .012, None), (R(5.25, 5.90, 0, .095, .7), zh - .12, .012, None)]) + dalle(bas, z0 + .001, zb, .045, .026, [(R(6.70, 10.86, .115, .062), zb - .13, .010, None), (R(6.70, 10.86, -.115, .062), zb - .13, .010, None)])
    return gauche_droite(lambda s: p.T(M))


def axes_barres():
    q = tete(.46, .05, "six", LAITON, 16); return gauche_droite(lambda s: somme([q.T(tra(*p, z - .02)) + tige(6.455, 6.62, .16, 12, "acier_nu", .02).T(tra(*p, 0)) for p, z in ((B1, 6.90), (B2, 7.055))]))


# ------------------------------------------------------------------ verrou et poignee du limon avant, charnieres sur le seuil
def verrou():
    """Patte polie et goupille noire moletee a capuchon bleu, sur le col du limon avant ; patte sur laquelle on appuie (figure 7.3.12) [P] N2PD."""
    u, v = 2.50, .74; z = ZE; p = dalle(adouci([(2.20, .28), (2.84, .15), (2.78, .92), (2.30, .98)], [.06, .06, .12, .12]), z - .16, z + .01, .02, .02)
    p = p + revolution([(z - .34, 0), (z - .34, .08), (z - .02, .08), (z - .02, .135), (z + .05, .15), (z + .22, .15), (z + .25, .13), (z + .34, .13), (z + .36, .10), (z + .36, 0)], 16, NOIR, seuil=30).T(tra(u, v, 0))
    p = p + revolution([(z + .35, 0), (z + .35, .115), (z + .46, .115), (z + .50, .08), (z + .50, 0)], 16, "silicone_bleu", seuil=40).T(tra(u, v, 0))
    p = p + revolution([(z - .02, 0), (z - .02, .19), (z + .04, .215), (z + .15, .215), (z + .19, .18), (z + .19, 0)], 16, "caoutchouc_noir", seuil=40).T(tra(u - .02, v - .30, 0))
    return p + dalle(adouci([(1.42, .54), (1.92, .44), (1.86, .90), (1.54, .97)], .06), 7.55, 7.68, .02, .02)


def cable_verrou():
    return balaye(souple([(2.50, .85, 8.36), (2.34, 1.08, 8.33), (2.02, 1.18, 8.20), (1.70, 1.10, 8.02), (1.55, .92, 7.86), (1.56, .78, 7.70)], .22), .030, 7, "gaine_noire")


def poignee():
    """Poignee escamotable (figure 7.3.12, detail 2) : etrier poli en U, encastre au ras de la semelle du limon avant, du dessus du col jusqu'au premier coude [M] N2PD."""
    i0 = int(np.argmin(np.abs(BORD_AV[:, 0] - 3.05) + 9 * (BORD_AV[:, 1] < .12))); iK = len(BORD_AV) - 3; K0, K1 = BORD_AV[iK - 1], BORD_AV[iK]; Kp = K1 - .16 * (K1 - K0) / np.linalg.norm(K1 - K0); B = np.vstack([BORD_AV[i0] + .06 * (BORD_AV[i0 + 1] - BORD_AV[i0]) / np.linalg.norm(BORD_AV[i0 + 1] - BORD_AV[i0]), BORD_AV[i0 + 1:iK], Kp])
    e = np.diff(B, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1); m = np.concatenate([n[:1], n[1:] + n[:-1], n[-1:]]); m /= np.linalg.norm(m, axis=1)[:, None]; m /= np.concatenate([[1], (m[1:-1] * n[1:]).sum(1), [1]])[:, None]; m = m if m[0, 1] > 0 else -m
    U = [(ZI, -.30), (ZI + .055, -.30), (ZI + .055, -.060), (ZE - .045, -.060), (ZE - .045, -.13), (ZE + .012, -.13), (ZE + .012, -.025), (ZE - .015, .006), (ZI + .028, .006), (ZI, -.025)]
    return loft([[(*(q + y * k), z) for z, y in U] for q, k in zip(B, m)])


def charnieres():
    """Charnieres sur la tole de seuil : embase a coins arrondis et deux vis, gousset triangulaire (figure 7.3.12), axe ; a l'arriere entretoises noires, disque et goupille fendue [P] N2PD."""
    noir, poli = Piece(), Piece(); vis = []
    for s in (1, -1):
        A = K.AXE[0] if s > 0 else K.AXE[1]; E_, t_, n_, l_ = MPC.seuil(A[2]); n_ = np.r_[n_[0], 0]; h = float((A - np.r_[E_[0], A[2]]) @ n_); M = np.eye(4); ax = (K.AXE[0] - K.AXE[1]) * (1, 0, 1); ax /= np.linalg.norm(ax); n_ -= (n_ @ ax) * ax; n_ /= np.linalg.norm(n_); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(n_, ax), n_, ax, A; Z = np.diag([1, 1, s, 1.0])      # X vers l'exterieur le long de la tole inclinee, Y normale a la tole, Z vers l'avant (s = 1) ou vers l'arriere, a partir du tourillon (|f| = 7,75)
        noir = noir + dalle([(-1.05, -h + .10), (.44, -h + .10), (.44, -.05)] + arc((0, 0), .42, -7, 128, 9) + [(-.62, .02)], .40, .56, .03, .03, [], NOIR).T(M @ Z)                                    # gousset
        noir = noir + dalle(rect(1.86, 1.62, .20, -.52, .12), 0, .125, .035, 0, [], NOIR).T(M @ Z @ tra(0, -h, 0) @ PLW)                                      # embase
        axe = tube(.32, .92 if s < 0 else .70, .14, .27, 18, "bronze", .02) + tige(-.62, 1.02 if s < 0 else .78, .145, 14, "acier_nu", .02)
        if s < 0: axe = axe + dalle(rond(0, 0, .52, 28), .93, 1.03, .025, .025, [], "acier_usine") + tube(.57, .74, .27, .44, 20, "caoutchouc_noir", .03) + tube(.75, .92, .26, .38, 18, "caoutchouc_noir", .03)
        else: axe = axe + ecrou(.42, .20, VIS, .10).T(tra(0, 0, .70))
        poli = poli + axe.T(M @ Z)
        if s < 0: poli = poli + (balaye(np.array([(.03, .02, .835), (.05, -.45, .835), (.10, -.72, .82)]), .022, 6, VIS) + balaye(np.array([(-.03, .02, .835), (-.02, -.45, .845), (-.06, -.66, .86)]), .022, 6, VIS)).T(M @ Z)      # goupille fendue
        for x_, z_ in ((-1.24, -.42), (-1.24, .66), (.18, .74)): vis.append((F.applique(M @ Z, (x_, -h + .125, z_)), tuple(n_), 40 * x_ + 70 * z_))
    return noir, poli, tetes(vis, .30, "vis_doree")


def escalier():
    met(limon_avant(), "ESC_LIMON_AV", E_, "Limon avant en alliage usiné et poli : semelle, âme et poches", "[M] [P]", (0, 0, 9), densite=1.2)
    met(limon_arriere().T(MIR), "ESC_LIMON_AR", E_, "Limon arrière en alliage usiné et poli, avec sa nervure en X", "[M] [P]", (0, 0, -9), densite=1.2)
    met(galet().T(MIR), "ESC_GALET", E_, "Galet blanc du limon arrière, qui guide l'escalier dans l'encadrement", "[M] [P]", (0, 2, -13), densite=1.2)
    met(pied_arriere().T(MIR), "ESC_PIED_AR", E_, "Pied du limon arrière, qui porte l'axe de la marche basse", "[M] [P]", (0, 0, -6))
    met(vis_limons(), "ESC_LIMONS_VIS", E_, "Boulons des limons", "[M] [P]", (0, 0, 0), niv=1, densite=1.2); met(petites_vis(), "ESC_LIMONS_VIS_FRAISEES", E_, "Vis fraisées des limons, affleurantes", "[M] [P]", (0, 0, 0), atlas="U")
    met(axes_marches() + axes_marches_ar(), "ESC_AXES", E_, "Axes des deux marches, avec leurs bagues de bronze", "[P]", (0, 0, 0), densite=1.2)
    met(palier(), "ESC_PALIER", E_, "Tôle du palier, échancrée autour de la gâche de la porte", "[M] [P]", (-3, 5, 0)); met(tapis_palier(), "ESC_PALIER_TAPIS", E_, "Tapis à côtes du palier", "[M] [P]", (-4, 8, 0), densite=1.1)
    met(tablier(), "ESC_TABLIER", E_, "Face avant garnie du palier", "[M] [P]", (3, 3, 0), detail="CUIR", densite=D_CUIR); met(couture(), "ESC_TABLIER_COUTURE", E_, "Deux rangs de couture de la garniture du palier", "[M]", (3.4, 3, 0), atlas="U"); met(arete(), "ESC_PALIER_ARETE", E_, "Arête polie du palier", "[M] [P]", (5, 4, 0))
    met(contremarche(), "ESC_CONTREMARCHE", E_, "Contremarche en tôle noire à trois trous", "[M] [P]", (-6, -3, 0), M_CTR); met(butees(), "ESC_BUTEES", E_, "Butées de caoutchouc et rivets de la contremarche", "[M] [P]", (-3, -2, 0), M_CTR, densite=1.2)
    marches()
    met(barres(), "ESC_BARRES", "ESC_BARRES", "Barres polies qui relient les deux marches et les font basculer ensemble", "[M] [P]", (-3, 0, 0), densite=1.2); met(axes_barres(), "ESC_BARRES_AXES", "ESC_BARRES", "Axes de laiton à six pans creux des barres", "[M] [P]", (-3, 0, 0), niv=1, densite=1.4)
    met(verrou(), "ESC_VERROU", E_, "Verrou du limon avant : patte sur laquelle on appuie et goupille à capuchon bleu", "[O] [P]", (0, 4, 6), densite=1.3); met(cable_verrou(), "ESC_VERROU_CABLE", E_, "Câble de la goupille de verrouillage", "[P]", (0, 6, 6), niv=1)
    met(poignee(), "ESC_POIGNEE", E_, "Poignée escamotable du limon avant, qui sert à relever l'escalier", "[O] [P]", (-4, 2, 4), densite=1.2)
    met(plaquettes(), "ESC_PLAQUETTES", "FUSELAGE", "Deux plaquettes noires vissées sur le seuil, au bord du palier", "[P]", (-3, -4, 0), K.E0, densite=1.2)
    n, p, v = charnieres(); met(v, "ESC_PALIERS_VIS", "FUSELAGE", "Vis de laiton des paliers de la charnière", "[P]", (0, -7, 0), atlas="U"); met(n, "ESC_PALIERS", "FUSELAGE", "Paliers de la charnière de l'escalier, vissés sur le seuil", "[O] [P]", (0, -5, 0), densite=1.2); met(p, "ESC_PALIERS_AXES", "FUSELAGE", "Axes, bagues et vis de la charnière de l'escalier", "[P]", (0, -7, 0), densite=1.3)


# ================================================================== 2. main courante
R_ = "RAMPE"; TT = (K.R_BOUT - K.R_RAC) / np.linalg.norm(K.R_BOUT - K.R_RAC); LT = float(np.linalg.norm(K.R_BOUT - K.R_RAC)); XS = float((K.R_S - K.R_RAC) @ TT); RT = .492      # direction du tube, longueur jusqu'au centre de la boule, vis de la biellette ; rayon : 25 mm
PLAN = K.R_T                                                     # (s, y, z) -> H : plan lace de la rampe, z vers l'arriere, donc vers celui qui regarde
PLANF = np.diag([1.0, 1.0, -1.0, 1.0]); PLANF[2, 3] = K.A_F; zf = lambda a: K.A_F - a      # pieces fixes, contre le montant avant : (x, y, zf(a)) -> H
ZB = dict(arriere=(-.070, .030), biellette=(-.222, -.078), avant=(-.335, -.240))             # epaisseurs de la genouillere : joue arriere, biellette, joue avant


def axe2(o, d):
    """repere du plan de la rampe : origine o, X le long de d, Y a gauche, Z vers l'arriere."""
    d = np.asarray(d, float) / np.linalg.norm(d); M = np.eye(4); M[:2, 0] = d; M[:2, 1] = (-d[1], d[0]); M[:2, 3] = o; return PLAN @ M


def tube_rampe():
    """Tube poli de 25 mm : rainure du dessous, ou plonge puis se couche la biellette ; gorge, et embout en boule [M] F-HAHF, N960DH, N2PD."""
    n = 32; za, zb = -.244, -.048; t = np.linspace(math.asin(zb / RT), math.asin(za / RT) + 2 * math.pi, n - 1); rond_ = [(RT * math.sin(x), -RT * math.cos(x)) for x in t]; m = [za + (zb - za) / 3, zb - (zb - za) / 3]
    plein = rond_ + [(z, -math.sqrt(RT * RT - z * z)) for z in m]; fendu = rond_ + [(za, .315), (zb, .315)]      # sections (z, y) ; la rainure est ouverte vers le bas
    S = lambda x, q, k=1.0: [(x, y * k, z * k) for z, y in q]; x0, x1 = 1.04, XS + .43
    p = loft([S(0, plein, .96), S(.018, plein), S(x0, plein), S(x0, fendu), S(x1, fendu), S(x1, plein), S(LT - .115, plein), S(LT - .10, plein, .97), S(LT - .10, plein, .90)])
    e = revolution([(LT - .11, 0), (LT - .11, .452), (LT - .085, .452), (LT - .085, .492), (LT - .070, .503), (LT, .503)] + [(LT + .503 * math.sin(a), .503 * math.cos(a)) for a in np.radians((15, 30, 45, 60, 75))] + [(LT + .503, 0)], 32, POLI, seuil=40)
    return p + e.T(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))


def vis_tube():
    """vis a fente de la biellette, affleurante, et son ecrou ; quatre petites vis de la racine, a 90 deg (deux visibles sur N2PD, une sur N330KT) ; vis de l'embout."""
    p = tete(.47, .13, "fente", "acier_usine", 24, .05, bombe=.25).T(tra(XS, 0, .378) @ rot("Z", 50)) + tige(-.39, .39, .115, 12, "acier_nu").T(tra(XS, 0, 0)) + tete(.42, .12, "six", VIS, 18).T(tra(XS, 0, -.385) @ rot("X", 180))
    return p


def vis_tube_affleurantes():
    r = [(tra(.53, 0, 0) @ rot("X", -a), .19) for a in (0, 90, 180, 270)] + [(tra(LT - .34, 0, 0) @ rot("X", 25), .13)]; p = somme([tetes([(F.applique(M, (0, 0, RT + .002)), M[:3, 2])], d) for M, d in r]); p.sens = True; return p


def col_rampe():
    """Bras noir en col de cygne : une barre ronde du diametre du tube, cintree, a deux meplats qui naissent pres du tube ; elle finit en oeil arrondi perce autour du pivot [M] N2PD, N330KT."""
    A, d = K.R_RAC, -TT; o = np.array([math.cos(math.radians(13)), math.sin(math.radians(13))]); Pm = K.R_P + .035 * np.array([-o[1], o[0]]); c0 = Pm + .60 * o      # l'oeil est un peu plus epais au-dessus du pivot
    C = np.vstack([[A - .30 * d, A + .0 * d, A + .30 * d], [(24.95, 9.150), (24.50, 9.320), (24.10, 9.395), (23.70, 9.405)], [c0]]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    u = np.r_[t[0], t[1] - .012, t[1] + .10, t[1] + np.array([.25, .42, .60, .80, 1.02, 1.26, 1.50]), np.linspace(t[1] + 1.50, t[-1], 5)[1:]]; f = _spline(t, C, u); e = np.gradient(f, axis=0); e[0] = e[1] = e[2] = d; e[-1] = -o; e /= np.linalg.norm(e, axis=1)[:, None]
    n = 7; S = []; w = lambda q: min(max((q - t[1] - .12) / 1.20, 0), 1)
    for c, x, l in zip(f, e, u):
        r = .455 if l < t[1] - .1 else .474 if l < t[1] else .486 + .029 * w(l); h = (1 - w(l)) ** 1.8; zr, za = .160 + (.985 * r - .160) * h, .360 + (.985 * r - .360) * h; a, b = math.asin(zr / r), math.asin(za / r); T_ = np.linspace(a, -b, n + 1); S.append((c, x, [(r * math.cos(q), r * math.sin(q)) for q in T_]))
    N = lambda x: np.array([-x[1], x[0]]); p = loft([[(*(c + N(x) * y), z) for y, z in q] + [(*(c - N(x) * y), z) for y, z in q[::-1]] for c, x, q in S], NOIR); c, x, q = S[-1]
    g = [any(abs((np.asarray(p.v[i])[:2] - c) @ x) > 1e-6 for i in k) for k in p.f]; p.f, p.uv, p.m = ([v for v, k in zip(w_, g) if k] for w_ in (p.f, p.uv, p.m))      # le dernier bout reste ouvert : l'oeil s'y soude
    a0 = math.degrees(math.atan2(o[1], o[0])); G = [(z, [tuple(c + N(o) * -y)][::-1] + arc(Pm, y, a0 + 270, a0 + 90, 14) + [tuple(c + N(o) * y)]) for y, z in q]
    for (z0, P0), (z1, Q0) in zip(G[:-1], G[1:]): p = p + _mur(P0, Q0, z0, z1, NOIR, 60 + 8 * z1, ferme=False)
    trou = rond(*K.R_P, .328, 24); return p + _tri([direct(G[0][1]), trou], G[0][0], True, NOIR, 80) + _tri([direct(G[-1][1]), trou], G[-1][0], False, NOIR, 90) + _mur(trou[::-1], trou[::-1], G[-1][0], G[0][0], NOIR, 100)


def _spline(t, C, u):
    """spline cubique de Catmull-Rom non uniforme."""
    m = np.gradient(C, t, axis=0); i = np.clip(np.searchsorted(t, u, side="right") - 1, 0, len(t) - 2); h = (t[i + 1] - t[i])[:, None]; s = (u - t[i])[:, None] / h
    return C[i] * (1 + 2 * s) * (1 - s) ** 2 + m[i] * h * s * (1 - s) ** 2 + C[i + 1] * s * s * (3 - 2 * s) + m[i + 1] * h * s * s * (s - 1)


def bagues_rampe():
    """bague de bronze creuse du pivot, dans l'oeil du col."""
    return tube(-.372, .184, .225, .328, 26, LAITON, .02).T(tra(*K.R_P, 0))


def biellette():
    """biellette noire : deux poches peu profondes a bouts ronds qui se font face, petit decrochement du bord bas, renflement du bord haut pres du genou [M] N330KT, N2PD. X va de la vis du tube au genou, Y vers le bas."""
    L_ = K.L_BIEL; z0, z1 = ZB["biellette"]; C = arc((0, 0), .30, 270, 90, 8) + [(.32, .355), (1.46, .355), (1.60, .27), (L_ - .20, .275)] + arc((L_, -.09), .425, 60, -88, 9) + [(4.55, -.522), (4.30, -.510), (4.05, -.478), (3.80, -.428), (3.55, -.372), (3.30, -.330), (3.02, -.31)]
    po = lambda a, b: arc((a, .01), .205, 90, 270, 6) + arc((b, .01), .205, -90, 90, 6)
    p = dalle(C, z0, z1, .018, .018, [(po(.62, 1.21), z1 - .035, 0, None), (po(1.72, 3.98), z1 - .035, 0, None)], NOIR)
    p = p + tete(.24, .012, "rien", "acier_usine", 14, bombe=.6).T(tra(1.41, .01, z0) @ rot("X", 180))      # bouton clair de la face avant, vu sur N960DH ; presque affleurant, puisqu'il entre dans la rainure du tube
    return p + tige(z0 - .006, z1 + .006, .20, 16, "acier_nu", .01).T(tra(L_, 0, 0))


def barre_rampe():
    """Chape noire : joue arriere d'un seul tenant, large du genou au decrochement puis etroite jusqu'au bout carre ; joue avant courte ; ame qui les reunit, ouverte du cote ou la biellette se couche [M] N2PD, N330KT. X va du genou au pivot de la potence, Y vers le bas."""
    L_, k2 = K.L_BAR, float(np.linalg.norm(K.R_K2 - K.R_K)); bout = arc((0, -.01), .385, 90, 240, 9); haut = [(.10, -.50), (.30, -.545), (2.13, -.505), (2.18, -.345)]
    p = dalle(bout[::-1] + [(2.2, .385), (L_ - .55, .385), (L_ + .10, .375), (L_ + .485, .350), (L_ + .50, -.310), (L_ - .13, -.287), (L_ - .46, -.245), (L_ - .66, -.330)] + haut[::-1], *ZB["arriere"], .018, .012, [([(k2 + .34, .035), (L_ - .72, .035), (L_ - .72, .062), (k2 + .34, .062)], ZB["arriere"][1] - .018, 0, None)], NOIR)
    p = p + dalle(bout[::-1] + [(k2, .375)] + arc((k2, 0), .355, 80, -76, 8) + haut[::-1], *ZB["avant"], .012, .018, [], NOIR)
    za, zb = ZB["avant"][1], ZB["arriere"][0]
    p = p + dalle([(k2 + .13, -.30), (k2 + .13, .10), (4.02, .10), (4.16, .355), (L_ - .60, .355), (L_ - .60, -.285)], za, zb, 0, .015, [], NOIR) + dalle(arc((L_, 0), .33, 135, -135, 14) + [(L_ - .62, -.24), (L_ - .62, .24)], -.300, zb, 0, .02, [], NOIR)      # ame, puis bossage du pivot
    return p + tige(za, zb, .125, 12, "acier_nu", 0).T(tra(k2, 0, 0))


def vis_barre():
    """deux tetes a fente, au ton chaud pale, leurs ecrous du cote du nez, bout acier du pivot."""
    k2 = float(np.linalg.norm(K.R_K2 - K.R_K)); v = tete(.44, .085, "fente", "nickel", 20, .045, bombe=.55); e = ecrou(.34, .13, VIS, .05); z1, z0 = ZB["arriere"][1], ZB["avant"][0]; p = v.T(tra(0, 0, z1) @ rot("Z", 35)) + v.T(tra(k2, 0, z1) @ rot("Z", 62))
    return p + e.T(tra(0, 0, z0) @ rot("X", 180)) + e.T(tra(k2, 0, z0) @ rot("X", 180) @ rot("Z", 20)) + dalle(rond(K.L_BAR, 0, .255, 26), z1 - .02, z1 + .020, .015, 0, [], "acier_nu")


def platine_rampe():
    """Sur le montant avant (FUSELAGE) : support du col, platine a cinq vis (une vis et un rivet sont sur la bande noire) et potence qui porte le pivot de la barre [P] N330KT, N2PD. Puis, dans le plan lace, les deux axes fixes et leurs brides de bronze."""
    h = lambda p, z: F.applique(K.R_T, np.r_[p, z])[:2]; I, P = h(K.R_I, -1.02), h(K.R_P, -.96); z = zf; noir = Piece(); vis = Piece()
    noir = noir + dalle([(23.83, 8.17), (24.02, 8.10), (24.60, 8.14), (24.72, 8.28), (24.72, 9.15), (23.50, 9.62)] + arc(P, .50, 78, 262, 10) + [(22.65, 8.61), (22.90, 8.49), (23.25, 8.39), (23.59, 8.30)], z(-196.06), z(-196.29), .04, 0, [], NOIR)      # support du col
    noir = noir + dalle([(24.60, -1.75), (24.54, .20), (24.47, 2.30), (23.87, 2.30), (23.78, 2.26), (23.74, 2.17), (23.72, -.98), (23.69, -1.07), (23.60, -1.14)] + arc(I, .47, 72, 252, 10) + [(22.58, -1.76), (23.41, -2.01), (23.46, -1.80)], z(-196.04), z(-196.20), .025, .025, [], NOIR)      # platine et sa potence, d'une seule tole
    rd = lambda x, y, za, d: tige(z(za), z(za) + .035, d / 2, 16, VIS, .01).T(tra(x, y, 0)); hx = lambda x, y, za, pl, h, fin, a: ecrou(pl, h, fin, .035).T(tra(x, y, z(za)) @ rot("Z", a))
    vis = vis + rd(24.21, 1.90, -196.19, .46) + hx(24.21, 1.90, -196.22, .34, .12, VIS, 12) + rd(24.22, -.11, -196.19, .46) + hx(24.22, -.11, -196.22, .34, .12, VIS, 25)      # platine : deux vis a rondelle
    vis = vis + hx(25.06, -.12, -196.03, .36, .13, VIS, 5) + tete(.21, .055, "six", VIS, 14, bombe=.5).T(tra(24.42, -1.41, z(-196.195))) + tete(.20, .015, "rien", "anodise_noir", 12).T(tra(25.04, -1.03, z(-196.03)))      # sur la bande : vis et rivet ; petite vis du bas
    vis = vis + hx(24.48, 8.46, -196.28, .32, .10, VIS, 8) + rd(23.72, 8.52, -196.28, .42) + hx(23.72, 8.52, -196.31, .32, .10, VIS, 20)      # support du col
    B = lambda p, q: q.T(tra(*p, 0)); axe = B(K.R_P, tige(-.90, -.66, .48, 28, LAITON, .02) + tige(-.67, -.420, .33, 20, LAITON, .01) + tube(-.43, -.10, .135, .215, 18, LAITON, .015) + tige(-.43, -.34, .14, 14, "fond_vis", 0))
    axe = axe + B(K.R_I, tige(-.475, -.345, .47, 28, LAITON, .02) + tige(-1.02, -.465, .30, 20, NOIR, .01) + tige(-.35, -.05, .20, 14, "acier_nu", .01)); return noir, vis, axe


def main_courante():
    MT = axe2(K.R_RAC, TT); MB = axe2(K.R_S, K.R_K - K.R_S); MA = axe2(K.R_K, K.R_I - K.R_K)
    met(tube_rampe(), "RAMPE_TUBE", R_, "Main courante : tube poli et son embout en boule", "[M] [P]", (6, 5, 0), MT); met(vis_tube(), "RAMPE_VIS", R_, "Vis du tube : articulation de la biellette", "[P]", (6, 5, -2), MT, niv=1, densite=1.2); met(vis_tube_affleurantes(), "RAMPE_VIS_FRAISEES", R_, "Petites vis de la racine du tube et de l'embout", "[P]", (6, 5, -2), MT, atlas="U")
    met(col_rampe(), "RAMPE_COL", R_, "Col de cygne noir, qui tourne au sommet du montant avant", "[M] [P]", (2, 4, 0), PLAN); met(bagues_rampe(), "RAMPE_BAGUES", R_, "Bague de bronze du col", "[P]", (2, 4, -3), PLAN, densite=1.2)
    met(biellette(), "RAMPE_BIELLE", "RAMPE_BIELLE", "Biellette de la genouillère, articulée dans la rainure du tube", "[M] [P]", (3, -1, -3), MB); met(barre_rampe(), "RAMPE_BARRE", "RAMPE_BARRE", "Barre en chape de la genouillère, qui tient la main courante sortie", "[M] [P]", (0, -2, -5), MA)
    met(vis_barre(), "RAMPE_BARRE_VIS", "RAMPE_BARRE", "Axes de la genouillère", "[P]", (0, -2, -7), MA, densite=1.2)
    n, v, a = platine_rampe(); met(n, "RAMPE_PLATINE", "FUSELAGE", "Support du col, platine et potence noires, vissés sur le montant avant", "[P]", (-2, 0, 4), PLANF); met(v, "RAMPE_PLATINE_VIS", "FUSELAGE", "Vis du support et de la platine", "[P]", (-2, 0, 2), PLANF, niv=1, densite=1.3)
    met(a, "RAMPE_AXE", "FUSELAGE", "Axes fixes de la main courante et de la barre, avec leurs brides de bronze", "[P]", (-2, 2, 3), PLAN)


# ================================================================== 3. marchepied du pilote
H_, B_ = "MP_HAUT", "MP_BAS"; MH, MB = K.MP_T @ K.MP_HD, K.MP_T @ K.MP_BD      # repere des montants, repere des jambes -> H, deploye
ZM = (1.7775, 2.3325); ZJ = (2.395, 2.895); PV = tuple(K.MP_P)    # montants : faces interieure et exterieure ; jambes ; pivot des jambes
OR_ = "boitier_beige"                                            # or pale des goupilles, ton champagne [M] F-HAHF
AX, AY = K.MP_A                                                  # axe de la bascule, dans le plan du marchepied


def boucle(P, n, ouvert=False):
    """courbe lisse passant par les points P, en n points de meme pas."""
    P = np.asarray(P, float); m = len(P)
    if ouvert: t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return [tuple(q) for q in _spline(t, P, np.linspace(0, t[-1], n))]
    Q = np.vstack([P[-3:], P, P[:4]]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; u = np.linspace(t[3], t[3 + m], 600); C = _spline(t, Q, u); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    return [tuple(q) for q in np.stack([np.interp(np.linspace(0, l[-1], n, endpoint=False), l, C[:, k]) for k in (0, 1)], 1)]


def montant(s):
    """Montant haut en alliage usine : oeil, dos incline jusqu'au bossage du pivot, quatre poches du cote interieur [M] F-HAHF vu de pres ; poches basses [P] TBM 900. Le montant avant monte a cote du nez poli, bout taille en biais ; l'arriere s'arrete dessous [P] 960, TBM 910."""
    b = -10.86 if s > 0 else -10.18; bout = [(.53, b + .74), (-.02, b)] if s > 0 else [(.53, b)]
    dos = boucle([(PV[0] + .519, PV[1] - .02), (1.10, -1.86), (1.00, -2.15), (.83, -2.42), (.67, -2.71), (.565, -3.04), (.53, -3.42)], 9, ouvert=True)
    C = [(-.37, b), (-.37, -5.0)] + arc((0, 0), .37, 180, 58, 9) + [(.35, .01), (.63, -.62), (.765, -.92)] + arc(PV, .52, 60, 8, 4) + dos + [(.53, -7.0)] + bout
    p1 = boucle([(.10, -.335), (-.10, -.375), (-.27, -.52), (-.297, -.90), (-.27, -1.24), (-.13, -1.455), (.14, -1.475), (.275, -1.385), (.385, -1.25), (.545, -1.135), (.645, -.985), (.62, -.80), (.41, -.42), (.27, -.345)], 30)
    p2 = boucle([(-.295, -3.0), (-.295, -1.92), (-.215, -1.67), (-.06, -1.575), (.12, -1.57), (.265, -1.665), (.36, -1.80), (.50, -1.875), (.70, -1.90), (.84, -2.01), (.73, -2.40), (.57, -2.72), (.475, -3.06), (.44, -3.46), (.44, -3.9)], 21, ouvert=True); p2 = p2 + adouci([p2[-1], (.44, -5.36), (-.295, -5.36), p2[0]], [0, .24, .24, 0], 30)[1:-1]
    z0, z1 = -ZM[1], -ZM[0]; f = z1 - .40; bas = -9.86
    p = dalle(C, z0, z1, .03, .05, [(q, f, .022, None, .20) for q in (p1, p2, rect(.735, 2.27, .30, .0725, -6.79, 22.5), rect(.735, -bas - 8.22, .30, .0725, (bas - 8.22) / 2, 22.5))], POLI)
    return p.T(MIR) if s > 0 else p


def axes_mp():
    """Tetes dorees du cote interieur, a l'axe du bout et au pivot des jambes ; axe d'acier epaule qui depasse dehors, ou viennent buter les jambes [M] F-HAHF."""
    def un(s):
        z = ZM[0]; t = revolution([(z + .03, .276), (z - .066, .276), (z - .080, .270), (z - .108, .236), (z - .112, .228), (z - .112, 0)], 28, OR_, ferme=False, seuil=75); g = ZM[1] - .02      # large chanfrein poli, face satinee [M] F-HAHF de tout pres
        a = revolution([(g, 0), (g, .222), (2.60, .222), (2.612, .205), (2.625, .19), (2.875, .19), (2.92, .145), (2.92, 0)], 20, "acier_usine", seuil=30); a.m = [OR_ if np.mean([a.v[i][2] for i in q]) > 2.9 else m for q, m in zip(a.f, a.m)]
        return t + (t + dalle(rond(0, 0, .285, 18), ZM[1] - .015, ZJ[0] + .04, .012, .012, [], "acier_usine")).T(tra(*PV, 0)) + a
    return gauche_droite(un)


def marche_haute():
    """marche noire entre les montants, a plat quand le marchepied est sorti [M] N960DH ; dessus antiderapant."""
    return dalle(rect(.98, .74, .09, .03, -2.10), -1.7625, 1.7625, .03, .03, [], NOIR)


def bande_marche(p):
    """bande de caoutchouc rainuree collee sur le dessus d'une marche (face y mini, tournee vers le haut une fois sortie) [M] F-HAHF de tout pres."""
    v = np.asarray(p.v); y0 = v[:, 1].min(); x0, x1 = v[:, 0].min(), v[:, 0].max(); z1 = v[:, 2].max() - .10; l = (x1 - x0) / 2 - .09; return RB.ruban([((x0 + x1) / 2, y0, z) for z in (-z1, z1)], (0, -1, 0), "antiderapant", section=[(-l, -.004), (-l + .03, .026), (l - .03, .026), (l, -.004)])


NZ, RN = np.array([AX + 3.03, -10.90]), .35                      # nez poli : centre et rayon de l'arrondi
Y_PAL, E_PAL, Y_LEV = NZ[1] + RN - .075, .13, -11.45             # dessus et epaisseur de la palette, deployee ; bas de la levre du nez


def nez_mp():
    """Nez poli arrondi au bord de la palette : du flanc du montant avant jusqu'au dehors du montant arriere, dont il coiffe le bout ; sa levre descend devant les montants [M] N960DH, [P] 960 (video), TBM 910."""
    d = np.array([-math.sin(K.MP_LD * math.pi / 180), -math.cos(K.MP_LD * math.pi / 180)]); n = np.array([d[1] * -1, d[0]]); f = F.applique(K.MP_HD, (-.37, -10.3, 0))[:2]; pied = lambda y, e: tuple(f + d * (f[1] - y) / -d[1] + n * e)      # n : vers le dehors, normal a la face des montants
    ext = [(NZ[0] - .62, NZ[1] + RN)] + arc(NZ, RN, 90, -38, 9) + [pied(-11.20, .10), pied(Y_LEV, .09)]
    return lisse(dalle(ext + [pied(Y_LEV, .012), pied(-10.98, .012), (NZ[0] - .05, NZ[1] + .06), (NZ[0] - .14, Y_PAL + .012), (NZ[0] - .62, Y_PAL + .012)], -ZM[1] - .012, ZM[0] - .012, .018, .018), 50)


XP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])      # contour (x, -z) extrude vers le haut
Z_NOY, R_NOY = 1.085, .215                                       # noyau fixe de la charniere, dans l'echancrure de la palette


def palette():
    """Palette basculante : tole epaisse echancree autour du noyau de la charniere, et ses deux bossages qui tournent autour de l'axe [M] F-HAHF (bossages), [P] 960 (video), TBM 910 (camera calee)."""
    x1, w, e = NZ[0] - .02, ZM[0] - .02, Z_NOY + .02; C = [(x1, -w), (x1, w), (AX - .10, w), (AX - .10, e), (AX + .80, e), (AX + .80, -e), (AX - .10, -e), (AX - .10, -w)]
    p = dalle(adouci(C, [.05, .05, .045, .045, .36, .36, .045, .045], 18), Y_PAL - E_PAL, Y_PAL, .03, .02).T(XP); q = Piece()
    for s in (1, -1): q = q + dalle([(AX + .40, Y_PAL - .03), (AX + .27, Y_PAL + .045)] + arc((AX, AY), .232, 8, 180, 11) + [(AX - .232, Y_PAL - .10), (AX - .20, Y_PAL - E_PAL + .012), (AX + .40, Y_PAL - E_PAL + .012)], *sorted((s * e, s * (w + .002))), .03, .03)
    t = dalle(rond(0, 0, .165, 20), w - .01, w + .15, .05, 0, [], "inox_poli", pans=2); return lisse(p + q + (tige(-w - .05, w + .05, .105, 14, "acier_nu", .02) + t + t.T(MIR)).T(tra(AX, AY, 0)), 50)


def bande_palette():
    """caoutchouc rainure sur la palette, entre le nez poli et la charniere [P] F-HAHF."""
    x0, x1 = AX + .95, NZ[0] - .66; m, l = (x0 + x1) / 2, (x1 - x0) / 2; w = ZM[0] - .10; return RB.ruban([(m, Y_PAL, z) for z in (-w, w)], (0, 1, 0), "antiderapant", section=[(-l, -.004), (-l + .03, .026), (l - .03, .026), (l, -.004)][::1])


def platine():
    """Platine noire vissee sur le seuil ; son voile porte le noyau poli de la charniere, dans l'echancrure de la palette [P] 960 (video), TBM 910 ; platine cachee sous la palette, forme estimee [E]."""
    p = dalle(rect(1.72, 3.10, .22, AX - .16, 0), -11.425, -11.29, .03, 0, [], NOIR).T(XP); p.v = np.asarray(p.v) + (0, 0, K.A_M)
    q = dalle([(AX + .14, AY - .165), (AX - .14, AY - .165), (AX - .22, -11.00), (AX - .44, -11.31), (AX + .42, -11.31), (AX + .22, -11.00)], -Z_NOY + .10, Z_NOY - .10, .03, .03, [], NOIR)
    return p + (q + tube(-Z_NOY, Z_NOY, .135, R_NOY, 22, POLI, .025).T(tra(AX, AY, 0))).T(K.MP_T)


def platine_vis():
    """vis de la platine, et les deux vis du noyau qui brillent sur les photos du 960 et du 910."""
    return tetes([((x, -11.29, K.A_M + z), (0, 1, 0), 31 * z + 20 * x) for x, z in ((AX - .84, 1.30), (AX - .84, 0), (AX - .84, -1.30), (AX + .50, 1.36), (AX + .50, -1.36))], .33) + tetes([(F.applique(K.MP_T, (AX, AY + R_NOY + .003, z)), K.MP_T[:3, 1]) for z in (.80, -.40)], .26)


# jambes : lignes de la face interieure (vers la cabine, relevee) et de l'autre face, relevees en commun sur N960DH et F-HAHF
_dj = lambda b: np.array([-math.sin(b * math.pi / 180), -math.cos(b * math.pi / 180)]); _nj = lambda b: np.array([math.cos(b * math.pi / 180), -math.sin(b * math.pi / 180)])
C2, B2J, B3J, PLI, L3J, HJ = .90, 1.5, 20.3, 4.66, 5.50, .78
J0 = np.array([-C2, -1.2]); J1 = J0 + _dj(B2J) * (PLI - 1.2) / math.cos(B2J * math.pi / 180); J2 = J1 + _dj(B3J) * L3J      # coude, niveau du barreau
PIN = F.applique(np.linalg.inv(K.MP_BD) @ K.MP_HD, (0, 0, 0))[:2]      # axe du bout des montants vu des jambes deployees : il porte dans le cran
BARR = J2 + _nj(B3J) * (HJ / 2 + .04) + .06 * _dj(B3J); M_BARR = repere((*BARR, 0), (0, 0, 1), (*_nj(B3J), 0))      # milieu du barreau ; X vers le dehors, -Y vers le bout de la jambe


def jambes():
    """Jambes en alliage : amincies vers l'oeil, cran qui vient porter sur l'axe d'acier, pli au milieu, petit talon au bout [M] N960DH, F-HAHF ; cran et amincissement [P] TBM 900, 910 ; patins noirs [P] TBM 980."""
    d2, n2, d3, n3 = _dj(B2J), _nj(B2J), _dj(B3J), _nj(B3J); m = _nj((B2J + B3J) / 2) * HJ / math.cos(math.radians((B3J - B2J) / 2)); r = .35; fond = PIN[0] + .19 + .012; yc = PIN[1]
    XI = lambda y: -math.sqrt(max(r * r - y * y, 0)) if y > .148 else (-.317 - .4667 * (.148 - y) if y > -1.08 else float(J0[0] - math.tan(math.radians(B2J)) * (-1.2 - y)))
    XX = lambda y: math.sqrt(max(r * r - y * y, 0)) if y > -.119 else float(np.interp(-y, [.119, .9, 1.5, 2.0, 2.6], [.329, .046, -.11, XI(-2.0) + HJ / math.cos(math.radians(B2J)), XI(-2.6) + HJ / math.cos(math.radians(B2J))]))
    P = [((XI(y), y), (XX(y), y)) for y in (.338, .30, .232, .148, .02, -.119, -.36, -.42, -1.05)]      # oeil, puis montee vers le cran
    P += [((fond + .006, yc + .20), (XX(-1.10), yc + .20)), ((fond - .004, yc + .08), (XX(-1.22), yc + .08)), ((fond - .004, yc - .08), (XX(-1.38), yc - .08)), ((fond + .006, yc - .155), (XX(-1.48), yc - .155)), ((XI(-1.70), -1.70), (XX(-1.70), -1.70)), ((XI(-2.6), -2.6), (XX(-2.6), -2.6))]
    P += [(tuple(J1 - .06 * d2), tuple(J1 + m - .06 * d2)), (tuple(J1 + .06 * d3), tuple(J1 + m + .06 * d3))]
    P += [(tuple(J2 + q * d3 + a * n3), tuple(J2 + q * d3 + n3 * (HJ + t))) for q, a, t in ((-1.15, 0, 0), (-.55, 0, 0), (-.13, 0, 0), (-.08, 0, .012), (.17, 0, .10), (.25, 0, .085), (.305, .02, .03))]      # talon
    S = []
    for k, (a, b) in enumerate(P):
        a, b = np.array(a), np.array(b); l = np.linalg.norm(b - a); u = (b - a) / l; y = (a[1] + b[1]) / 2; zi, zo = (float(np.interp(-y, [.36, 1.05], q)) for q in ((2.42, ZJ[0]), (2.715, ZJ[1]))); g = .03 if k in (0, len(P) - 1) else 0; zi += g; zo -= g; c = min(.045, .3 * l)
        dg = .085 if 14 <= k <= len(P) - 7 else 0.0      # ame evidee des deux cotes, du dessous du cran au-dessus du talon
        S.append([(*(a + u * x), z) for x, z in ((c, zi), (.25 * l, zi), (.31 * l, zi + dg), (.69 * l, zi + dg), (.75 * l, zi), (l - c, zi), (l, zi + c), (l, zo - c), (l - c, zo), (.75 * l, zo), (.69 * l, zo - dg), (.31 * l, zo - dg), (.25 * l, zo), (c, zo), (0, zo - c), (0, zi + c))])
    p = loft(S); patin = dalle([tuple(q) for q in (J2 + .29 * d3 + .03 * n3, J2 + .29 * d3 + (HJ + .02) * n3, J2 + .42 * d3 + (HJ - .02) * n3, J2 + .42 * d3 + .05 * n3)], ZJ[0] + .03, ZJ[1] - .03, .03, .03, [], "caoutchouc_noir"); return lisse(gauche_droite(lambda s: p + patin), 50)


def pivots_jambes():
    """tetes polies a collerette doree au pivot des jambes, cote exterieur [M] F-HAHF."""
    return gauche_droite(lambda s: revolution([(2.69, 0), (2.69, .36), (2.715, .378), (2.745, .378), (2.765, .355), (2.765, 0)], 24, LAITON, ferme=False, seuil=30) + revolution([(2.73, 0), (2.73, .318), (2.885, .318), (2.92, .28), (2.92, 0)], 24, POLI, ferme=False, seuil=30) + tete(.40, .07, "six", "acier_nu", 16).T(tra(0, 0, 2.915)))


def marche_basse():
    """barreau poli du bas, embouts polis contre les jambes [M] N960DH ; [P] TBM 980, 910."""
    p = dalle(rect(.96, .54, .09), -2.30, 2.30, .03, .03, [(rect(.60, .20, .09), 2.24, .02, None)], POLI); e = dalle(rect(1.00, .58, .08), 2.285, 2.385, .02, .02); return (p + e + e.T(MIR)).T(M_BARR)


def vis_mp_haut():
    """vis du nez poli (deux sur la palette, quatre devant) et vis de la marche haute, noyees dans les montants."""
    d = np.array([-math.sin(K.MP_LD * math.pi / 180), -math.cos(K.MP_LD * math.pi / 180)]); n = np.array([-d[1], d[0]]); f = F.applique(K.MP_HD, (-.37, -10.3, 0))[:2]; pied = lambda y, e: f + d * (f[1] - y) / -d[1] + n * e
    a, b = pied(-11.20, .10), pied(Y_LEV, .09); t = (b - a) / np.linalg.norm(b - a); m = np.array([-t[1], t[0]]); m = m if m @ n > 0 else -m; q = (a + b) / 2      # la levre s'amincit vers le bas : les tetes suivent sa vraie face, et tiennent dans sa hauteur
    return tetes([((*q, z), (*m, 0), 25 + 40 * z) for z in (1.45, -1.47, -2.06)], .215) + tetes([((*pied(-11.335, 0), 2.055), (*n, 0), 10)] + [((NZ[0] - .42, NZ[1] + RN, z), (0, 1, 0), 50 * z) for z in (1.42, -1.42)], .26)


def vis_marche_haute():
    return tetes([((x, -2.10, s * ZM[1]), (0, 0, s), 60 * x) for x in (-.18, .24) for s in (1, -1)], .27)


def vis_mp_bas():
    """une vis de face par jambe, au-dessus du talon [P] TBM 910 ; tete claire sur la face du barreau, pres de la jambe avant [M] N960DH, [P] TBM 980."""
    q = J2 + _nj(B3J) * HJ - .29 * _dj(B3J); return tetes([((*q, s * 2.645), (*_nj(B3J), 0), 33 * s) for s in (1, -1)] + [(F.applique(M_BARR, (.48, .02, 2.0)), M_BARR[:3, 0], 0)], .28)


def marchepied():
    met(platine(), "MP_PLATINE", "FUSELAGE", "Platine du marchepied sur le seuil de la porte pilote, et le noyau de sa charnière", "[M] [P]", (0, -4, 0), densite=1.2); met(platine_vis(), "MP_PLATINE_VIS", "FUSELAGE", "Vis de la platine et du noyau de la charnière", "[P] [E]", (0, -2, 0), atlas="U")
    met(lisse(montant(1) + montant(-1), 50), "MP_MONTANTS", H_, "Montants hauts du marchepied, usinés et polis, évidés du côté intérieur", "[M] [P]", (4, 0, 0), MH, densite=1.3); met(axes_mp(), "MP_AXES", H_, "Axes à tête dorée du bout des montants et du pivot des jambes", "[M] [P]", (4, 4, 0), MH, densite=1.4)
    met(marche_haute(), "MP_MARCHE_HAUTE", H_, "Marche haute noire, antidérapante", "[M] [P]", (8, 0, 0), MH); met(palette(), "MP_PALETTE", H_, "Palette basculante, ses deux bossages et l'axe de la charnière", "[M] [P]", (-3, 3, 0), K.MP_T, densite=1.2)
    met(nez_mp(), "MP_NEZ", H_, "Nez poli du haut du marchepied, qui réunit les deux montants", "[M] [P]", (-5, 5, 0), K.MP_T, densite=1.2); met(vis_mp_haut().T(np.linalg.inv(MH) @ K.MP_T) + vis_marche_haute(), "MP_HAUT_VIS", H_, "Vis du nez poli et de la marche haute", "[P]", (-5, 7, 0), MH, atlas="U")
    met(jambes(), "MP_JAMBES", B_, "Jambes repliables du marchepied : cran qui vient porter sur l'axe des montants, patins noirs au bout", "[M] [P]", (-4, 0, 0), MB, densite=1.2); met(pivots_jambes(), "MP_JAMBES_AXES", B_, "Têtes polies du pivot des jambes", "[M] [P]", (-4, 2, 0), MB, densite=1.3)
    met(marche_basse(), "MP_MARCHE_BASSE", B_, "Barreau du bas en alliage poli, entre ses deux embouts", "[O] fait 90 : barre basse polie ; [M]", (-8, 0, 0), MB); met(vis_mp_bas(), "MP_BAS_VIS", B_, "Vis de la marche basse", "[P]", (-8, 2, 0), MB, atlas="U")
    met(bande_marche(marche_haute()), "MP_MARCHE_HAUTE_BANDE", H_, "Bande antidérapante de la marche haute", "[M] [P]", (8, 1, 0), MH, atlas="R")
    met(bande_palette(), "MP_PALETTE_BANDE", H_, "Bande antidérapante de la palette", "[M] [P]", (-3, 4, 0), K.MP_T, atlas="R")


# ================================================================== assemblage
DECORS, LIGNES, FEUX = [], [], []


def placard():
    """Placard du manuel « une seule personne a la fois », au bout arriere de la face garnie du palier [O] page 2.9.9 ; place et taille [P] N330KT."""
    from dessins_fus_escalier import TAILLE
    a, b = np.array([4.33, -.92]), np.array([4.60, -2.55]); m = a + .52 * (b - a); d = (b - a) / np.linalg.norm(b - a); M = K.FERME[E_]; t = lambda q: tuple(float(v) for v in q)
    return dict(nom="esc_une_personne", sur="ESC_TABLIER", o=t(F.applique(M, (*m, -5.40))), n=t(M[:3, :3] @ (-d[1], d[0], 0)), x=t(M[:3, :3] @ (0, 0, -1)), l=TAILLE[0], h=TAILLE[1], forme="rect", libelle="Placard : une seule personne à la fois sur l'escalier", ref="[O] [P]")


def pieces_avant6():
    L.clear(); DECORS[:] = [placard()]; escalier(); main_courante(); marchepied()
    return list(L)


def pieces():
    """avec l'interieur du 26/12 (branche6.py)"""
    import sys, branche6 as B6
    if not B6.ACTIF: return pieces_avant6()
    return B6.escalier(pieces_avant6())
