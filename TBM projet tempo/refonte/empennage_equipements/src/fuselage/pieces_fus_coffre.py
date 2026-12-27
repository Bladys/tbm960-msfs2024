# -*- coding: utf-8 -*-
"""Coffre avant du TBM 960 : porte (tole, joint, doublure, loquets, serrure, compas a gaz), cadre, compartiment et ce qui y est range ; prise de parc et sa trappe (sur le capot) ; panneau du filtre a carburant.
Formes relevees sur F-HAHF et N330KT (fermes), sur N960 des videos LVYd et LVY1 (ouvert) ; la porte et le cadre se deduisent tous de F.contour("soute") : e = ecart au contour (positif vers l'exterieur), d = hauteur sur la peau (negatif dans l'avion).
Cotes partagees avec les mouvements : mouv_fus_coffre.py (K)."""
import math
import numpy as np
import geo as G
import formes as B
import fonte as C_
import tolerie as T
import surface_fuselage as S
import cotes_fuselage as F
import mouv_fus_coffre as K
import trous_fus_coffre as TC
import dessins_fus_coffre as DE
import rubans as RB
from geo import Piece, somme, revolution, extrusion, boite, cercle, tra, tige, tube, objet, garde_sens
from formes import repere, rect, adouci, rentre, bloc, balaye, coude, souple, cable, enveloppe

PI = math.pi; KS, CS = K.KS, K.CS; PO, FU = "PORTE_SOUTE", "FUSELAGE"; DECORS, FEUX = [], []


# ================================================================== outils
def echantillon(C, angle=10.0, lmax=2.0, impose=()):
    """contour ferme allege : un point tous les lmax pouces ou tous les angle degres de virage ; impose : [(u, avant)] points exiges sur le bord avant ou arriere, a la valeur u."""
    D = T.serre(C, .1, .2); d = np.roll(D, -1, 0) - D; t = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); L = [0]; a = l = 0.0; fixe = set(); m = D[:, 1].mean()
    for u, av in impose:
        k = np.nonzero((D[:, 1] > m) == av)[0]; i = int(k[np.argmin(np.abs(D[k, 0] - u))]); j = (i + 1) % len(D); D[i] = [u, np.interp(u, *zip(*sorted([(D[i, 0], D[i, 1]), (D[j, 0], D[j, 1])])))] if abs(D[j, 0] - D[i, 0]) > 1e-6 else D[i]; fixe.add(i)
    for i in range(1, len(D)):
        a += abs(t[i] - t[i - 1]); l += math.hypot(D[i, 0] - D[i - 1, 0], .3 * (D[i, 1] - D[i - 1, 1]))      # la peau est courbe en travers, presque droite en long
        if i in fixe or a >= math.radians(angle) or l >= lmax:
            if i not in fixe and any(0 < (f - i) <= 2 for f in fixe): continue
            L.append(i); a = l = 0.0
    return D[L]


def _faces(L, H, k, m, n, fins, ote, F_, U, M):
    for i in range(n):
        j = (i + 1) % k; b = math.floor(L[i] / 90.0) * 500.0
        for q in range(m):
            if (i, q) in ote: continue
            r = (q + 1) % m; F_.append((i * m + q, j * m + q, j * m + r, i * m + r)); U.append([(b + L[i], H[i, q]), (b + L[i + 1], H[j, q]), (b + L[i + 1], H[j, q + 1]), (b + L[i], H[i, q + 1])]); M.append(fins if isinstance(fins, str) else fins[q])


def anneau(P, fins, ferme=True, trous=()):
    """solide a section variable : P (k, m, 3) = k sections fermees de m points ; fins : une finition, ou une par cote de la section ; ferme : la derniere section rejoint la premiere.
    trous : (i0, i1, a, b) perce entre les sections i0 et i1 le cote a (face) et le cote b (dos), et borde le trou."""
    P = np.asarray(P, float); k, m = P.shape[:2]; n = k if ferme else k - 1; Q = np.concatenate([P, P[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2).mean(1))]; R = np.concatenate([P, P[:, :1]], 1)
    H = np.c_[np.zeros(k), np.cumsum(np.linalg.norm(np.diff(R, axis=1), axis=2), axis=1)]; F_, U, M = [], [], []; ote = {(i % k, q) for i0, i1, a, b in trous for i in range(i0, i1) for q in (a, b)}; _faces(L, H, k, m, n, fins, ote, F_, U, M); f0 = fins if isinstance(fins, str) else fins[0]; id_ = lambda i, q: (i % k) * m + q % m
    for i0, i1, a, b in trous:
        fa = fins if isinstance(fins, str) else fins[a]; e = float(np.linalg.norm(P[i0 % k, a] - P[i0 % k, (b + 1) % m])); z = 700.0 + 3 * i0
        for i in range(i0, i1):
            l = float(np.linalg.norm(P[(i + 1) % k, a] - P[i % k, a]))
            for q0, q1 in ((a, b + 1), (b, a + 1)): F_.append((id_(i, q0), id_(i + 1, q0), id_(i + 1, q1), id_(i, q1))); U.append([(z, 0), (z + l, 0), (z + l, e), (z, e)]); M.append(fa)
            z += l
        for i in (i0, i1): F_.append((id_(i, a), id_(i, b + 1), id_(i, b), id_(i, a + 1))); U.append([(z + 1, 0), (z + 1, e), (z + 1.3, e), (z + 1.3, 0)]); M.append(fa)
    if not ferme:
        for i, s in ((0, 1), (k - 1, -1)): F_.append(tuple(i * m + q for q in range(m))[::s]); c = P[i].mean(0); x = B.norme(P[i, 1] - P[i, 0]); w = np.cross(P[i, m // 2] - P[i, 0], x); y = B.norme(np.cross(x, w)) if np.linalg.norm(w) > 1e-9 else np.array([0, 1.0, 0]); U.append([(900 + 20 * (s + 1) + float((p - c) @ x), float((p - c) @ y)) for p in P[i]][::s]); M.append(f0)
    return Piece().ajoute(P.reshape(-1, 3), F_, U, M)


def nappe(A, N, fin, dos=None, chant=None, trous=()):
    """plaque fermee entre deux grilles de points (n, m, 3) : A la face, N le dos."""
    A, N = np.asarray(A, float), np.asarray(N, float); n, m = A.shape[:2]; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2).mean(0))]; F_, U, M = [], [], []; o = n * m; dos = dos or fin; chant = chant or fin; ote = {(i, j) for i0, i1, j0, j1 in trous for i in range(i0, i1) for j in range(j0, j1)}
    for i in range(n - 1):
        for j in range(m - 1):
            if (i, j) in ote: continue
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; F_.append(tuple(a * m + b for a, b in q)); U.append([(u[a], v[b]) for a, b in q]); M.append(fin); F_.append(tuple(o + a * m + b for a, b in q[::-1])); U.append([(-u[a] - 300, v[b]) for a, b in q[::-1]]); M.append(dos)
    def bord(L, z):
        l = 0.0
        for (a, b), (c, d) in zip(L, L[1:]): e = float(np.linalg.norm(A[a, b] - A[c, d])); h = float(np.linalg.norm(A[a, b] - N[a, b])); F_.append((a * m + b, o + a * m + b, o + c * m + d, c * m + d)); U.append([(z + l, 0), (z + l, h), (z + l + e, h), (z + l + e, 0)]); M.append(chant); l += e
    bord([(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, -1, -1)], 600.0)
    for t, (i0, i1, j0, j1) in enumerate(trous): bord(([(i0, j) for j in range(j0, j1 + 1)] + [(i, j1) for i in range(i0 + 1, i1 + 1)] + [(i1, j) for j in range(j1 - 1, j0 - 1, -1)] + [(i, j0) for i in range(i1 - 1, i0 - 1, -1)])[::-1], 800.0 + 40 * t)
    return Piece().ajoute(np.concatenate([A.reshape(-1, 3), N.reshape(-1, 3)]), F_, U, M)


def pied(Q):
    """pied de la perpendiculaire abaissee de Q (dans H) sur la peau : (u, a) et profondeur d."""
    Q = np.asarray(Q, float); P = KS.de_points([Q])[0]
    for _ in range(6): X = KS.point([P, P + [.02, 0], P + [0, .02]]); J = np.stack([(X[1] - X[0]) / .02, (X[2] - X[0]) / .02], 1); P = P + np.linalg.lstsq(J, Q - X[0], rcond=None)[0]
    return P, float((Q - KS.point([P])[0]) @ KS.normale([P])[0])


def couronne(ext, inter, z0, z1, fin):
    """cadre plat entre deux contours de meme nombre de points, epais de z0 a z1."""
    E, I = np.asarray(ext, float), np.asarray(inter, float); n = len(E); z = lambda C, h: np.c_[C, np.full(n, h)]; return anneau(np.stack([z(E, z0), z(E, z1), z(I, z1), z(I, z0)], 1), fin)


def ecrou_(plat, h, fin="visserie", rondelle=True, bout=.0):
    """ecrou ou tete de vis six pans, ferme, sur sa rondelle ; bout : depassement du goujon."""
    e = .04 if rondelle else 0.0; p = B.propre(G.six_pans(plat, h, 0, fin, z0=e)) + (tige(-.01, e + .001, plat * .72, 14, fin, .012) if rondelle else Piece()); return p + (tige(e + h - .02, e + h + bout, plat * .28, 10, fin, .02) if bout else Piece())


def entre(a, b, t): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * t
def d_(p, nom, os_, libelle, ref, eclate=(0, 0, 0), **k):
    """entree de pieces() : planche T par defaut ; D ne garde que la tole peinte par la livree ; M, moquette repetee ; R et U, bandes et decalcomanies."""
    d = dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, **{"atlas": "T", **k})
    if not hasattr(p, "data"):
        if d["atlas"] in "TD": recarte(p)
        elif d["atlas"] in "RUM": p.sens = True
    if d["atlas"] == "U": d.setdefault("niv", 2)
    return d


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


def une_face(o, cache=("cuivre",)):
    """tole vue d'un seul cote : retire les faces de finition `cache` (dos jamais vu) et met le chanfrein du bord dans la carte de sa face ; formes et normales inchangees."""
    me = o.data; lis = lambda c, a, k: (lambda z: (c.foreach_get(a, z), z.reshape(-1, k) if k > 1 else z)[1])(np.zeros(len(c) * k, np.float32 if k > 1 else np.int32)).copy(); h = lambda q: q[:, [0, 2, 1]] * [1, 1, -1]; V = h(lis(me.vertices, "co", 3)) / .0254; NN = h(lis(me.corner_normals, "vector", 3)); U = lis(me.uv_layers[0].data, "uv", 2).astype(float); F_ = [tuple(p.vertices) for p in me.polygons]; d = [p.loop_start for p in me.polygons]; M = [me.materials[p.material_index].name for p in me.polygons]
    garde = [i for i in range(len(F_)) if M[i] not in cache]; E = {(F_[i][k], F_[i][(k + 1) % 3]): (i, k) for i in garde if len(F_[i]) == 3 for k in range(3)}; S_ = {}; Q = []
    for i in garde:
        f = F_[i]
        if len(f) != 4: continue
        for k in range(4):
            j = E.get((f[(k + 1) % 4], f[k]))
            if j is None or M[j[0]] != M[i]: continue
            a, b = d[j[0]] + (j[1] + 1) % 3, d[j[0]] + j[1]; c = U[d[j[0]] + (j[1] + 2) % 3]; A, B = V[f[k]], V[f[(k + 1) % 4]]; x = (B - A) / np.linalg.norm(B - A); u = (U[b] - U[a]) / np.linalg.norm(U[b] - U[a]); v = np.array([-u[1], u[0]]); v = -v if (c - U[a]) @ v > 0 else v; Q.append((i, k, U[a].copy(), U[b].copy()))
            for q in ((k + 2) % 4, (k + 3) % 4): w = V[f[q]] - A; s = w @ x; S_.setdefault(f[q], []).append(U[a] + s * u + np.linalg.norm(w - s * x) * v)
    for i, k, ua, ub in Q:
        U[d[i] + k], U[d[i] + (k + 1) % 4] = ua, ub
        for q in ((k + 2) % 4, (k + 3) % 4): U[d[i] + q] = np.mean(S_[F_[i][q]], 0)
    n = sorted({v for i in garde for v in F_[i]}); r = {a: b for b, a in enumerate(n)}; c = [d[i] + k for i in garde for k in range(len(F_[i]))]; nom = o.name; G.jette(o); o = T._objet(nom, V[n], [tuple(r[v] for v in F_[i]) for i in garde], NN[c], U[c], [M[i] for i in garde]); o["ouvert"] = 1; return o


def soude(o, angle=30.0):
    """piece coulee : les coins d'un meme sommet dont les normales s'ecartent de moins de `angle` degres partagent leur moyenne ; meme aspect, deux fois moins de sommets dans le jeu."""
    me = o.data; n = len(me.loops); N = np.zeros(3 * n, np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3).astype(float); s = np.zeros(n, np.int32); me.loops.foreach_get("vertex_index", s); o_ = np.argsort(s, kind="stable"); R = N.copy(); c = math.cos(math.radians(angle))
    for g in np.split(o_, np.nonzero(np.diff(s[o_]))[0] + 1):
        reste = list(g)
        while reste:
            m = N[reste].sum(0); m = N[reste[int(np.argmax(N[reste] @ m))]]; k = [i for i in reste if N[i] @ m > c]; v = N[k].sum(0); R[k] = v / np.linalg.norm(v); reste = [i for i in reste if i not in set(k)]
    me.normals_split_custom_set(R.tolist()); me.update(); return o


def oriente(p):
    """met les faces de chaque volume vers le dehors : le sens est accorde de voisine en voisine par les aretes communes, puis le signe du volume tranche, corps par corps."""
    v = np.asarray(p.v, float); ids = np.unique(np.round(v * 1e4 + .137).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); n = len(p.f); E = {}; vois = [[] for _ in range(n)]
    for i, f in enumerate(p.f):
        for a, b in zip(f, (*f[1:], f[0])):
            a, b = int(ids[a]), int(ids[b])
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    for q in E.values():
        if len(q) == 2: (i, r), (j, t) = q; vois[i].append((j, int(r == t))); vois[j].append((i, int(r == t)))      # deux voisines bien tournees parcourent leur arete en sens contraire
    x = [-1] * n
    for i0 in range(n):
        if x[i0] >= 0: continue
        x[i0] = 0; pile = [i0]; g = [i0]
        while pile:
            i = pile.pop()
            for j, k in vois[i]:
                if x[j] < 0: x[j] = x[i] ^ k; pile.append(j); g.append(j)
        c = v[sorted({i for k in g for i in p.f[k]})].mean(0); t = 0.0
        for k in g: q = v[list(p.f[k])] - c; t += (-1 if x[k] else 1) * float(np.einsum("ij,ij->", np.broadcast_to(q[0], q[1:-1].shape), np.cross(q[1:-1], q[2:])))
        if t < 0:
            for k in g: x[k] ^= 1
    for i in range(n):
        if x[i]: p.f[i] = tuple(p.f[i])[::-1]; p.uv[i] = list(p.uv[i])[::-1]
    return p


def ouvre(p, cache=("cuivre",), vers=None):
    """coque ouverte : d'un solide ferme, retire les faces jamais vues, marquees par leur finition ou tournees vers le mur (vers = direction du mur) ; le sens des faces est fixe avant."""
    oriente(p); v = np.asarray(p.v, float); k = []
    for i, f in enumerate(p.f):
        if p.m[i] in cache: continue
        if vers is not None:
            q = v[list(f)]; n = np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0)
            if n @ np.asarray(vers, float) > .97 * np.linalg.norm(n): continue
        k.append(i)
    q = Piece(); q.v = p.v; q.f, q.uv, q.m = [p.f[i] for i in k], [p.uv[i] for i in k], [p.m[i] for i in k]; q = B.propre(q); q.sens = True; return q


# ================================================================== 1. cadre d'ouverture (fixe)
PAS_C = 5.4                                                                       # un point par sommet du contour : les coins sont ronds
_q = [math.radians(a) for a in (22.5, 45, 67.5, 90)]
COTE_E = [.30, .032, -.012, -.05] + [-.03 - .485 * math.sin(a) for a in _q] + [-.515, -.502, -.475, -.445, -.445, -.445]
COTE_D = [-.085, -.115, -.115, -.0855] + [-.085 - .555 * (1 - math.cos(a)) for a in _q] + [-.93, -.978, -1.0, -1.0, -.93, -.64]      # cote 7 (-.64 a -.93) : face droite de la levre, percee par les penes ; dos ferme par la derniere cote, jamais vu
BANDEAU = [(24.62, 7.235), (20.95, 7.42)]                                          # dessous du bandeau (x, y) : du dos de la levre haute au bord interieur ; recoupement des vues LVYd (d'en bas) et LVY1 (de face) [M]
def x_bandeau(x, a): t = (np.asarray(x) - BANDEAU[1][0]) / (BANDEAU[0][0] - BANDEAU[1][0]); return (1 - t) * (20.50 - .1145 * (np.asarray(a) + 77.0)) + t * (24.15 - .041 * (np.asarray(a) + 76.0))      # le bandeau est oblique : plus large a l'avant [M] LVYd


PENES = [(K.R_AV, True), (K.R_AR, False)]; H_GACHE = .24                                      # demi-hauteur des trous de gache dans le cadre et dans le caisson de la porte


def u_de(R): return float(KS.de_points([R[:3, 3]])[0, 0])
def sections(C, W, E, D, carte=KS): return carte.point((C[:, None] + E[..., None] * W[:, None]).reshape(-1, 2), D.ravel()).reshape(len(C), E.shape[1], 3)


def contour_gaches(angle, lmax): return echantillon(CS, angle, lmax, [(u_de(R) + s * H_GACHE, av) for R, av in PENES for s in (-1, 1)])


def rangs_gaches(C):
    """intervalles de sections (i0, i1) qui correspondent aux trous de gache."""
    L = []
    for R, av in PENES:
        m = (C[:, 1] > C[:, 1].mean()) == av; k = [int(np.nonzero(m)[0][np.argmin(np.abs(C[m, 0] - (u_de(R) + s * H_GACHE)))]) for s in (-1, 1)]; i0, i1 = min(k), max(k); L.append((i0, i1))
    return L


def point_haut(a, e, d):
    """points au-dessus de l'ouverture : a = abscisse le long du bord haut, (e, d) ecart au contour et hauteur sur la peau."""
    C = T.serre(CS, .3, .3); W = T._dehors(C, True); m = W[:, 0] > .9; C, W = C[m], W[m]; o = np.argsort(C[:, 1]); a, e, d = np.broadcast_arrays(np.asarray(a, float), np.asarray(e, float), np.asarray(d, float)); u = np.interp(a.ravel(), C[o, 1], C[o, 0]); w = np.stack([np.interp(a.ravel(), C[o, 1], W[o, i]) for i in (0, 1)], 1); return KS.point(np.stack([u, a.ravel()], 1) + e.ravel()[:, None] * w, d.ravel())


def bandeau(b):
    p = extrusion(b[::-1], float(a_arriere(7.4)) - .04, A_AV + .03, fin="cadre_porte_gris"); t = (p.v[:, 0] - BANDEAU[1][0]) / (BANDEAU[0][0] - BANDEAU[1][0]); p.v[:, 1] += np.clip(t, 0, 1) * (7.305 + .0124 * (p.v[:, 2] + 79.4) - BANDEAU[0][1]); p.v[:, 0] = x_bandeau(p.v[:, 0], p.v[:, 2]); return p


def cadre():
    L = []; C = contour_gaches(PAS_C, 2.2); W = T._dehors(C, True); E, D = (np.tile(np.array(q), (len(C), 1)) for q in (COTE_E, COTE_D)); fins = ["joint_noir"] * 3 + ["cadre_porte_gris"] * 5 + ["joint_caoutchouc"] * 3 + ["cadre_porte_gris"] + ["primaire_vert"] + ["cuivre"]      # noir au fond du joint de la porte seulement ; gris sous le trait fin de la charniere et sur la levre
    p = ouvre(anneau(sections(C, W, E, D), fins, True, [(i0, i1, 7, 12) for i0, i1 in rangs_gaches(C)])); (x0, y0), (x1, y1) = BANDEAU; b = [(x0, y0), (x0, y0 + .06), (x1 + .08, y1 + .06), (x1 + .08, y1 + .42), (x1 + .02, y1 + .44), (x1 - .03, y1 + .40), (x1 - .03, y1 + .05), (x1 + .02, y1)]
    cad = p + oriente(bandeau(b))
    # charniere a piano : neuf noeuds, dans l'encoche de la peau
    n = 20; en, dn, rn = K.NOEUD; Q, X = TC.ligne(n + 1, TC.F0 + .009, TC.F1 - .009); P = KS.point(Q + en * X, dn); p = Piece()
    for a, b in zip(P, P[1:]): u = B.norme(b - a); l = float(np.linalg.norm(b - a)) - .010; p += revolution([(0, 0), (0, rn), (l, rn), (l, 0)], 10, "fuselage_ext").T(repere(a + .005 * u, u, (1, 0, 0)))      # noeuds presque jointifs, peints comme la peau : aucune separation visible sur les photos
    p += balaye(P[::5], rn - .012, 8, "fuselage_ext")
    for a, u in ((P[0], P[0] - P[1]), (P[-1], P[-1] - P[-2])): p += tige(-.02, .035, .034, 6, "acier_nu", .008).T(repere(a, u, (1, 0, 0)))
    L.append(d_(p, "SOUTE_CHARNIERE", FU, "Charnière à piano de la porte du coffre : vingt nœuds sur une broche, au ras de la peau", "[M] place, longueur et largeur : F-HAHF, N330KT ; pas des nœuds, un demi-pouce : LVYd", (4, 3, 0), atlas="D"))
    # eclairage et poussoir
    a0, a1 = K.bord(6.2), K.bord(6.2, False); am = a0 + .49 * (a1 - a0); x = 22.3; y = np.interp(x, [x1, x0], [y1, y0]); n = B.norme(np.array([y1 - y0, x0 - x1, 0.0]) * -1); M = repere((x, y, am), n, (0, 0, -1))
    cad += oriente(bloc(rect(3.85, 1.52, .55, pas=11.25), -.03, .07, .03, "plastique_blanc").T(M)); L.append(d_(bloc(rect(3.52, 1.20, .42, pas=11.25), .05, .13, .04, "eclairage").T(M), "SOUTE_ECLAIRAGE", FU, "Diffuseur de l'éclairage du coffre : s'allume quand la porte est ouverte", "[M] LVYd [O]", (6, -3, 0), atlas="L")); FEUX[:] = [dict(nom="FEU_SOUTE", genre="coffre", p=tuple(float(c) for c in (M @ [0, 0, .25, 1])[:3]), dir=tuple(float(c) for c in n), piece="SOUTE_ECLAIRAGE")]
    af = a0 - 1.85; t = (22.9 - x_bandeau(x1, af)) / (x_bandeau(x0, af) - x_bandeau(x1, af)); cad += oriente(extrusion(rect(.42, .17), -.05, .035, fin="caoutchouc_noir").T(repere((22.9, y1 + t * (7.305 + .0124 * (af + 79.4) - y1), af), n, (0, 0, -1))))      # petite butee noire du bandeau, vue sur LVYd : place [M], nature [E]
    ap = a0 + .78 * (a1 - a0); q = point_haut([ap, ap, ap + .2], [-.30, -.36, -.30], [-.205, -.26, -.205]); x = B.norme(q[2] - q[0]); n = B.norme(np.cross(x, q[1] - q[0])); n = n if n[0] > 0 else -n; M = repere(q[0], n, x)
    p = revolution([(-.35, 0), (-.35, .13), (.0, .13), (.012, .155), (.022, .150), (.022, .105), (.010, .100), (.010, .085), (.026, .070), (.034, .040), (.036, 0)], 16, "plastique_noir", seuil=40); cad = cad + oriente(p.T(M)); cad.sens = True; L.insert(0, d_(cad, "SOUTE_CADRE", FU, "Cadre d'ouverture du coffre : lèvre arrondie où s'appuie le joint, bandeau du plafonnier, contact de porte noir et deux trous de gâche pour les pênes", "[M] LVYd, LVY1 lèvre, bandeau, contact ; [E] trous de gâche, rôle du contact", (7, 0, 0), densite=.8, ouvert=1)); 
    X = T.serre(CS, .2, .2); W = T._dehors(X, True); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; i = [int(np.argmin(np.abs(k - v))) for v in (np.arange(18) + .5) * k[-1] / 18]; i = [a for a in i if min(abs(X[a, 0] - u_de(R)) + (3 if (X[a, 1] > -83) != av else 0) for R, av in PENES) > .8 and W[a, 0] < .55]
    o = KS.point(X[i] - .516 * W[i], -.785); n = KS.point(X[i] - .80 * W[i], -.785) - o; n /= np.linalg.norm(n, axis=1, keepdims=True); L.append(d_(tetes([(a, b, 53 * c) for c, (a, b) in enumerate(zip(o, n))], .26), "SOUTE_CADRE_VIS", FU, "Vis de fixation du cadre du coffre, sur la face intérieure de la lèvre", "[E]", (6.5, 0, 0), atlas="U", ouvert=1)); return L


# ================================================================== 2. porte
E_CAISSON = -.80                                                                  # face laterale du caisson de porte
JOINT = [(-.13, -.0515), (-.012, -.052)] + [(-.625 + .19 * math.cos(math.radians(a)), -.27 + .19 * math.sin(math.radians(a))) for a in (52, 18, -14, -46, -80, -120)] + [(-.815, -.20)]      # boudin tubulaire sur sa semelle : il suit la levre du cadre porte fermee [V] LVYd, TBM 900
CAISSON = [(-.80, -.25), (-.80, -.71), (-.80, -.93), (-.80, -1.0), (-.83, -1.035), (-.975, -1.032), (-.975, -.985), (-.85, -.93), (-.85, -.71)]


def fentes():
    """fentes de la doublure au droit des loquets : contours (u, a)."""
    return [T.direct(np.array([(u_de(R) + y, R[2, 3] + (1 if av else -1) * x) for x, y in rect(.86, .33, .06, .64, 0, 45)])) for R, av in PENES]


def decoupe_loquet(j=.03):
    """contour du trou de la peau pour un loquet, dans son repere (x vers le bord de la porte)."""
    h, g = .225 + j, .30 + j; return [(-1.0 - j, -g + .12), (-.90, -g), (-.29 - j, -g), (-.29 - j, -h), (1.01 + j, -h), (1.01 + j, h), (-.29 - j, h), (-.29 - j, g), (-.90, g), (-1.0 - j, g - .12)]


def vers_peau(R, P):
    """contour du repere R (tangent a la peau) -> (u, a)."""
    P = np.asarray(P, float); return KS.de_points(np.c_[P, np.zeros(len(P)), np.ones(len(P))] @ R.T[:, :3])


def doublure():
    """panneau interieur de la porte : plaque garnie de le meme feutre que le coffre, deux grands creux emboutis separes par une nervure, galon cousu au pourtour, vis a cuvette. Plaque feutree, bord clair, placard [V] LVYd ; creux, galon, vis [E] : la photo est trop sombre pour les montrer ou les exclure."""
    C = T.direct(T.decale(echantillon(CS, PAS_C, 2.4), -.95)); Z = lambda o: -1.045 if o <= 0 else None; F_ = "garniture_grise"
    def nappe_(ext, trous, d): P, t, _, _ = T.triangule(ext, trous, (2.8, 4.2)); return Piece().ajoute(KS.point(P, d), [tuple(int(i) for i in q)[::-1] for q in t], [[(-P[int(i)][0], P[int(i)][1]) for i in q[::-1]] for q in t], F_)
    def rang(C0, prof):
        n = len(C0); L_ = [T.decale(C0, e) for e, _ in prof]; V = np.concatenate([KS.point(c, d) for c, (_, d) in zip(L_, prof)]); f, u = [], []
        for q in range(len(prof) - 1):
            for i in range(n): k = [(q, i), (q + 1, i), (q + 1, (i + 1) % n), (q, (i + 1) % n)]; f.append(tuple(a * n + b for a, b in k)); u.append([(-L_[a][b][0], L_[a][b][1]) for a, b in k])
        return Piece().ajoute(V, f, u, F_)
    cr = [T.serre(T.direct(T.arrondi([(u0, -77.80), (u1, -77.80), (u1, -89.10), (u0, -89.10)], CREUX_R, .70)), 2.8, 4.2) for u0, u1 in CREUX]
    p = nappe_(C, cr + fentes(), -1.045) + rang(C, [(0, -1.045), (.016, -1.035), (.022, -.985)][::-1])
    for c in cr: p += rang(c, [(0, -1.045), (-.035, -1.036), (-.080, -1.000), (-.165, -.850), (-.300, -.800)][::-1]) + nappe_(T.decale(c, -.300), [], -.800)
    p = B.propre(p); v = np.asarray(p.v)                                          # toutes les faces regardent le coffre
    for i, f in enumerate(p.f):
        q = v[list(f)]; w = np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0)
        if w[0] > 0 and abs(w[0]) > .15 * np.linalg.norm(w): p.f[i] = tuple(f)[::-1]; p.uv[i] = list(p.uv[i])[::-1]
    p.sens = True; p.angle = 55.0; L = [d_(p, "SOUTE_PORTE_DOUBLURE", PO, "Panneau intérieur de la porte : feutre gris sur une plaque emboutie de deux creux, fendue au droit des loquets", "[V] LVYd plaque feutrée ; [E] teinte (dans l'ombre sur la photo), creux et nervure", (5, 0, 0), ouvert=1, **FEUTRE)]
    G_ = T.decale(C, -.30); N = -KS.normale(G_); r = RB.ruban(KS.point(G_, -1.045), N, "passepoil_sombre", section=RB.bombe(.36, .060, 2), ferme=True); L.append(d_(r, "SOUTE_PORTE_GALON", PO, "Galon tissé cousu tout autour du panneau de la porte", "[E]", (4.6, 0, 0), atlas="R", ouvert=1))
    Q = T.decale(C, -.78); Q = np.r_[Q, Q[:1]]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = (np.arange(16) + .5) * l[-1] / 16; X = np.stack([np.interp(t, l, Q[:, k]) for k in (0, 1)], 1); X = X[[min(abs(x[0] + 10.4) + 9 * (min(abs(x[1] + 77.0), abs(x[1] + 89.5)) > 1.2), 9) > .75 for x in X]]
    L.append(d_(tetes([(q, n, 37 * i) for i, (q, n) in enumerate(zip(KS.point(X, -1.046), -KS.normale(X)))], .30), "SOUTE_PORTE_VIS", PO, "Vis à cuvette du panneau de la porte", "[E]", (4.4, 0, 0), atlas="U", ouvert=1)); return L


CREUX, CREUX_R = [(-2.75, 2.95), (-9.05, -3.75)], 1.30                            # etendue (u, u) des deux creux ; la bande du haut garde le placard et la ferrure du compas, celle du bas les loquets


def porte():
    L = []; T_cle = K.repere_porte(K.A_CLE, K.Y_CLE); trous = [vers_peau(R, decoupe_loquet()) for R, _ in PENES] + [vers_peau(T_cle, cercle(0, 0, .33, 20))]
    L.append(d_(T.tole("SOUTE_PORTE_PEAU", KS, F.panneau("soute")[1], trous, d0=-F.EP_PEAU, d1=0, maille=(1.4, 3.4), biseau=.012, fin="fuselage_ext", dos=False), "SOUTE_PORTE_PEAU", PO, "Porte du coffre avant : tôle extérieure, découpée pour les deux loquets et la serrure", "[M] contour ; [R]", (14, 0, 0), atlas="D", ouvert=1))      # le dos de la tole est entierement couvert par la semelle du joint et le caisson
    C = echantillon(CS, PAS_C, 2.2); W = T._dehors(C, True); E, D = (np.broadcast_to(np.array([q[i] for q in JOINT]), (len(C), len(JOINT))) for i in (0, 1)); L.append(d_(ouvre(anneau(sections(C, W, E, D), ["gris_boitier"] * (len(JOINT) - 1) + ["cuivre"])), "SOUTE_PORTE_JOINT", PO, "Joint boudin gris tout autour de la porte : il s'écrase sur la lèvre du cadre", "[V] LVYd ; [E] section", (11, 0, 0), densite=.7, ouvert=1))
    C = contour_gaches(PAS_C, 2.2); W = T._dehors(C, True); E, D = (np.broadcast_to(np.array([q[i] for q in CAISSON]), (len(C), len(CAISSON))) for i in (0, 1)); cais = ouvre(anneau(sections(C, W, E, D), ["cadre_porte_gris"] * 5 + ["cuivre"] * 4, True, [(i0, i1, 1, 7) for i0, i1 in rangs_gaches(C)]))
    L += doublure()
    Q, X = TC.ligne(9, TC.F0 + .006, TC.F1 - .006); corps = couronne(rect(2.40, .86, .06, .02, 0, 31), rect(2.28, .74, .04, .02, 0, 31), -.62, -.064, "noir_satin") + couronne(rect(2.40, .86, .06, .02, 0, 31), rect(.80, .112, .02, .76, .318, 31), -.67, -.60, "noir_satin")
    entree = couronne(T.decale(T.direct(np.array(rect(.86, .34, .07, .64, 0, 45))), .125), T.direct(np.array(rect(.86, .34, .07, .64, 0, 45))), -1.120, -1.000, "alu_brosse")      # entree de pene : platine claire autour de la fente
    cais = cais + oriente(lame(Q, X)) + oriente(somme([corps.T(R) + entree.T(R) for R, _ in PENES])); cais.sens = True
    L.append(d_(cais, "SOUTE_PORTE_CAISSON", PO, "Flanc du caisson de la porte et son liseré clair, percé pour les deux pênes ; lame mobile de la charnière et boîtiers des loquets", "[V] LVYd liseré ; [E] profondeur, boîtiers, lame", (9.5, 0, 0), densite=.7, ouvert=1))
    # serrure
    p = revolution([(-.62, 0), (-.62, .20), (-.40, .20), (-.40, .29), (.004, .29), (.004, .395), (.022, .408), (.050, .404), (.235, .335), (.262, .312), (.262, .240), (.238, .228)], 24, "nickel", seuil=30); f = cercle(0, 0, .228, 24); fente = [(-.135, -.022), (-.045, -.022), (-.030, -.055), (.030, -.055), (.045, -.022), (.135, -.022), (.135, .022), (.045, .022), (.030, .055), (-.030, .055), (-.045, .022), (-.135, .022)]
    p = lathe_ferme(p, f, fente); L.append(d_(p.T(T_cle @ G.rot("Z", 25)), "SOUTE_PORTE_SERRURE", PO, "Serrure à clé de la porte du coffre : barillet saillant en tronc de cône", "[M] place et diamètre ; [P] forme", (15.5, 0, 0), densite=1.3)); return L


def lame(Q, X):
    """lame mobile de la charniere : bande mince et droite sous la tole de la porte, qui passe entre la peau et la collerette du cadre pour entrer dans les noeuds."""
    r = lambda e, d: KS.point(Q + e * X, d); A = np.stack([r(e, -.056) for e in (-.42, -.03, .11)], 1); N = np.stack([r(e, -.080) for e in (-.42, -.03, .11)], 1); return nappe(A, N, "joint_noir", "alu_brut", "joint_noir")      # face noire : c'est elle qu'on voit au fond du joint


def lathe_ferme(p, f, fente):
    """ajoute a une revolution ouverte sa face percee d'une fente de cle, en creux."""
    z = .238; e = extrusion(f, 0, 1, [fente], "inox"); n = len(f) + len(fente); k = [i for i, a in enumerate(e.f) if all(x < n for x in a)]; q = Piece(); q.v = e.v[:n].copy(); q.v[:, 2] = z; q.f = [e.f[i] for i in k]; q.uv = [e.uv[i] for i in k]; q.m = ["inox"] * len(k); m = len(fente); c = fente if G.aire(fente) < 0 else fente[::-1]
    h = Piece().ajoute([(x, y, z) for x, y in c] + [(x, y, z - .10) for x, y in c], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(m + i for i in range(m))[::-1]], [[(3 + .04 * i, 0), (3.04 + .04 * i, 0), (3.04 + .04 * i, .1), (3 + .04 * i, .1)] for i in range(m)] + [[(5 + x, y) for x, y in c][::-1]], "fond_vis"); return p + q + h


# ================================================================== 3. loquets et penes
def gachette(C, zb, xc, pivot, rp, lp, cale, r0=3.2, fin="inox"):
    """gachette de loquet affleurant : plaque a deux coins coupes, dessus bombe (sphere de rayon r0 sous xc), arete adoucie, axe de pivot et cale de retenue dessous."""
    C = T.serre(T.direct(np.array(adouci(C, .05, 32))), .17, .17); z = lambda P: np.sqrt(r0 * r0 - (P[:, 0] - xc) ** 2 - P[:, 1] ** 2) - r0; c = np.array([xc, 0.0]); I = T.decale(C, -.045); J = T.decale(C, -.020); L = [np.c_[C, np.full(len(C), zb)], np.c_[C, z(C) - .016], np.c_[J, z(J)], np.c_[I, z(I)]]
    for k in (.55,): P = c + (I - c) * k; L.append(np.c_[P, z(P)])
    n, m = len(C), len(L); F_, U = [], []; h = [0, .08, .105]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[C, C[:1]], axis=0), axis=1))]
    for i in range(n):
        j = (i + 1) % n
        for q in range(m - 1): a, b, d, e = q * n + i, q * n + j, (q + 1) * n + j, (q + 1) * n + i; F_.append((a, b, d, e)); U.append([(5 + l[i], h[q]), (5 + l[i + 1], h[q]), (5 + l[i + 1], h[q + 1]), (5 + l[i], h[q + 1])] if q < 2 else [tuple(L[q][i][:2]), tuple(L[q][j][:2]), tuple(L[q + 1][j][:2]), tuple(L[q + 1][i][:2])])
        F_.append(((m - 1) * n + i, (m - 1) * n + j, m * n)); U.append([tuple(L[-1][i][:2]), tuple(L[-1][j][:2]), (xc, 0.0)])
    F_.append(tuple(range(n))[::-1]); U.append([(3 + x, y) for x, y in C[::-1]]); p = Piece().ajoute(np.r_[np.concatenate(L), [[xc, 0, 0]]], F_, U, fin)
    p += tige(-lp, lp, rp, 12, "inox", .01).T(repere(pivot, (0, 1, 0), (1, 0, 0))); x, l_, z0, z1 = cale; return p + bloc(rect(.06, l_, .015, x, 0, 60), z0, z1, .012, "inox", bas=.012)


def loquets():
    L = []
    # levier : plaque epaisse, gros talon au pivot, cuvette ovale pour le doigt au revers, manivelle
    px, _, pz = K.PIVOT_LEVIER; w = math.radians(K.CALAGE); tx, tz = px + K.MANIVELLE * math.sin(w), pz - K.MANIVELLE * math.cos(w); I = np.eye(4); c = C_
    f = c.union(c.prisme(rect(1.285, .45, .05, .3675), I, -.155, 0, .022), c.pave(tra(.80, 0, -.18), .40, .40, .24, .05), c.cylindre((px, -.20, pz), (px, .20, pz), .10, .02), r=.045); f = c.moins(f, c.capsule((-.03, 0, -.262), (.40, 0, -.262), .185), r=.015); f = c.moins(f, c.pave(tra(.032, 0, .0), .022, .6, .022, .004))
    f = c.union(f, c.capsule((px, 0, pz), (tx, 0, tz), .075, .06), r=.03); f = c.union(f, c.cylindre((tx, -.06, tz), (tx, .345, tz), .042, .008))
    g = gachette([(-.985, -.18), (-.87, -.30), (-.305, -.30), (-.305, .30), (-.87, .30), (-.985, .18)], -.10, -.62, K.PIVOT_GACHETTE, .062, .25, (-.36, .26, -.32, -.09), fin="alu_brut")          # loquets plus clairs que la peinture grise voisine [M] F-HAHF, N960DH
    for (R, av), k, mot in zip(PENES, ("AV", "AR"), ("avant", "arrière")):
        L.append(d_(soude(c.coule(f, (-.32, -.26, -.60), (1.06, .37, .04), "SOUTE_LOQUET_%s_LEVIER" % k, 720, "alu_brut", R, .028, directions=[(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)])), "SOUTE_LOQUET_%s_LEVIER" % k, "SOUTE_LOQUET_" + k, "Levier du loquet %s de la porte du coffre : relevé, il tire le pêne" % mot, "[M] place et longueur ; [P] forme ; [E] manivelle", (16, 0, 0), densite=1.3))
        L.append(d_(g.T(R), "SOUTE_LOQUET_%s_GACHETTE" % k, "SOUTE_GACHETTE_" + k, "Gâchette du loquet %s : on l'enfonce pour libérer le levier" % mot, "[M] place ; [P] forme", (17, 0, 0), densite=1.3))
        u = extrusion(rect(.24, .56, .03, tx, -.52), -.035, .035, [rect(.105, .30, .05, tx, tz + .02)], "acier_nu").T(tra(0, .318, 0) @ G.rot("X", 90)); b = bloc([(.72, -.19), (1.74, -.19), (1.87, -.13), (1.87, .13), (1.74, .19), (1.16, .19), (1.10, .353), (.82, .353), (.72, .22)], -.90, -.75, .025, "acier_nu", bas=.025)
        L.append(d_((u + b).T(R), "SOUTE_PENE_%s_BARRE" % k, "SOUTE_PENE_" + k, "Pêne %s de la porte du coffre : barrette d'acier qui passe derrière la lèvre du cadre" % mot, "[V] fentes ; [E] forme", (10, 0, 0)))
    return L


# ================================================================== 4. compas a gaz
def embout(s):
    """rotule en plastique du compas, z = 0 au centre de la bille, le long de Z ; ouverte du cote s de X (la bille y entre), dos bombe de l'autre, retenue par un clip en fil d'acier."""
    p = bloc(rect(.71, .42, .17, .045, 0, 30), -.17, .17, .03, "plastique_noir", bas=.03, trous=[cercle(0, 0, .158, 12)]) + revolution([(-.05, 0), (-.05, .172), (.004, .172), (.024, .13), (.030, 0)], 12, "plastique_noir", seuil=50).T(tra(0, 0, -.17) @ G.rot("X", 180))
    p = p.T(np.array([[0, 0, float(s), 0], [0, float(s), 0, 0], [-1.0, 0, 0, 0], [0, 0, 0, 1]]) @ G.rot("Z", 180)); y = .222; x = -.186 * s
    return p + balaye([(.11 * s, -y, .09), (-.12 * s, -y, .09), (x * .97, -y * .86, .09), (x, -.12, .09), (x, .12, .09), (x * .97, y * .86, .09), (-.12 * s, y, .09), (.11 * s, y, .09)], .020, 5, "inox_poli")


def compas():
    L = []; P, Q = K.VERIN_PORTE, K.VERIN_CADRE; M = repere(P, Q - P, (0, 0, 1)); zc = 7.60                                                    # z = 0 a la rotule de porte ; le corps finit en zc
    def tour(prof, n): return revolution([q[:2] for q in prof], n, seuil=30, fins=[q[2] for q in prof[:-1]])
    n, a, pl_, g = "noir_satin", "visserie", "plastique_noir", "gris_boitier"
    prof = [(.38, 0, pl_), (.38, .15, pl_), (.44, .15, a), (.44, .175, a), (.52, .175, a), (.52, .13, a), (.60, .13, n), (.60, .165, n), (.63, .18, n), (.93, .18, a), (.93, .197, a), (.985, .197, n), (1.03, .225, n), (1.14, .272, n), (1.22, .285, n), (4.14, .285, g), (4.145, .297, g), (5.36, .297, g), (5.365, .285, n), (zc - .09, .285, n), (zc - .02, .26, n), (zc, .21, n), (zc, .135, n), (3.0, .135, n), (3.0, 0, n)]
    L.append(d_((embout(-1) + tour(prof, 20)).T(M), "SOUTE_COMPAS_CORPS", "SOUTE_VERIN_CORPS", "Corps du compas à gaz, côté porte : il tient la porte ouverte", "[M] LVYd, LVY1 : longueur, diamètre, bande d'étiquette grise ; [R] ; [E] détail de l'embout", (8, 0, 3)))
    t = "acier_phosphate"; prof = [(.38, 0, pl_), (.38, .15, pl_), (.44, .15, a), (.44, .175, a), (.52, .175, a), (.52, .13, a), (.57, .13, t), (.62, .118, t), (5.68, .118, t), (5.72, .09, t), (5.72, 0, t)]
    L.append(d_((embout(1) + tour(prof, 16)).T(repere(Q, P - Q, (0, 0, 1))), "SOUTE_COMPAS_TIGE", "SOUTE_VERIN_TIGE", "Tige noire du compas à gaz, articulée derrière la lèvre avant du cadre", "[M] LVY1 ; [E] détail de l'embout", (6, 0, 3)))
    # ferrure de porte : equerre claire posee sur la doublure, inclinee vers l'arriere ; dans LVYd elle depasse la rotule de 1 in
    p0, d0 = pied(P); N = KS.normale([p0])[0]; X = KS.point([p0], -.96)[0]; h = -.96 - d0; H = h + 1.2; Mp = repere(X, -N, (0, 0, 1)) @ tra(-.47, 0, 0) @ G.rot("Y", -9.5); q = (np.linalg.inv(Mp) @ [*P, 1])[:3]
    lug = np.array([[0, 0, 1.0, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]); Mo = repere(X, -N, (0, 0, 1)) @ tra(-.47, 0, .035)      # la platine reste a plat sur le panneau, la patte penche
    pl = bloc([(-.46, .02), (.46, .02), (.42, .22), (.29, h - .12), (.28, H - .20), (.17, H - .05), (.07, H), (-.07, H), (-.17, H - .05), (-.28, H - .20), (-.29, h - .12), (-.42, .22)], -.095, .095, .030, "alu_brosse", bas=.030).T(Mp @ lug)
    pl += bloc(rect(1.62, 1.46, .20, -.12, 0, 30), .0, .185, .035, "alu_brosse").T(Mo) + bloc(rect(.50, .98, .12, 0, 0, 45), .16, .33, .09, "alu_brosse").T(Mo) + somme([VIS6(.125, .17, .27).T(Mo @ tra(x, y, 0)) for x in (-.70, .47) for y in (-.50, .50)]) + ecrou_(.36, .14).T(Mp @ repere((-.090, q[1], q[2]), (-1, 0, 0)))
    e = float(q[0]); pl += rotule_male(P, (0, 0, -1), e - .02) + tige(.200, e - .080, .165, 12, "visserie", .02).T(repere(P, (0, 0, -1))); L.append(d_(pl, "SOUTE_COMPAS_FERRURE_PORTE", PO, "Ferrure du compas sur la porte : patte épaisse en alliage sur sa platine à quatre vis, rotule d'acier, à 80 mm du bord avant", "[M] LVYd : place, hauteur, inclinaison ; [E] épaisseur, platine, vis", (7, 0, 2)))
    w = Q + [0, 0, F.A_PAREFEU - .20 - Q[2]]; g = float(w[2] - Q[2]); z = g - .27                                                               # g : du feutre de la cloison a la rotule ; z : hauteur du bossage entre l'embase et la rotule
    f = (B.propre(G.six_pans(.40, .045, 0, "visserie", z0=.012)) + tige(-.02, .013, .27, 20, "visserie", .006)).T(repere(w, (0, 0, -1), (0, 1, 0))) + rotule_male(Q, (0, 0, 1), g - .05)
    if z > .05: f += tige(.06, z, .15, 14, "visserie", .02).T(repere(w, (0, 0, -1)))
    L.append(d_(f, "SOUTE_COMPAS_FERRURE_CADRE", FU, "Goujon à rotule du compas, vissé sur la cloison avant du coffre juste derrière la lèvre", "[M] LVY1, LVYd : place ; [E] forme : caché par l'embout sur les photos", (3, 0, 0))); return L


def rotule_male(p, d, l):
    """bille de rotule sur sa tige : bille centree en p, tige vers d, longue de l."""
    return revolution([(l, 0), (l, .075), (.13, .075), (.10, .105), (.045, .138), (-.045, .138), (-.10, .105), (-.135, .05), (-.135, 0)], 14, "acier_nu", seuil=50).T(repere(p, d))


# ================================================================== 5. compartiment : parois, plancher, plafond
FEUTRE = dict(atlas="T", densite=.6, detail="MOQUETTE")                           # feutre gris chine, albedo .185 [M] LVY1, yt900 : teinte et ombre cuites sur T a petite finesse, fibres du grain repete. La moquette commune (planche M) est trois fois trop sombre et brune
D_CUIR = .5                                                                       # vinyle des housses : meme finesse que le cuir de l'issue de secours (un seul carreau de grain par planche)
A_AV = F.A_PAREFEU - .20; Y_SOL, Y_BOSSE, X_DROITE, Y_PLAFOND = -13.30, -8.20, -20.0, 13.5                      # face feutree de la cloison avant ; plancher ; bosse au-dessus du caisson du train


def _conge(a, b, c, t0, t1, n=6):
    """coin b arrondi entre les branches vers a et vers c, sur les longueurs t0 et t1."""
    a, b, c = (np.asarray(q, float) for q in (a, b, c)); p, q = b + (a - b) / np.linalg.norm(a - b) * t0, b + (c - b) / np.linalg.norm(c - b) * t1; return [tuple((1 - k) ** 2 * p + 2 * k * (1 - k) * b + k * k * q) for k in np.linspace(0, 1, n)]


BOSSE = _conge((14, Y_SOL), (9.12, Y_SOL), (8.22, Y_BOSSE), .60, .80) + _conge((9.12, Y_SOL), (8.22, Y_BOSSE), (0, Y_BOSSE), 1.25, 1.35)      # flanc de la bosse [M] LVY1, coins arrondis
_yb = np.array([-9.0, 4.0]); _pa = np.polyfit(_yb, [K.bord(y, False) for y in _yb], 1)


def a_arriere(y): return np.polyval(_pa, y) + .145                                # paroi arriere feutree : un plan parallele au bord arriere de la porte


def x_peau(y, a, d):
    """abscisse x de la parallele a la peau (hauteur d) aux hauteurs y, a la station a."""
    P = S.point(np.radians(np.linspace(40, 122, 60)), np.full(60, float(a)), d); o = np.argsort(P[:, 1]); return np.interp(y, P[o, 1], P[o, 0])


RETRAIT_D = .30                                                                  # le dos des garnitures de droite reste a .30 sous la peau : elle se referme en haut a l'avant (x -19,9 a y 13,5, a -75,9), un bord droit a x fixe la traversait [M]


def x_droit(y, a, d=-RETRAIT_D, maxi=20.09):
    """abscisse (negative) du bord droit du compartiment aux hauteurs y, a la station a : le plan maxi, ramene vers l'interieur la ou la peau se referme."""
    return -np.minimum(maxi, x_peau(np.atleast_1d(np.asarray(y, float)), a, d))


def y_sol(x):
    """hauteur du plancher a l'abscisse x."""
    q = sorted(BOSSE); return np.interp(np.abs(x), [0] + [p[0] for p in q], [Y_BOSSE] + [p[1] for p in q])


def moquette(p, angle=60.0):
    """garniture de feutre : la face vue seulement."""
    p = ouvre(p); p.m = ["garniture_grise"] * len(p.f); p.angle = angle; return p


def parois():
    """Garnitures du coffre : feutre gris chine, une seule face ; le dos, contre la structure, n'est pas modelise."""
    L = []; g = lambda x: np.asarray(x, float); dos = ("cuivre", "cuivre")
    # paroi avant
    bas = [(x - .06 * (x > 7.2), y - .08) for x, y in BOSSE]; bas = bas + [(-x, y) for x, y in bas[::-1]]; yl = np.array([Y_SOL - .08, -11.5, -9, -6.5, -4, -1.5, 1, 3.5, 6, 8.0]); xl = x_peau(yl, A_AV, -1.1)
    C = np.array([(-20.08, 8.0), (-20.08, Y_SOL - .08)] + bas[::-1] + list(zip(xl, yl))); P, tr, _, _ = T.triangule(C, [], (9.0, 9.0)); p = Piece().ajoute(np.c_[P, np.full(len(P), A_AV)], [tuple(int(i) for i in q)[::-1] for q in tr], [[tuple(P[int(i)]) for i in q[::-1]] for q in tr], "garniture_grise"); p.angle = 60.0; p.sens = True
    L.append(d_(p, "SOUTE_PAROI_AVANT", FU, "Paroi avant du coffre, garnie de feutre gris, contre la cloison pare-feu", "[V] LVY1 garniture ; [O] place", (0, 0, 5), ouvert=1, **FEUTRE))
    yh = np.array([7.95, 9, 10, 11, 12, 13, Y_PLAFOND + .05]); xh = x_peau(yh, A_AV, -1.1); yd = np.array([Y_PLAFOND + .05, 13.2, 12.8, 12.3, 11.6]); p = ouvre(extrusion(list(zip(x_droit(yd, F.A_PAREFEU - .11, maxi=20.08), yd)) + [(-20.08, 7.95)] + list(zip(xh, yh)), A_AV + .03, F.A_PAREFEU - .11, fin="interieur_noir"), vers=(0, 0, 1))
    L.append(d_(p, "SOUTE_PAROI_AVANT_HAUT", FU, "Haut de la cloison avant, peint en noir au-dessus de la tablette", "[E]", (0, 0, 5), densite=.2, ouvert=1))
    # paroi arriere : part du retour du cadre et s'evase jusqu'a son plan
    t = g([0, .10, .24, .40, .56, .72, .86, 1]); col = [(-.97, .48), (-1.35, .37), (-2.0, .22), (-3.0, .145)]; xs = [15.6] + [x for x, _ in BOSSE[::2]] + [-x for x, _ in BOSSE[::-2]] + [-14.5, -20.08]; A = np.zeros((len(t), len(col) + len(xs), 3))
    for j, (d, e) in enumerate(col): y = Y_SOL - .08 + t * (Y_PLAFOND + .05 - Y_SOL + .08); x = np.concatenate([x_peau(y[k:k + 1], a_arriere(y[k]), d) for k in range(len(y))]); A[:, j] = np.stack([x, y, a_arriere(y) - .145 + e], 1)
    for j, x in enumerate(xs): b = float(y_sol(x)) - .08; y = b + t * (Y_PLAFOND + .05 - b); A[:, len(col) + j] = np.stack([np.full(len(t), x), y, a_arriere(y)], 1)
    L.append(d_(moquette(nappe(A, A - [0, 0, .09], "moquette", *dos)), "SOUTE_PAROI_ARRIERE", FU, "Paroi arrière du coffre, garnie de feutre gris, évasée derrière la lèvre du cadre", "[V] LVYd, LVY1", (0, 0, -5), ouvert=1, **FEUTRE))
    # plancher : bas de chaque cote, bosse carenee sur le caisson du train
    x0 = float(x_peau(np.array([Y_SOL]), -84.0, -1.06)[0]); pr = [(x0, Y_SOL)] + BOSSE + [(-x, y) for x, y in BOSSE[::-1]] + [(X_DROITE - .08, Y_SOL)]; q = g(pr); r = q - [0, .12]
    M = lambda c: np.stack([np.c_[c, A_AV + .05 + f * (a_arriere(c[:, 1]) - .05 - A_AV - .05)] for f in (0, 1)], 1); L.append(d_(moquette(nappe(M(q), M(r), "moquette", *dos)), "SOUTE_PLANCHER", FU, "Plancher du coffre, avec la bosse centrale qui coiffe le caisson du train avant", "[M] LVY1 hauteurs ; [E] flancs de la bosse", (0, -6, 0), ouvert=1, **FEUTRE))
    # bordure : bande tissee cousue sur la tranche du feutre, tout le long de l'ouverture
    s = [(0, .0), (.02, .055), (.15, .075), (.28, .055), (.30, 0)]; s = [(x - .15, h) for x, h in s]; k = [i for i in range(len(t)) if A[i, 0, 1] < 7.3]; ar = np.array([A[i, 0] + .5 * RB._n(A[i, 1] - A[i, 0]) * .30 for i in k]); av = np.stack([xl[1:-1] - .16, yl[1:-1], np.full(len(yl) - 2, A_AV)], 1); so = np.array([(x0 - .16, Y_SOL, A_AV + .1 + f * (float(a_arriere(Y_SOL)) - A_AV - .3)) for f in (0, .5, 1)])
    p = RB.ruban(ar, (.25, 0, 1.0), "passepoil_sombre", section=s) + RB.ruban(av, (0, 0, -1.0), "passepoil_sombre", section=s) + RB.ruban(so, (0, 1.0, 0), "passepoil_sombre", section=s)
    c2 = np.r_[[(x0 - .20, Y_SOL)], q[1:-1]]; w = np.gradient(c2, axis=0); w /= np.linalg.norm(w, axis=1, keepdims=True); w = np.stack([w[:, 1], -w[:, 0]], 1); w *= np.sign(w[:, 1:].sum()); u8 = c2[(c2[:, 0] > -9.6)]; w = w[(c2[:, 0] > -9.6)]; ro = [(.085 * math.sin(math.radians(b)), .085 * math.cos(math.radians(b)) - .02) for b in (-95, 0, 95)]      # galons au pied des parois et le long des aretes de la bosse
    p += RB.ruban(np.c_[u8 + .03 * w, a_arriere(u8[:, 1]) + .03], np.c_[w, np.ones(len(w))], "passepoil_sombre", section=ro) + RB.ruban(np.c_[u8 + .03 * w, np.full(len(w), A_AV - .03)], np.c_[w, -np.ones(len(w))], "passepoil_sombre", section=ro)
    b0 = np.array(BOSSE); k = len(b0) // 2; m0, m1 = k // 2, k + k // 2; d0 = np.gradient(b0, axis=0); d0 /= np.linalg.norm(d0, axis=1, keepdims=True); d0 = np.stack([-d0[:, 1], d0[:, 0]], 1); d0 *= np.sign(d0[-1, 1])
    for i in (m0, m1): p += RB.ruban(np.array([(b0[i, 0], b0[i, 1], A_AV - .12 + f * (float(a_arriere(b0[i, 1])) - A_AV + .24)) for f in (0, .5, 1)]), np.c_[np.tile(d0[i], (3, 1)), np.zeros(3)], "passepoil_sombre", section=[(-.17, -.02), (-.13, .035), (0, .050), (.13, .035), (.17, -.02)])
    L.append(d_(p, "SOUTE_MOQUETTE_BORD", FU, "Galon tissé du feutre : ouverture, pied des parois, arêtes de la bosse", "[V] LVY1 ouverture ; [E] largeur, pied des parois et arêtes", (3, 0, 0), atlas="R", ouvert=1))
    # paroi droite et plafond sombre
    y = np.array([Y_SOL - .08, 4.5, 11.2, 12.3, 13.0, Y_PLAFOND + .05]); f = np.array([0, .3, .62, 1]); A = np.stack([A_AV + .05 + f * (float(a_arriere(v)) - .06 - A_AV - .05) for v in y], 1)      # paroi droite : plane, puis inclinee en haut le long de la peau
    X = lambda d, m: np.stack([x_droit(y, A[i, -1], d, m) for i in range(len(f))]); G0, G1 = (np.stack([x, np.broadcast_to(y, x.shape), A], 2) for x in (X(-RETRAIT_D - .09, -X_DROITE), X(-RETRAIT_D, -X_DROITE + .09))); L.append(d_(moquette(nappe(G0, G1, "moquette", *dos)), "SOUTE_FOND", FU, "Paroi droite du coffre, garnie de feutre, derrière le panneau vissé du flanc droit", "[E] place", (-5, 4, 0), densite=.3, ouvert=1))
    x0, x1 = (float(x_peau(np.array([Y_PLAFOND]), a, -.9)[0]) for a in (-76, -92)); ar = .06 - float(a_arriere(Y_PLAFOND)); ad = [-75.9, -77.0, -78.0, -79.0, -80.0, -81.5, -84.0]; p = extrusion([(x0, 75.9), (x1, ar), (-20.08, ar)] + [(float(x_droit(Y_PLAFOND + .09, a, maxi=20.08)[0]), -a) for a in ad[::-1]], 0, .09, fin="interieur_noir").T(np.array([[1.0, 0, 0, 0], [0, 0, 1, Y_PLAFOND], [0, -1, 0, 0], [0, 0, 0, 1]])); L.append(d_(ouvre(p, vers=(0, 1, 0)), "SOUTE_PLAFOND", FU, "Plafond sombre du coffre, au-dessus du coffret électrique", "[E]", (0, 6, 0), densite=.2, ouvert=1)); return L


# ================================================================== 6. tablette perforee et appareillage electrique
Y_TAB, X_TAB, A_TAB, A_LEVRE = 7.68, (13.36, -8.5), (-76.10, -90.05), -89.52       # dessous de la tablette, bord cote porte et fond, bords avant et arriere, bout de la levre : recoupement LVYd et LVY1 [M]
INCL = np.array([[1.0, 0, 0, 0], [0, 1, .0135, .0135 * 89.2], [0, 0, 1, 0], [0, 0, 0, 1]])      # la tablette monte legerement vers l'avant [M]
PERFORE = [("coffre_trous_av", (12.82, -.39, -78.32, -81.44)), ("coffre_trous_ar", (12.82, -.39, -84.70, -88.95))]        # zones perforees (x, x, a, a) [M] : tout est noir au-dessus et l'oeil d'un homme debout est plus haut que la tablette, les trous sont donc dessines
VIDES = [[(-1.1, -78.50), (-1.1, -80.30), (-6.3, -80.70), (-6.3, -78.10)], [(-1.1, -85.37), (-1.1, -88.24), (-6.3, -88.84), (-6.3, -84.77)]]      # ouvertures sombres en trapeze [M]


def tablette():
    L = []; V = [adouci(v, .38, 22.5) for v in VIDES]; T_ = V; C = [(X_TAB[0], A_TAB[0]), (X_TAB[0], A_LEVRE), (11.75, A_TAB[1]), (X_TAB[1], A_TAB[1]), (X_TAB[1], A_TAB[0])]
    P, tr, _, _ = T.triangule(np.array(C), [np.array(t) for t in T_], (60, 60)); p = Piece().ajoute(np.c_[P[:, 0], np.full(len(P), Y_TAB), P[:, 1]], [tuple(t) for t in tr], [[tuple(P[i]) for i in t] for t in tr], "plenum_beige"); L.append(d_(garde_sens(p.T(INCL)), "SOUTE_TABLETTE", FU, "Tablette de tôle au plafond du coffre : deux zones perforées et deux ouvertures, sous le coffret électrique", "[M] LVYd, LVY1", (0, -4, 0), densite=.5, ouvert=1))
    # bords, raidisseurs et pattes : solides poses sur la tole
    b = lambda x, y, a, fin="plenum_beige", c=.015: B.bloc([(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])], a[0], a[1], c, fin, bas=c); x0, x1 = X_TAB; a0, a1 = A_TAB
    p = Piece(); p += b((x0 - .05, x0 + .02), (Y_TAB - .11, Y_TAB + .34), (A_LEVRE - .02, a0), "soute_blanc") + b((x1 - .05, 11.72), (Y_TAB - .02, Y_TAB + .34), (a1 - .05, a1 + .02)) + somme([b((x0 - .06, x0 + .03), (Y_TAB + .26, Y_TAB + .86), (a - .24, a + .24), "soute_blanc") for a in (-76.55, -81.1, -87.9)])
    for a, w, h in ((-82.75, 1.10, .17), (-81.78, .16, .07), (-83.72, .16, .07)): p += enveloppe_prisme([(a - w / 2, Y_TAB + .02), (a - w / 2, Y_TAB - .015), (a - w / 2 + h * .8, Y_TAB - h), (a + w / 2 - h * .8, Y_TAB - h), (a + w / 2, Y_TAB - .015), (a + w / 2, Y_TAB + .02)], x1 + .3, x0 - .05, "plenum_beige")
    for v in V: p += couronne(T.direct(np.array(v)) * [1, -1], T.decale(T.direct(np.array(v)), -.13) * [1, -1], 0, .06, "plenum_beige").T(np.array([[1.0, 0, 0, 0], [0, 0, 1, Y_TAB - .045], [0, -1, 0, 0], [0, 0, 0, 1]]))
    p += somme([b((x - .6, x + .6), (Y_TAB + .02, Y_TAB + .10), (float(a_arriere(Y_TAB)) - .02, a1 + .01)) for x in (8.8, -4.5)]); p += somme([b((6.015, 6.415), (Y_TAB - .04, Y_TAB + .02), z, 'alu_brut', .01) for z in ((-81.60, -78.15), (-89.10, -84.50))])
    L.append(d_(p.T(INCL), "SOUTE_TABLETTE_BORDS", FU, "Bords pliés, raidisseurs et pattes de fixation de la tablette", "[M] LVYd, LVY1 ; [E] attaches arrière", (0, -4, 0), densite=.7))
    q = lambda x, y, a: (INCL @ np.array([x, y, a, 1.0]))[:3]; r = [(q(6.215, Y_TAB - .043, a), (0, -1, 0)) for a in np.r_[np.linspace(-78.5, -81.25, 4), np.linspace(-84.85, -88.75, 6)]] + [(q(x, Y_TAB - .173, -82.75 + s * .30), (0, -1, 0)) for x in (12.2, 7.4, 2.6, -2.2, -7.0) for s in (-1, 1)]
    L.append(d_(tetes(r, .20, "rivets"), "SOUTE_TABLETTE_RIVETS", FU, "Rivets de la tablette", "[V] LVYd, ligne de points clairs ; [E] raidisseur", (0, -4.5, 0), atlas="U", ouvert=1))
    p = B.bloc([(-4.7, -89.3), (12.9, -89.3), (12.9, -78.0), (-4.7, -78.0)], 0, .05, .01, "noir_mat").T(np.array([[1.0, 0, 0, 0], [0, 0, 1, Y_TAB + .42], [0, 1, 0, 0], [0, 0, 0, 1]])).T(INCL); q = bloc(rect(17.0, 10.4, .35, 4.2, -83.6), 0, 3.6, .12, "noir_satin", bas=.12).T(np.array([[1.0, 0, 0, 0], [0, 0, 1, 8.95], [0, 1, 0, 0], [0, 0, 0, 1]])); elec = p + q
    # connecteurs blancs, tringle, faisceaux
    p = Piece()
    for c, d, f1, f2 in (((13.05, 9.18, -80.76), (.39, .57, -.72), "plastique_blanc", "plastique_blanc"), ((12.95, 9.06, -83.68), (.73, .68, -.08), "gris_boitier", "plastique_blanc"), ((12.95, 8.91, -85.50), (.87, .15, -.46), "plastique_blanc", "plastique_blanc")):
        M = repere(c, d); p += revolution([(-.30, 0), (-.30, .27), (.06, .29), (.08, .22), (.14, .22)], 9, "nickel").T(M) + revolution([(.13, .25), (.98, .26), (1.05, .23), (1.05, .17), (.86, .15), (.86, 0)], 11, "plastique_blanc", fins=[f1] + [f2] * 4).T(M)
    for c, d, Q in (((13.05, 9.18, -80.76), (.39, .57, -.72), [(12.55, 8.52, -80.02), (11.8, 8.36, -79.7), (10.6, 8.34, -79.9)]), ((12.95, 9.06, -83.68), (.73, .68, -.08), [(12.2, 8.46, -83.62), (11.4, 8.34, -83.5), (10.2, 8.33, -83.2)]), ((12.95, 8.91, -85.50), (.87, .15, -.46), [(12.05, 8.66, -84.98), (11.3, 8.42, -84.6), (10.2, 8.33, -84.2)])):
        g = B.norme(np.array(d)); e = np.array(c) - .26 * g; P = np.array(souple([e, e - .34 * g] + Q, .55)); p += balaye(P[::2] if len(P) % 2 else np.r_[P[:-1:2], P[-1:]], .125, 5, "gaine_noire") + revolution([(-.30, 0), (-.30, .15), (.05, .23), (.05, 0)], 7, "noir_satin").T(repere(e, g)) + revolution([(-.15, .120), (-.15, .146), (.15, .146), (.15, .120)], 6, "cable_blanc").T(repere(.5 * (P[2] + P[3]), P[3] - P[2]))
    M = repere((13.10, Y_TAB + .08, -86.95), (0, 1, -.188), (1, 0, 0)); p += tige(0, 5.80, .11, 8, "soute_kaki").T(M) + revolution([(0, 0), (0, .30), (.10, .30), (.16, .16), (.16, 0)], 10, "soute_kaki").T(M); elec += p      # tringle : du dessus de la tablette au plafond
    p = Piece(); W4 = ((-.08, 0), (.06, .10), (.33, .02), (.45, .13)); T4 = lambda dy, da: [(16.75, 9.42 + dy, A_AV - .28), (15.6, 8.96 + dy, -77.39 + da), (14.6, 8.55 + dy, -78.85 + da), (13.95, 8.36 + dy, -79.85 + da), (13.32, 8.20 + max(0.0, dy) * .55, -80.88 + da), (12.8, 7.99 + max(0.0, dy) * .55, -81.6 + da), (11.9, 7.96 + max(0.0, dy) * .55, -82.6 + da)]
    for dy, da in W4: p += B.cable(T4(dy, da), .085, 4, "cable_blanc", 1.6)
    p += revolution([(-.02, 0), (-.02, .56), (.09, .56), (.11, .44), (.40, .42), (.44, .36), (.44, 0)], 12, "nickel", seuil=40).T(repere((16.75, 9.61, A_AV + .03), (0, 0, -1), (0, 1, 0)))      # passe-cloison du faisceau
    A4 = [np.array(souple([np.array(q) for q in T4(.19, .06)], .5))]
    for f in (.22, .52): a = A4[0]; i = int(f * len(a)); p += revolution([(-.09, .375), (-.09, .425), (.09, .425), (.09, .375)], 8, "noir_satin", ferme=True).T(repere(a[i], a[i + 1] - a[i - 1], (0, 1, 0)))
    for c, d, Q in (((13.05, 9.18, -80.76), (.39, .57, -.72), [(13.98, 9.98, -82.10), (13.85, 9.20, -82.55), (13.42, 8.50, -82.05), (12.98, 8.32, -81.45), (12.3, 8.30, -81.9)]), ((12.95, 9.06, -83.68), (.73, .68, -.08), [(14.10, 10.06, -83.78), (14.15, 9.30, -83.30), (13.52, 8.42, -82.85), (12.95, 8.26, -82.35), (12.2, 8.24, -82.5)]), ((12.95, 8.91, -85.50), (.87, .15, -.46), [(14.25, 8.98, -86.12), (14.15, 8.52, -85.40), (13.55, 8.25, -84.30), (13.00, 8.20, -83.30), (12.2, 8.20, -83.0)])):
        g = B.norme(np.array(d)); e = np.array(c); p += B.cable([e + .80 * g, e + 1.12 * g] + Q, .115, 5, "gaine_noire", .95) + revolution([(.0, .22), (.0, .19), (.10, .17), (.30, .135), (.30, .10)], 7, "noir_satin").T(repere(e + 1.0 * g, g))      # le cable de chaque fiche rejoint le faisceau blanc et passe sous le coffret
    af = float(a_arriere(8.55)); pc = np.array([20.15, 8.55, af])                                       # les deux fils du contact de porte et du plafonnier : du bandeau a la paroi arriere
    for x, da in ((22.75, 0.0), (22.35, .22)): p += B.cable([(x, 7.44, -87.75 + da), (x - .10, 7.78, -87.95 + da), (x - .75, 8.12, -88.45 + da), (20.95 - .3 * da, 8.34 + .3 * da, -89.35 + da), (20.25 + .4 * da, 8.50 + .4 * da, af + .75), (20.15 + .4 * da, 8.50 + .4 * da, af - .02)], .050, 4, "cable_blanc", 1.1) + revolution([(0, 0), (0, .13), (.10, .12), (.16, .06), (.16, 0)], 6, "noir_satin").T(repere((x, 7.42, -87.75 + da), (0, 1, 0), (1, 0, 0)))
    p += revolution([(-.02, 0), (-.02, .32), (.06, .32), (.09, .27), (.16, .24), (.16, 0)], 12, "caoutchouc_noir", seuil=40).T(repere(pc + [.04, .0, 0], (0, 0, 1), (0, 1, 0)))
    s = oriente(elec + p); s.sens = True; L.append(d_(s, "SOUTE_ELEC", FU, "Coffret électrique au-dessus de la tablette, avec ses trois fiches, sa tringle et son faisceau de fils blancs qui sort par un passe-cloison", "[M] LVYd places des connecteurs, de la tringle et des fils ; [O] coffret au manuel ; [E] forme du coffret, nature des connecteurs", (0, 5, 0), densite=.45, ouvert=1))
    # coffret creme de la cloison avant
    M = repere((21.60, -1.85, A_AV + .01), (0, 0, -1), (-1, 0, 0)); p = bloc(rect(2.62, 5.42, .10), 0, 1.02, .03, "garniture_claire") + bloc(rect(2.70, 5.50, .13), 1.00, 1.26, .05, "garniture_claire", bas=.02); L.append(d_(p.T(M), "SOUTE_COFFRET_CREME", FU, "Coffret crème vertical sur la cloison avant, près de la porte", "[M] LVY1 ; [E] fonction inconnue", (2, 0, -3), densite=.7)); L.append(d_(tetes([((M @ [x, y, 1.262, 1])[:3], (0, 0, -1)) for x in (-1.10, 1.10) for y in (-2.50, 2.50)], .23), "SOUTE_COFFRET_VIS", FU, "Quatre vis du couvercle du coffret crème", "[E]", (2, 0, -3.5), atlas="U", ouvert=1)); return L


def enveloppe_prisme(c, x0, x1, fin):
    """prisme de section c (a, y), de x0 a x1."""
    return extrusion(c, x0, x1, fin=fin).T(np.array([[0, 0, 1.0, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]]))


# ================================================================== 7. arrimage et objets ranges
Y_BAR, A_BAR = 4.15, -77.00                                                       # axe de la barre de remorquage, couchee le long de la cloison avant [M] LVY1
XYA = lambda x, y, a: np.array([[1.0, 0, 0, x], [0, 1, 0, y], [0, 0, 1, a], [0, 0, 0, 1]])
SOL = lambda y, a=0.0: np.array([[1.0, 0, 0, 0], [0, 0, -1, y], [0, 1, 0, a], [0, 0, 0, 1]])                      # repere couche : X = x, Y = a, Z vers le bas


def anneau_brise(p, n, R, r=.036, m=14): return G.tore(0, R, r, m, 4, "inox_poli").T(repere(p, n))


def arrimage():
    L = []; p = Piece(); an = G.tore(0, .47, .075, 14, 4, "inox"); pl = ouvre(bloc(rect(1.15, .92, .22, pas=45), .0, .07, .02, "inox"), vers=(0, 0, -1.0)) + ouvre(bloc(rect(.42, .30, .05, pas=90), .04, .22, .03, "inox"), vers=(0, 0, -1.0)); vi = VIS6(.10, .05, .13); pl += somme([vi.T(tra(x, 0, 0)) for x in (-.42, .42)])
    PTS = [(20.6, -79.6), (20.6, -88.4), (-11.6, -79.6), (-11.6, -88.4)]
    for x, a in PTS: M = repere((x, Y_SOL, a), (0, 1, 0), (0, 0, 1)); s = 1 if x > 0 else -1; p += pl.T(M) + an.T(repere((x + s * .32, Y_SOL + .22, a), (-s * .30, 1, 0), (0, 0, 1)))
    ann = p
    p = Piece(); s = Piece(); sp = Piece(); lg = [(-.5, 0), (-.488, .05), (.488, .05), (.5, 0)]
    for a, ph in ((-79.6, .4), (-88.4, 2.1)):
        plat_ = lambda x: Y_SOL + .03 + .055 * (1 + np.sin(1.7 * x + ph)) * np.clip((19.9 - np.abs(x)) / 1.2, 0, 1) * np.clip((np.abs(x) - 9.75) / .6, 0, 1); b = np.array(BOSSE); w = np.gradient(b, axis=0); w /= np.linalg.norm(w, axis=1, keepdims=True); b = b + .03 * np.stack([w[:, 1], -w[:, 0]], 1); x = np.linspace(19.7, 10.4, 9); q = np.r_[np.c_[x, plat_(x)], b, b[::-1] * [-1, 1], [(-10.4, plat_(-10.4)), (-10.95, plat_(-10.95))]]; y = q[:, 1]; x = q[:, 0]
        bo = lambda sx, xa: [(xa + sx * (.10 + .15 * math.sin(math.radians(w))), Y_SOL + .24 + .145 * math.cos(math.radians(w))) for w in (-125, -85, -45, -5, 35, 75, 115, 150)]      # la sangle fait le tour de l'anneau et revient, cousue sur elle-meme
        q = np.r_[[(18.35, Y_SOL + .235), (19.2, Y_SOL + .225)], np.array(bo(1, 20.30)), [(20.05, Y_SOL + .055)], q, [(-11.12, Y_SOL + .055)], np.array(bo(-1, -11.32))[::-1], [(-10.6, Y_SOL + .225), (-9.95, Y_SOL + .235)]]; d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([d[:, 1], -d[:, 0]], 1); m = len(q)
        for i0, i1, t in ((9, m - 9, 0), (0, 10, 1), (m - 10, m, 1)):      # brin du dessous : sa face du dessus ; boucles et brins cousus : leur face du dehors, qui est l'autre cote de la meme sangle
            k = slice(i0, i1); r = RB.ruban(np.c_[q[k] + .05 * t * n[k], np.full(i1 - i0, a)], np.c_[n[k] * (1 - 2 * t), np.zeros(i1 - i0)], "sangle_sombre", section=lg); z = r.v.reshape(-1, 4, 3); z[..., 2] = a + np.sign(z[..., 2] - a) * np.array([.5, .488, .488, .5]); s += r      # largeur vraie partout : RB.ruban elargit les coudes
        for w_ in (-.36, .36): k = slice(10, 9 + 9 + 13); z = q[k]; sp += RB.ruban(np.c_[z + .054 * n[k], np.full(len(z), a + w_)], np.c_[n[k], np.zeros(len(z))], "couture_claire")
        xk = 15.65; yk = float(plat_(xk)); M = repere((xk, yk + .03, a), (0, 1, 0), (-1, 0, 0)); p += ouvre(bloc(rect(1.62, 1.36, .12, pas=45), 0, .10, .03, "alu_brosse"), vers=(0, 0, -1.0)).T(M) + bloc(rect(1.18, 1.00, .10, .13, 0, 45), .20, .31, .05, "noir_satin").T(M) + somme([bloc([(-.34, w * .59 - .05), (.36, w * .59 - .05), (.36, w * .59 + .05), (-.34, w * .59 + .05)], .08, .30, .02, "alu_brosse").T(M) for w in (-1, 1)]) + tige(-.62, .62, .07, 10, "acier_nu", .015).T(M @ tra(-.12, 0, .19) @ G.rot("X", 90)) + somme([bloc([(x_ - .025, -.40), (x_ + .025, -.40), (x_ + .025, .40), (x_ - .025, .40)], .30, .335, .012, "noir_satin").T(M) for x_ in (.36, .46, .56)])      # boucle a came : semelle, joues, axe, levier strie
    L.append(d_(sp, "SOUTE_SANGLES_COUTURE", FU, "Surpiqûres claires des sangles d'arrimage", "[E]", (0, 5.2, 0), atlas="U", ouvert=1))
    L.append(d_(s, "SOUTE_SANGLES", FU, "Deux sangles d'arrimage tissées, passées dans les anneaux et cousues, par-dessus la bosse", "[R] présence ; [E] tracé et couleur", (0, 5, 0), atlas="R", ouvert=1))
    p = oriente(ann + p); p.sens = True; L.append(d_(p, "SOUTE_ARRIMAGE", FU, "Quatre anneaux d'arrimage vissés dans le plancher et les boucles à came des deux sangles", "[R] présence ; [E] forme, places", (0, 5, 0), ouvert=1)); return L


def remorquage():
    """barre de remorquage du train avant, relue sur LVY1 agrandie sept fois : etrier (ame plate et deux bras) tourne vers la porte, rouleau noir entre les bras, tube emmanche derriere l'ame par deux goussets, bague blanche, goupille chromee a tete creuse, poignee en T."""
    L = []; c = C_; y, a = Y_BAR, A_BAR; X = lambda x: x - .55; cyl = lambda x0, x1, r, ch=.03: c.cylindre((X(x0), y, a), (X(x1), y, a), r, ch); bras = adouci([(X(21.92), -.475), (X(24.52), -.475), (X(24.52), .475), (X(21.92), .475)], [.05, .46, .46, .05], 22)
    f = c.union(c.pave(XYA(X(22.05), y, a + .06), .30, 4.48, .95, .05), *[c.prisme(bras, SOL(y + s * 2.08, a + .09), -.16, .16, .05) for s in (-1, 1)], r=.09); f = c.union(f, *[c.prisme([(X(22.0), s * .60), (X(22.0), s * 1.52), (X(21.7), s * 1.50), (X(18.0), s * .92), (X(18.0), s * .60)][::s], XYA(0, y, a), -.15, .15, .04) for s in (-1, 1)], r=.06); f = c.moins(f, cyl(21.6, 17.5, .86, 0), r=.03)
    L.append(d_(soude(c.coule(f, (X(18.8), y - 2.5, a - 1.0), (X(25.05), y + 2.5, a + 1.0), "SOUTE_BARRE_FOURCHE", 1300, "rouge_peint", pas=.05, directions=[(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)])), "SOUTE_BARRE_FOURCHE", FU, "Étrier rouge de la barre de remorquage du train avant, avec ses deux goussets", "[M] LVY1 : forme, hauteur, place", (0, 0, -8)))
    M = repere((0, y, a), (1, 0, 0), (0, 1, 0)); p = revolution([(X(9.9), 0), (X(9.9), .86), (X(21.35), .86), (X(21.40), .82), (X(21.40), .72), (X(21.36), .69), (X(18.6), .69), (X(18.6), 0)], 20, "rouge_peint", fins=["rouge_peint"] * 5 + ["noir_mat"] * 2).T(M) + revolution([(X(-3.6), 0), (X(-3.6), .78), (X(10.3), .78), (X(10.3), 0)], 18, "rouge_peint").T(M) + tige(-5.14, 2.78, .40, 14, "rouge_peint", .06).T(repere((X(-3.6), y, a), (0, 1, 0), (1, 0, 0)))
    barre = p
    V = lambda x, i=0.0: repere((X(x), y, a), (0, 1, math.tan(math.radians(-i))), (1, 0, 0)); p = revolution([(X(19.42), .85), (X(19.42), .92), (X(19.47), .965), (X(20.72), .965), (X(20.78), .92), (X(20.78), .85)], 20, "plastique_blanc").T(M) + revolution([(X(10.24), .77), (X(10.24), .90), (X(10.38), .90), (X(10.38), .77)], 18, "inox_poli").T(M)
    p += revolution([(-1.42, 0), (-1.42, .12), (-1.34, .16), (-1.10, .10), (1.02, .10), (1.02, .22), (1.08, .30), (1.94, .30), (2.0, .26), (2.0, .21), (1.45, .19), (1.45, 0)], 12, "chrome", seuil=30).T(V(17.6, 6)) + revolution([(-1.34, 0), (-1.34, .10), (1.56, .10), (1.62, .06), (1.62, 0)], 10, "chrome").T(V(.6))
    p += revolution([(-2.64, 0), (-2.64, .26), (-2.58, .31), (-2.24, .31), (-2.24, .14), (2.24, .14), (2.24, .20), (2.40, .20), (2.46, .14), (2.46, 0)], 12, "chrome", seuil=30).T(tra(0, 0, .10) @ V(24.06)) + anneau_brise((X(21.6), y + 2.46, a - .12), (.45, 1, .25), .38) + anneau_brise((X(22.40), y - 2.13, a - .42), (.10, 1, .12), .46) + anneau_brise((X(21.95), y - 2.17, a - .66), (-.15, 1, .10), .27)
    barre += p; s = revolution([(-1.88, .12), (-1.88, .38), (-1.82, .435), (1.82, .435), (1.88, .38), (1.88, .12)], 18, "caoutchouc_noir").T(tra(0, 0, .10) @ V(24.06))
    s += B.cable([(24.06, y + .37, a + .13), (24.07, y - .22, a - .18), (24.0, y - .85, a - .44), (23.66, y - 1.45, a - .60), (23.32, y - 1.95, a - .56), (23.30, y - 2.41, a - .32), (23.35, y - 2.65, a - .06), (23.48, y - 2.67, a + .02)], .045, 6, "inox", .34) + B.cable([(24.06, y + .37, a + .13), (24.07, y + .20, a + .22), (24.07, y - .02, a + .10), (24.08, y - .26, a - .18)], .045, 6, "inox", .3) + B.cable([(22.15, y - 2.33, a - .32), (22.10, y - 2.85, a - .22), (22.10, y - 3.15, a + .05), (22.15, .945, a + .55)], .035, 6, "couture_claire", .5)      # filin de l'axe, sa boucle, cordelette blanche
    for x, r in ((12.2, .86), (1.6, .78)): s += revolution([(-.42, r - .02), (-.42, r + .08), (-.38, r + .11), (.38, r + .11), (.42, r + .08), (.42, r - .02)], 14, "caoutchouc_noir").T(repere((x, y, a), (1, 0, 0), (0, 1, 0))) + bloc(rect(.80, 1.10, .1, pas=90), -.03, A_AV - a - r - .04, .04, "alu_brut").T(repere((x, y, A_AV + .02), (0, 0, -1), (1, 0, 0)))
    s = oriente(barre + s); s.sens = True; L.append(d_(s, "SOUTE_BARRE_TUBE", FU, "Tube télescopique et poignée en T de la barre de remorquage ; bague blanche, goupilles chromées, rouleau noir, cordelettes et brides", "[M] LVY1 longueur, diamètre, bague, goupilles ; [E] brides", (0, 0, -8), ouvert=1)); return L


def devant(o, P):
    """premier point de l'objet rencontre en venant de la porte (vers -x), a chaque (y, a) de la ligne P ; la profondeur est lissee : une couture passe d'une crete a l'autre."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    me = o.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) / .0254; t = BVHTree.FromPolygons(np.c_[co[:, 0], co[:, 2], -co[:, 1]].tolist(), [tuple(f.vertices) for f in me.polygons])
    h = [t.ray_cast(Vector((6.0, p[1], p[2])), Vector((-1, 0, 0)))[0] for p in P]; Q = np.array([list(q) for q in h if q is not None and q[0] > -2.2])
    for _ in range(6): Q[1:-1, 0] = .5 * Q[1:-1, 0] + .25 * (Q[:-2, 0] + Q[2:, 0])
    return Q


def housses():
    """housse de vinyle rouge, souple, posee debout sur la bosse du plancher : dessus arrondi, coin haut arriere pointu, un grand pli oblique et des plis verticaux au milieu (LVY1 agrandie sept fois) ; une seconde derriere."""
    c = C_; M = np.array([[0, 0, 1.0, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1]]); yb = Y_BOSSE - .03
    u = adouci([(76.62, yb), (76.62, -5.4), (77.25, -2.3), (78.05, -.36), (80.0, .42), (82.1, .84), (84.0, .80), (86.22, .02), (85.80, -2.5), (85.42, -5.0), (85.2, yb)], [.4, 3, 3, .9, 3, 4, 3, .10, 4, 4, .5], 14); v = adouci([(78.0, yb), (77.9, -.4), (79.1, 1.3), (80.9, 2.15), (82.9, 2.5), (84.5, 1.7), (85.6, .2), (86.0, -2.0), (85.7, yb)], [.4, 1.5, 2.5, 3, 1.6, 2.5, 2, 2, .5], 14); f = c.prisme(u, M, -4.15, -.35, .95); g = c.prisme(v, M, -8.4, -3.8, 1.2)

    def h(P):
        x, y, a = P[:, 0], P[:, 1], P[:, 2]; w = np.clip((x + 2.4) / 1.5, 0, 1); b = .50 * np.exp(-((a + 81.0) / 3.3) ** 2 - ((y + 3.6) / 3.4) ** 2); w = w * np.clip((y - yb) / .9, 0, 1); m = np.exp(-((a + 81.0) / 2.1) ** 2) * np.clip((-1.7 - y) / 2.0, 0, 1); r = .15 * m * np.sin(2 * PI * (a + .14 * y) / 1.32 + .9 * np.sin(.75 * y)) + .06 * m * np.sin(2 * PI * (a - .22 * y) / .80 + 1.3)
        cr = lambda s: (1 - np.abs(np.sin(PI * s))) ** 1.6; pied_ = np.clip((-3.0 - y) / 2.8, 0, 1); d = np.hypot(y - .1, a + 86.0); te = np.arctan2(.1 - y, a + 86.0)      # crete etroite, creux large
        r = r + .085 * pied_ * cr((a + .12 * y + .22 * np.sin(.9 * y)) / .92) + .075 * np.exp(-d / 3.4) * np.clip((d - .5) / 1.0, 0, 1) * cr(2.3 * te) + .045 * cr((.80 * a + .60 * y + .35 * np.sin(.8 * y)) / 1.75) + .040 * cr((-.42 * a + .91 * y + .30 * np.sin(.9 * a)) / 2.05)
        t = np.clip((-1.2 - y) / 6.0, 0, 1); k = (a + 83.35 + 2.0 * t) / .30; z = np.clip((-.7 - y) / 1.2, 0, 1); pli = .32 * z * np.exp(-k * k) - .18 * z * np.exp(-((a + 84.0 + 2.0 * t) / .36) ** 2); return f(P) - w * (b + r - pli)

    ys = np.array([yb, yb + .5, yb + 1.6, -4.6, -2.2, -.7, .35, 1.0, 1.35, 1.75, 2.35, 2.75]); ra = np.array([2.7, 3.25, 3.55, 3.60, 3.25, 2.45, 1.45, .72, .58, .78, 1.12, 1.20]); rx = np.array([1.7, 2.05, 2.2, 2.2, 2.0, 1.65, 1.10, .62, .52, .66, .92, .96]); yc = 1.35; ac = -82.15
    def sac(P):
        """sac a coulisse : ventre mou, col serre par un cordon, collerette froncee au-dessus."""
        x, y, a = P[:, 0], P[:, 1], P[:, 2]; X = x + 6.35 + .10 * np.sin(.9 * y); Y = a - ac - .18 * np.sin(.7 * y + .6); t = np.arctan2(X, Y); fr = np.exp(-np.abs(y - yc) / 1.15); m = 1 + fr * (.17 * np.cos(9 * t + .7 * np.sin(2 * t)) + .07 * np.cos(17 * t)) + .035 * np.sin(3 * t + 1.1 * y) * (1 - fr) + .03 * np.sin(5 * t - .8 * y)
        A_, X_ = np.interp(y, ys, ra) * m, np.interp(y, ys, rx) * m; r = ((np.abs(Y) / A_) ** 2.4 + (np.abs(X) / X_) ** 2.4) ** (1 / 2.4); return np.maximum((r - 1) * np.minimum(A_, X_) * .9, np.maximum(yb - y, y - 2.62 - .16 * np.sin(4 * t)))
    V6 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    o = soude(c.coule(h, (-4.6, yb - .37, -87.04), (1.0, 1.4, -75.9), "SOUTE_HOUSSES", 1280, "silicone_rouge", pas=.125, directions=V6), 38.0); o2 = soude(c.coule(sac, (-9.4, yb - .25, -86.3), (-3.6, 2.95, -78.0), "SOUTE_HOUSSES_SAC", 560, "rouge_vif", pas=.125, directions=V6), 38.0); s, z, u = Piece(), Piece(), Piece()
    sur = lambda L_, pas=.45: RB.sur_maillage(o, devant(o, np.array(souple([(.9, y, -a) for a, y in L_], pas))), dehors=(1, 0, 0))
    bord_ = [(77.05, -7.4), (77.18, -4.6), (77.72, -2.1), (78.50, -.62), (80.1, -.02), (82.1, .40), (83.9, .34), (85.62, -.28), (85.36, -2.6), (85.04, -4.9), (84.86, -7.4)]
    s += RB.ruban(*sur(bord_, .8), "passepoil_clair", section=RB.demi_rond(.060, 3, 200), leve=.01)                                                      # jonc clair cousu dans le bord
    fz = [(78.75, -1.75), (80.2, -1.22), (82.0, -.86), (83.7, -.98), (84.9, -1.40)]; Pz, Nz = sur(fz, .8); s += RB.ruban(Pz, Nz, "sangle_sombre", section=[(-.27, 0), (-.25, .035), (.25, .035), (.27, 0)]) + RB.ruban(Pz, Nz, "tresse", section=[(-.075, .03), (-.05, .065), (.05, .065), (.075, .03)])      # fermeture a glissiere : ruban et dents
    k = 2; e = Pz[k + 1] - Pz[k - 1]; Mz = repere(Pz[k] + .05 * Nz[k], Nz[k], e); z += bloc(rect(.42, .24, .05, pas=45), 0, .10, .025, "alu_brut").T(Mz) + bloc(rect(.60, .15, .05, -.42, 0, 45), .07, .11, .012, "alu_brut").T(Mz)
    ag = np.linspace(77.0, 85.05, 24); xs_ = []
    for dy in (-.45, -.2, 0, .2, .45): z_ = devant(o, np.array([(.9, -5.5 + dy, -a) for a in ag])); xs_.append(np.interp(ag, -z_[:, 2], z_[:, 0]))
    xs_ = np.max(xs_, 0); e_ = [0]                                                    # sangle tendue : elle passe de crete en crete, sans suivre les plis
    while e_[-1] < len(ag) - 1: i = e_[-1]; e_.append(i + 1 + int(np.argmax([(xs_[k] - xs_[i]) / (ag[k] - ag[i]) for k in range(i + 1, len(ag))])))
    Ps = np.array([(xs_[i] + .03, -5.5, -ag[i]) for i in e_]); Ps = np.r_[[Ps[0] + [-.55, 0, .16]], Ps, [Ps[-1] + [-.55, 0, -.12]]]; tg = np.gradient(Ps, axis=0); Ns = np.cross(np.tile([0, 1.0, 0], (len(Ps), 1)), tg); Ns *= np.sign(Ns[len(Ns) // 2, 0]); Ns /= np.linalg.norm(Ns, axis=1, keepdims=True)
    s += RB.ruban(Ps, Ns, "sangle_sombre", section=[(-.46, 0), (-.45, .045), (.45, .045), (.46, 0)])
    xb = float(np.interp(78.9, -Ps[::1, 2], Ps[:, 0])); xb2 = float(np.interp(79.3, -Ps[:, 2], Ps[:, 0])); Mb = repere((xb + .04, -5.5, -78.9), B.norme(np.array([.4, 0, xb2 - xb])), (xb2 - xb, 0, -.4)); z += somme([bloc([(x - .065, -.61), (x + .065, -.61), (x + .065, .61), (x - .065, .61)], 0, .13, .03, "noir_satin").T(Mb) for x in (-.42, 0, .42)]) + somme([bloc([(-.485, y - .065), (.485, y - .065), (.485, y + .065), (-.485, y + .065)], 0, .13, .03, "noir_satin").T(Mb) for y in (-.55, .55)])      # boucle a trois barres
    ap = np.linspace(77.95, 80.45, 22); xp = []
    for y in np.linspace(-3.85, -2.65, 7): z_ = devant(o, np.array([(.9, y, -a) for a in ap])); xp.append(np.interp(ap, -z_[:, 2], z_[:, 0]))
    xp = np.max(xp, 0); e_ = [0]
    while e_[-1] < len(ap) - 1: i = e_[-1]; e_.append(i + 1 + int(np.argmax([(xp[k] - xp[i]) / (ap[k] - ap[i]) for k in range(i + 1, len(ap))])))
    a8 = np.linspace(ap[0], ap[-1], 9); x8 = np.interp(a8, ap[e_], xp[e_]) + .07; x8[1:-1] = np.maximum(x8[1:-1], .25 * x8[:-2] + .5 * x8[1:-1] + .25 * x8[2:]); K_ = [np.stack([np.stack([x8 - d, np.full(9, y), -a8], 1) for y in (-3.82, -2.68)], 1) for d in (0, .05)]
    z += nappe(K_[0], K_[1], "rouge_vif"); m_ = K_[0][4].mean(0); w_ = np.cross([0, 1.0, 0], K_[0][5, 0] - K_[0][3, 0]); w_ = B.norme(w_ * np.sign(w_[0])); M_HOUSSE[:] = [(m_, w_, np.array([0, 0, -1.0]))]      # piece de toile lisse, cousue par-dessus les plis, qui porte le marquage
    t = np.linspace(0, 2 * PI, 15)[:-1]; co = np.stack([-6.35 - .10 * math.sin(.9 * yc) + .60 * np.sin(t), yc + .04 * np.sin(3 * t), ac + .18 * math.sin(.7 * yc + .6) + .66 * np.cos(t)], 1); s += RB.ruban(co, np.stack([np.sin(t), 0 * t, np.cos(t)], 1), "passepoil_clair", section=RB.demi_rond(.075, 3, 210), ferme=True)
    p0 = np.array([-5.76, yc - .02, ac + .25])
    for dy, da in ((-2.2, .55), (-2.7, -.25)): z += B.cable([p0, p0 + [.18, -.15, .08 * da], p0 + [.55, -.75, .55 * da], p0 + [.95, -1.45, .9 * da], p0 + [1.28, dy, da]], .055, 4, "couture_claire", 1.0) + revolution([(-.09, 0), (-.09, .07), (0, .095), (.09, .07), (.09, 0)], 7, "couture_claire").T(repere(p0 + [1.28, dy, da], (.3, -1, 0)))
    return [d_(o, "SOUTE_HOUSSES", FU, "Housse rouge des entrées d'air, pliée et rangée debout sur la bosse du plancher", "[M] LVY1 contour, coin pointu, grand pli ; [E] dos, profondeur", (0, 6, 0), densite=D_CUIR, detail="CUIR"), d_(o2, "SOUTE_HOUSSES_SAC", FU, "Sac rouge à coulisse des petites housses, derrière la grande", "[E]", (0, 7, 0), densite=D_CUIR, detail="CUIR"),
            d_(s, "SOUTE_HOUSSES_COUTURE", FU, "Jonc clair, fermeture à glissière et sangle de la housse rouge ; cordon du sac", "[E]", (0, 6, 0), atlas="R", ouvert=1), d_(oriente(z), "SOUTE_HOUSSES_FERRURES", FU, "Curseur de la fermeture, boucle à trois barres de la sangle, brins du cordon et pièce de toile marquée", "[E]", (0, 6.4, 0))]


M_HOUSSE = []


def verrou():
    """verrou de commandes (manuel, figure 8.6.2) : tube en T, embouts etages pour les palonniers, fourche a deux berceaux pour le volant ; range debout devant la paroi arriere, haut et ecart releves sur LVY1.
    purgeur de carburant range a cote : eprouvette claire a pointe metallique, bague rouge, poignee noire, releve par recoupement de LVYd et LVY1."""
    x0, a0 = -2.6, float(a_arriere(0)) + 2.55; y0 = Y_BOSSE + .47; p = tige(0, 11.5, .44, 18, "rouge_peint", .05).T(repere((x0, y0, a0), (0, 1, 0), (1, 0, 0))); p += revolution([(-5.1, 0), (-5.1, .24), (-5.02, .30), (-4.30, .30), (-4.28, .43), (-4.24, .45), (4.24, .45), (4.28, .43), (4.30, .30), (5.02, .30), (5.1, .24), (5.1, 0)], 16, "alu_brut", seuil=40).T(repere((x0, y0, a0), (1, 0, 0), (0, 1, 0)))
    y1 = y0 + 11.35; p += tige(-2.9, 2.9, .36, 14, "rouge_peint", .05).T(repere((x0, y1, a0), (1, 0, 0), (0, 1, 0)))
    for s in (-1, 1): P = B.coude([(x0 + s * 2.55, y1 - .02, a0 - .72), (x0 + s * 2.55, y1 - .02, a0), (x0 + s * 2.55, y1 - .02, a0 + 1.75), (x0 + s * 2.55, y1 + .95, a0 + 1.75), (x0 + s * 2.55, y1 + .95, a0 + .35)], .32, 45); p += balaye(P, .5, 8, "rouge_peint", aplat=(.36, 1.0, (0, 1, 0)))
    L = [d_(p, "SOUTE_VERROU_COMMANDES", FU, "Verrou de commandes : tube en T qui bloque palonniers et volant au parking, rangé debout au fond du coffre", "[O] forme, manuel 8.6.2 ; [M] place et hauteur, LVY1 ; [E] autres cotes", (0, 0, 7), densite=.8)]
    x1, a1, yb = 1.5, float(a_arriere(0)) + 1.55, -4.40; n, r, t, i = "plastique_noir", "rouge_vif", "teflon", "inox_poli"
    prof = [(0, 0, n), (0, .32, n), (.08, .39, n), (3.70, .39, n), (3.75, .36, r), (3.80, .43, r), (4.02, .52, r), (4.76, .52, r), (5.00, .43, r), (5.08, .365, t), (7.88, .365, t), (7.96, .32, t), (7.96, .045, i), (9.02, .045, i), (9.08, 0, i)]
    q = revolution([c[:2] for c in prof], 14, seuil=40, fins=[c[2] for c in prof[:-1]]).T(repere((x1, yb, a1), (0, 1, 0), (1, 0, 0)))
    for y in (-1.35, -3.75): z = float(a_arriere(y)); q += bloc(rect(.62, .34, 0), 0, a1 - .16 - z, .03, n).T(repere((x1, y, z - .02), (0, 0, 1), (1, 0, 0)))
    L.append(d_(q, "SOUTE_PURGEUR", FU, "Purgeur de carburant : éprouvette claire à pointe métallique, bague rouge et poignée noire, rangé au fond du coffre", "[M] place, diamètres, couleurs : LVY1 et LVYd ; [E] nature de l'objet, bas de la poignée, attaches", (0, 0, 7), densite=.8)); return L


# ================================================================== 7 bis. calculateur du moteur, sur la paroi droite
CAL = (X_DROITE - .01, -82.70); X_E, Y_E = -1.55, 2.0                             # plan de la garniture (x) et milieu (a) de la platine ; centre du calculateur sur elle
H_CAL = lambda x, y, z: np.array([CAL[0] + z, y, CAL[1] - x])                     # repere de la platine (x vers l'arriere, y vers le haut, z vers la porte) -> H
Y_FX = -5.35; PASSE = (-9.8, -10.6)                                               # hauteur des faisceaux sous le calculateur ; traversee de la cloison avant (x, y), en face de la prise du faisceau moteur


VIS6 = lambda r, z0, z1: extrusion(cercle(0, 0, r, 6), z0, z1, fin="visserie")      # tete de vis six pans, vue de loin


def fiche(r, n=9):
    """connecteur rond enfiche : embase, bague, raccord arriere ; axe Z, depuis la paroi (z = 0) jusqu'a la sortie du cable (z = 1,9)."""
    return revolution([(-.03, 0), (-.03, r + .12), (.10, r + .12), (.12, r + .05), (.86, r + .05), (.92, r - .05), (1.36, r - .06), (1.55, r * .66), (1.90, r * .66), (1.90, 0)], n, seuil=40, fins=["noir_satin"] * 3 + ["nickel"] * 2 + ["noir_satin"] * 4)


def collier(P, i, r, h, n):
    """collier de caoutchouc sur le cable P au point i, tenu par une patte vissee a la distance h du cable ; n = normale du support."""
    c, u = np.asarray(P[i], float), B.norme(np.asarray(P[i + 1], float) - np.asarray(P[i - 1], float)); n = np.asarray(n, float); w = np.cross(n, u)
    return revolution([(-.20, r - .02), (-.20, r + .06), (.20, r + .06), (.20, r - .02)], 10, "caoutchouc_noir", ferme=True).T(repere(c, u, w)) + bloc([(-.19, -r - .62), (.19, -r - .62), (.19, 0), (-.19, 0)], 0, .06, .015, "alu_brut").T(repere(c - (h + .01) * n, n, u)) + VIS6(.13, .04, .16).T(repere(c - (h + .01) * n - (r + .36) * np.cross(n, u), n, u))


def calculateur():
    """calculateur du moteur (FADEC) et boitier de transmission de ses donnees (DCTU). Le manuel (7.6.4) les met dans le coffre avant, relies au faisceau du moteur ; aucune photo ne les montre : sur LVY1 la paroi droite est dans le noir et rien n'y brille, d'ou des boitiers sombres. Formes, tailles et cablage : [E]."""
    M = np.eye(4); M[:3, 0], M[:3, 2], M[:3, 3] = (0, 0, -1), (1, 0, 0), H_CAL(0, 0, 0); n = "noir_satin"; L = []; r4 = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    p = bloc(rect(12.6, 13.6, .6, 0, -.3, 45), 0, .13, .03, "noir_mat") + somme([VIS6(.17, .10, .25).T(tra(x, y, 0)) for x in (-5.95, 5.95) for y in (-6.75, -.3, 6.15)])
    # calculateur : quatre pattes sur plots elastiques, corps, levre du joint, couvercle a ailettes, vis du pourtour
    pied = revolution([(.11, .50), (.57, .50)], 10, "caoutchouc_noir") + bloc(r4(-.56, .56, -.52, .52), .55, .80, .04, n) + VIS6(.24, .78, .98) + VIS6(.09, .97, 1.10); p += somme([pied.T(tra(X_E + x, Y_E + y, 0)) for x in (-4.22, 4.22) for y in (-3.05, 3.05)])
    p += bloc(rect(7.6, 8.4, .35, X_E, Y_E, 45), .50, 2.45, .06, n) + bloc(rect(7.94, 8.74, .42, X_E, Y_E, 45), 2.42, 2.64, .03, n) + bloc(rect(7.44, 8.24, .3, X_E, Y_E, 45), 2.60, 3.45, .10, n)
    p += somme([bloc(r4(x - .07, x + .07, Y_E - 3.7, Y_E + 1.9), 3.40, 3.98, .035, n) for x in X_E + np.linspace(-3.0, 3.0, 7)])
    F3 = [(X_E - 2.55, .56, -1), (X_E - .75, .56, -1), (X_E + 2.3, .50, 1)]; p += somme([fiche(r).T(repere((x, Y_E - 4.2, 1.45), (0, -1, 0), (1, 0, 0))) for x, r, _ in F3])
    L.append(d_(ouvre(p.T(M), vers=(-1, 0, 0)), "SOUTE_CALCULATEUR", FU, "Calculateur du moteur (FADEC, voies A et B) sur sa platine, contre la paroi droite du coffre", "[O] dans le coffre avant, manuel 7.6.4 ; [E] forme, taille et place exacte", (-6, 0, 0), densite=.6, ouvert=1))
    # boitier de donnees et sa fiche
    x, y = 4.75, 3.2; p = bloc(rect(2.7, 4.4, .22, x, y, 45), .12, 1.20, .05, "gris_boitier") + bloc(rect(2.7, 4.4, .22, x, y, 45), 1.22, 1.62, .07, "gris_boitier") + bloc(r4(x - .8, x + .8, y - 2.75, y + 2.75), .12, .22, .02, "gris_boitier") + somme([VIS6(.13, .20, .33).T(tra(x + s, y + t, 0)) for s in (-.45, .45) for t in (-2.5, 2.5)]) + fiche(.32, 8).T(repere((x, y - 2.2, .90), (0, -1, 0), (1, 0, 0)))
    L.append(d_(ouvre(p.T(M), vers=(-1, 0, 0)), "SOUTE_DCTU", FU, "Boîtier de collecte et de transmission des données du moteur (DCTU), à côté du calculateur", "[O] dans le coffre avant, relié au FADEC, manuel 7.6.4 ; [E] forme, taille et place exacte", (-6, 0, 0), densite=.6, ouvert=1))
    # faisceaux : vers le moteur par la cloison avant, vers la cabine par la paroi arriere
    ga = "gaine_noire"; X0, Y0 = PASSE; ar = float(a_arriere(Y_FX)); P = np.array(souple([H_CAL(X_E - 1.65, Y_FX + .07, 1.38), H_CAL(X_E - 2.5, Y_FX - .03, 1.42), H_CAL(X_E - 3.3, Y_FX - .22, 1.50), (-17.75, -6.6, -76.95), (-15.6, -8.1, -76.56), (-13.2, -9.6, -76.70), (-11.4, -10.38, -77.75), (-10.3, -10.58, -78.50), (X0, Y0, -78.15), (X0, Y0, A_AV - 1.80)], 1.0)); P = trace(P, 13.0, 5.0); p = balaye(P, .40, 6, ga)
    Q = np.array(souple([H_CAL(X_E + 3.25, Y_FX + .07, 1.38), H_CAL(X_E + 4.4, Y_FX, 1.34), H_CAL(5.0, Y_FX, 1.30), (CAL[0] + 1.30, Y_FX, ar - .05)], 1.0)); Q = trace(Q, 13.0, 5.0); p += balaye(Q, .30, 6, ga)
    sur = lambda y: np.array([np.interp(-y, -P[:, 1], P[:, k]) for k in range(3)]); fin = [[sur(-5.85), sur(-6.5)], [P[0], sur(P[0, 1] - .12)], [Q[0], .5 * (Q[0] + Q[1])]]                 # chaque cable finit dans l'axe de son tronc
    for (x, r, s), f in zip(F3, fin): p += cable([H_CAL(x, Y_E - 6.02, 1.45), H_CAL(x, Y_E - 6.45, 1.45), H_CAL(x + s * .28, Y_FX + .38, 1.42)] + f, r * .56, 5, ga, 2.0)
    p += cable([H_CAL(4.75, -.82, .90), H_CAL(4.72, -2.4, .86), H_CAL(4.45, -4.1, 1.0), H_CAL(4.05, -5.0, 1.24), H_CAL(3.3, Y_FX, 1.32)], .18, 6, ga, 1.8)
    p += fiche(.50, 10).T(repere((X0, Y0, A_AV), (0, 0, -1), (0, 1, 0))) + revolution([(-.02, .28), (-.02, .64), (.12, .62), (.18, .28)], 12, "caoutchouc_noir", ferme=True).T(repere((CAL[0] + 1.30, Y_FX, ar), (0, 0, 1), (0, 1, 0)))
    j = lambda T_, k, v: int(np.argmin(np.abs(T_[:, k] - v))); i, k = j(P, 0, -14.6), j(Q, 2, -86.6); p += collier(P, i, .40, A_AV - P[i, 2], (0, 0, -1)) + collier(Q, k, .30, Q[k, 0] - CAL[0] - .13, (1, 0, 0))
    L.append(d_(p, "SOUTE_CALCULATEUR_FAISCEAU", FU, "Faisceaux du calculateur : vers le moteur à travers la cloison avant, vers la cabine par la paroi arrière", "[O] liaison au faisceau du moteur, manuel 7.6.4 ; [E] tracé, colliers", (-6, -3, 0), densite=.6)); return L


# ================================================================== 8. prise de parc : sur le capot, flanc gauche bas
KC, TR = K.CAPOT, "GPU_TRAPPE"; C_TR = T.direct(np.array(adouci([(K.U_BAS, K.A_TRAPPE[0]), (K.U_HAUT, K.A_TRAPPE[0]), (K.U_HAUT, K.A_TRAPPE[1]), (K.U_BAS, K.A_TRAPPE[1])], [.22, .70, .70, .22], 9)))
C_TR = C_TR[[not (abs(q[0] - K.U_BAS) < .23 and min(abs(q[1] - a) for a in K.A_TRAPPE) < .23 and i % 2) for i, q in enumerate(C_TR)]]
GPU_TROU = [tuple(round(float(c), 4) for c in q) for q in KC.point(T.serre(T.decale(C_TR, .035), .9, 2.4))]           # contour a percer dans le capot, sur sa peau (x, y, a)
A_LOQ_GPU = -69.32; Z_PR = B.norme(np.array([.60, -.78, .10])); P_PR = np.array([18.35, -20.68, -70.13]) - 2.125 * Z_PR                       # axe et embase de la prise : embouchure recalee sur LVYd (liseré ovale visible) et retrouvee sur F-HAHF (a .1 pres) ; inclinaison calee sur LVYd : embouchure, patte blanche et capuchon du chargeur [M]
R_PR = repere(P_PR, Z_PR, np.array([1.0, 0, 0]) - Z_PR[0] * Z_PR); EP_BAIE = .05; BAIE = lambda a: [(18.6, -15.2)] + [(15.20 + .27 * min(max((a + 68.9) / 2.3, 0), 1.1), y) for y in (-18.7, -22.1)]      # tole et coins interieurs de la baie (x, y) a la station a [E] : le fond passe entre l'embase de la prise (x 15,27) et les deux bras du radiateur d'huile (x 15,05 a a -70, 15,34 a a -66,6), qu'il traversait


def tole_plate(carte, C, trous, d0, d1, maille, fin, dos, chant):
    """tole fermee entre les hauteurs d0 et d1 sur une carte (u, a) quelconque : comme T.tole, mais rend une Piece et accepte le capot."""
    P, t, bords, _ = T.triangule(np.asarray(C, float), [np.asarray(q, float) for q in trous], maille); n = len(P); t = [tuple(int(i) for i in q) for q in t]; V = np.r_[carte.point(P, d1), carte.point(P, d0)]; F_ = t + [tuple(n + i for i in q[::-1]) for q in t]; U = [[tuple(P[i]) for i in q] for q in t] + [[(-P[i][0] - 300, P[i][1]) for i in q[::-1]] for q in t]; M = [fin] * len(t) + [dos] * len(t); z = 600.0
    for b in bords:
        b = [int(i) for i in b]
        for i, j in zip(b, b[1:] + b[:1]): l = float(np.linalg.norm(P[j] - P[i])); F_.append((i, n + i, n + j, j)); U.append([(z, 0), (z, d1 - d0), (z + l, d1 - d0), (z + l, 0)]); M.append(chant); z += l
        z += 1
    return Piece().ajoute(V, F_, U, M)


def ovale(l, h, n=44): t = np.linspace(-PI / 2, PI / 2, n // 2); d = np.stack([(l - h) / 2 + h / 2 * np.cos(t), h / 2 * np.sin(t)], 1); return np.r_[d, -d]


def trappe():
    L = []; R = K.R_GPU; w, g, j = .22, .28, .03; trou = [(-.93 - j, -g + .10), (-.84, -g - j), (-.25 - j, -g - j), (-.25 - j, -w - j), (.935 + j, -w - j), (.935 + j, w + j), (-.25 - j, w + j), (-.25 - j, g + j), (-.84, g + j), (-.93 - j, g - .10)]; loc = lambda C: np.array([(K.U_LOQ + x, A_LOQ_GPU + y) for x, y in C])
    C = T.serre(C_TR, .85, 2.3); L.append(d_(tole_plate(KC, C, [loc(trou)], -.08, 0, (1.05, 2.3), "fuselage_ext", "noir_satin", "fuselage_ext"), "GPU_TRAPPE_PEAU", TR, "Trappe de la prise de parc, au bas du flanc gauche du capot : elle s'ouvre vers le bas et pend", "[M] F-HAHF, N330KT, LVYd", (9, -7, 0), atlas="D"))
    # face interieure : bord tombe, bande, boitier de loquet clair a decoupe en bouteille, noeuds mobiles de la charniere
    D = T.serre(C_TR, 1.2, 1.2); W = T._dehors(D, True); E, H = (np.broadcast_to(np.array(q), (len(D), 4)) for q in ((-.24, -.29, -.29, -.24), (-.055, -.055, -.19, -.19))); p = anneau(sections(D, W, E, H, KC), "noir_satin")
    p += tole_plate(KC, T.direct(np.array(rect(2.66, .80, .04, -1.87, -69.43, 45))), (), -.105, -.055, (.9, 2.3), "ruban_brun", "ruban_brun", "ruban_brun")
    b = [(.93, .25), (.93, .75), (-1.12, .75), (-1.12, -.75), (.93, -.75), (.93, -.25), (.52, -.25), (.26, -.39), (-1.0, -.39), (-1.0, .39), (.26, .39), (.52, .25)]; b = adouci(b, [0, 0, .60, .60] + [0] * 8, 11.25); p += bloc(adouci(b, [.03, .07] + [0] * (len(b) - 10) + [.07, .03, .08, .08, .16, .16, .08, .08], 30), -.50, -.055, .035, "cadre_porte_gris", bas=.035).T(R)
    n = 5; A, B_ = K.GPU_A, K.GPU_B; l = float(np.linalg.norm(B_ - A)) / n; noeud = revolution([(.008, 0), (.008, .055), (.022, .07), (l - .022, .07), (l - .008, .055), (l - .008, 0)], 12, "fuselage_ext"); N = [noeud.T(repere(A + (B_ - A) * i / n, B_ - A, (1, 0, 0))) for i in range(n)]
    L.append(d_(N[1] + N[3], "GPU_TRAPPE_NOEUDS", TR, "Nœuds mobiles de la charnière de la trappe de parc, peints comme le capot", "[M] F-HAHF", (6, -5, 0), atlas="D")); L.append(d_(N[0] + N[2] + N[4], "GPU_BAIE_NOEUDS", FU, "Nœuds fixes de la charnière de la trappe de parc, peints comme le capot", "[M] F-HAHF", (-6, 3, 0), atlas="D"))
    L.append(d_(p, "GPU_TRAPPE_CADRE", TR, "Face intérieure de la trappe : bord tombé, bande brune à deux lignes claires, boîtier clair du loquet", "[M] LVYd boîtier et lignes ; [P] F-HAHF bande ; [E] bord tombé", (6, -5, 0)))
    # loquet affleurant : levier avec son bec, gachette
    c = C_; I = np.eye(4); S_ = G.rot("X", 90); bec = [(.66, -.05), (.90, -.05), (.99, -.232), (1.17, -.243), (1.235, -.28), (1.20, -.35), (.94, -.355), (.70, -.24)]
    f = c.union(c.prisme(rect(1.14, .43, .05, .320), I, -.13, 0, .02), c.pave(tra(.75, 0, -.155), .34, .38, .20, .05), c.cylindre((.84, -.20, -.12), (.84, .20, -.12), .075, .02), r=.04); f = c.union(f, c.prisme(bec, S_, -.14, .14, .02), r=.03); f = c.moins(f, c.capsule((-.02, 0, -.235), (.36, 0, -.235), .165), r=.015); f = c.moins(f, c.pave(tra(.03, 0, 0), .022, .6, .022, .004))
    q = gachette([(-.93, -.18), (-.84, -.28), (-.25, -.28), (-.25, .28), (-.84, .28), (-.93, .18)], -.09, -.59, K.PIVOT_GPU_GACHETTE, .055, .24, (-.32, .24, -.29, -.08)); V = [(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)]
    L.append(d_(soude(c.coule(f, (-.30, -.26, -.40), (1.30, .26, .04), "GPU_LOQUET_LEVIER", 790, "nickel", R, .03, directions=V)), "GPU_LOQUET_LEVIER", "GPU_LOQUET", "Levier du loquet de la trappe de parc : son bec se prend sous le bord du capot", "[M] place et longueur ; [P] forme ; [E] bec", (12, -9, 0), densite=1.3)); L.append(d_(q.T(R), "GPU_LOQUET_GACHETTE", "GPU_GACHETTE", "Gâchette du loquet de la trappe de parc", "[M] place ; [P] forme", (13, -10, 0), densite=1.3))
    # baie : cornet de tole, feuillure et joint, noeuds fixes de la charniere
    D = T.serre(T.decale(C_TR, .035), 1.2, 1.2); W = T._dehors(D, True); E, H = (np.broadcast_to(np.array(v), (len(D), 10)) for v in ((.30, -.012, -.022, -.060, -.120, -.158, -.168, -.20, -.20, .30), (-.12, -.12, -.098, -.082, -.082, -.098, -.12, -.12, -.17, -.17))); p = ouvre(anneau(sections(D, W, E, H, KC), ["noir_satin"] + ["joint_noir"] * 5 + ["noir_satin"] * 2 + ["cuivre"] * 2))      # joint boudin au bord de la feuillure
    a0, a1 = K.A_TRAPPE[0] + .47, K.A_TRAPPE[1] - .47; haut = lambda a: KC.point([(K.U_HAUT + .55, a)], -.155)[0][:2]; bas = lambda a: KC.point([(K.U_BAS - .55, a)], -.155)[0][:2]

    def fil(a): Q = np.array(chemin([haut(a)] + BAIE(a) + [bas(a)], [1.2, 1.4, 1.2])); return Q
    s0 = fil(a0); G0 = np.stack([np.c_[s, np.full(len(s), a)] for s, a in ((s0, a0), (fil(-68.9), -68.9), (fil(a1), a1))], 1); d = np.gradient(s0, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); m = np.stack([-d[:, 1], d[:, 0]], 1); m = m if ((s0 - s0.mean(0)) * m).sum() > 0 else -m; p += ouvre(nappe(G0, G0 + EP_BAIE * np.c_[m, np.zeros(len(m))][:, None], "gris_boitier", "cuivre", "cuivre"))
    for a, da in ((a0, EP_BAIE), (a1, -EP_BAIE)): s = fil(a); u = np.linspace(K.U_BAS - .55, K.U_HAUT + .55, 12)[1:-1]; q = np.r_[s + .02 * m, KC.point(np.c_[u, np.full(10, a)], -.155)[:, :2]]; p += ouvre(extrusion(q, min(a, a + da), max(a, a + da), fin="gris_boitier"), vers=(0, 0, 1.0 if da > 0 else -1.0))
    p.sens = True; L.append(d_(p, "GPU_BAIE", FU, "Baie de la prise de parc : cornet de tôle, feuillure avec son joint", "[M] ouverture ; [E] profondeur et parois", (-6, 3, 0), densite=.7, ouvert=1)); return L


def chemin(P, R):
    """ligne brisee ouverte aux coins arrondis (rayons R aux points interieurs)."""
    P = [np.asarray(p, float) for p in P]; Q = [P[0]]
    for i, r in enumerate(R):
        a, b, c = P[i], P[i + 1], P[i + 2]; u, v = B.norme(a - b), B.norme(c - b); t = r / math.tan(math.acos(np.clip(u @ v, -1, 1)) / 2)
        for k in np.linspace(0, 1, 5): Q.append((1 - k) ** 2 * (b + t * u) + 2 * k * (1 - k) * b + k * k * (b + t * v))
    return Q + [P[-1]]


def prise():
    L = []; M = R_PR
    # support : tole pliee peinte en vert clair, en travers de la baie ; sa longueur s'arrete dans les parois
    e = M[:2, 0]; X_ = []
    for v in (-.95, .95):                                                             # les deux rives de la tole : l'embase est inclinee vers l'avant, la rive la plus proche touche la paroi, aucune ne la traverse
        o = M[:2, 3] + v * M[:2, 1]; s0 = M[2, 3] + v * M[2, 1]; t_ = []
        for a, b in zip([K.CAPOT.point([(K.U_HAUT + .55, s0)], -.155)[0][:2]] + BAIE(s0), BAIE(s0) + [K.CAPOT.point([(K.U_BAS - .55, s0)], -.155)[0][:2]]):
            a, b = np.asarray(a, float), np.asarray(b, float); s = np.linalg.solve(np.stack([e, a - b], 1), a - o)
            if -.001 <= s[1] <= 1.001: t_.append(float(s[0]))
        X_.append((min(t_), max(t_)))
    x0, x1 = max(q[0] for q in X_) - .02, min(q[1] for q in X_) + .02; p = extrusion([(x0, -.95), (x1, -.95), (x1, .95), (2.45, .95), (2.45, 2.16), (.42, 2.16), (.42, .95), (x0, .95)], -.09, .025, fin="primaire_vert"); lip = extrusion([(-.95, .0), (.95, .0), (.95, .30), (-.95, 1.62)], 2.36, 2.44, fin="soute_blanc").T(np.array([[0, 0, 1.0, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])); p += lip
    q = bloc(rect(4.5, 1.5, .30, pas=30), 0, .50, .04, "soute_kaki"); E, I = ovale(3.34, 1.906), ovale(3.062, 1.5); S_ = lambda C, D, k, z: np.c_[D + (C - D) * k, np.full(len(C), z)]; q += anneau(np.stack([S_(E, I, 1, .46), S_(E, I, 1, 2.07), S_(E, I, .78, 2.125), S_(E, I, .22, 2.125), S_(E, I, 0, 2.08), S_(E, I, 0, .46)], 1), "soute_kaki")
    br = lambda r, z: revolution([(.46, 0), (.46, r), (z - r * .75, r), (z - r * .40, r * .82), (z - r * .12, r * .48), (z, 0)], 16, "bronze", seuil=40); q += br(.218, 1.938).T(tra(1, 0, 0)) + br(.218, 1.938) + br(.1555, 1.25).T(tra(-1, 0, 0)) + somme([ecrou_(.31, .13, "visserie", False).T(tra(x, y, .49)) for x in (-1.98, 1.98) for y in (-.42, .42)])
    # bornes, ecrous et cables d'alimentation derriere l'embase
    for x, r in ((1, .1875), (0, .1875)): q += B.propre(G.six_pans(3.2 * r, 1.5 * r, 0, "visserie", z0=-.10 - 1.6 * r)).T(tra(x, 0, 0)) + tige(-.30 - 2.4 * r, -.16 - 1.5 * r, 2.1 * r, 10, "cuivre").T(tra(x, 0, 0))
    for x in (1, 0): P = [np.array([x, -.10, -.62]), np.array([x + .1, -.75, -.72]), np.array([x + .5, -1.35, -.85]), np.array([x + .9, -1.75, -.55]), np.array([x + 1.1, -2.2, -.35])]; q += B.cable(P, .21, 8, "gaine_noire", 1.1)
    L.append(d_((p + q).T(M), "GPU_PRISE", FU, "Prise de parc 28 volts MS3506 : corps olive, deux grosses broches et une petite, sur son support", "[O] MS3506 cotes ; [M] LVYd orientation ; [E] support, câbles", (4, -4, 0), densite=1.1))
    # connecteur du chargeur de batterie : capuchon metallique et chainette
    N = M @ tra(1.42, 1.56, .02); p = bloc(rect(1.02, 1.02, .14, pas=45), -.02, .10, .025, "nickel") + revolution([(.08, 0), (.08, .37), (.50, .37), (.52, .41), (.60, .41), (.62, .37), (1.12, .37)], 20, "nickel", seuil=30) + revolution([(1.10, .36), (1.10, .44), (1.135, .475), (1.60, .475), (1.68, .43), (1.72, .33), (1.72, 0)], 24, "alu_poli_ext", seuil=30) + somme([VIS6(.075, .09, .15).T(tra(x, y, 0)) for x in (-.37, .37) for y in (-.37, .37)]) + G.tore(1.80, .085, .022, 10, 5, "inox_poli")
    p += B.cable([(0, .05, 1.80), (.10, .38, 1.96), (.22, .62, 1.55), (.34, .66, .95), (.44, .56, .42), (.42, .42, .14)], .032, 5, "inox_poli", .35); p = oriente(p); p.sens = True; p = p.T(N); p.sens = True; L.append(d_(p, "GPU_CHARGEUR", FU, "Connecteur du chargeur de batterie, sous son capuchon retenu par une chaînette", "[M] LVYd, F-HAHF place ; [E] forme", (5, -5, 2), densite=1.1, ouvert=1)); return L


def trace(P, angle, lmax):
    """allege une courbe finement echantillonnee : un point tous les angle degres de virage, ou tous les lmax pouces dans les parties droites."""
    d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); d = d / l[:, None]; g = [0]; a = s = 0.0
    for i in range(1, len(P) - 1):
        a += math.degrees(math.acos(float(np.clip(d[i - 1] @ d[i], -1, 1)))); s += l[i - 1]
        if a >= angle or s >= lmax: g.append(i); a = s = 0.0
    return P[g + [len(P) - 1]]


def cable_parc():
    """cable de parc branche : objets affiches seulement quand le groupe est connecte (il traverse la trappe fermee)."""
    M = R_PR @ tra(0, 0, 2.05) @ G.rot("X", -14) @ tra(0, 0, -2.05); n = 24; t = np.linspace(0, 2 * PI, n, endpoint=False); co, si = np.cos(t), np.sin(t); S_ = lambda z, l, h, k=.62, dx=0.0: np.stack([dx + l / 2 * np.sign(co) * np.abs(co) ** k, h / 2 * np.sign(si) * np.abs(si) ** k, np.full(n, z)], 1)
    c = [S_(1.99, 2.80, 1.18), S_(2.03, 2.86, 1.24), S_(3.00, 2.86, 1.24), S_(3.04, 3.20, 1.66), S_(3.40, 3.20, 1.66), S_(3.46, 3.10, 1.62), S_(4.10, 2.75, 1.60, .66), S_(4.75, 2.05, 1.56, .72), S_(5.30, 1.72, 1.52, .78), S_(8.34, 1.60, 1.46, .86), S_(8.43, 1.48, 1.34, .90), S_(8.43, 1.22, 1.14, .95)]; p = anneau(np.array(c), "rouge_peint", False)
    p += revolution([(8.38, .50), (8.54, .50), (8.58, .66), (8.66, .69), (8.76, .64), (8.86, .68), (8.96, .63), (9.06, .67), (9.16, .62), (9.44, .59), (9.50, .54), (9.50, 0)], 14, "rouge_peint", seuil=50); p += somme([tige(0, .10, .13, 10, "visserie", .02).T(tra(0, .70, z) @ G.rot("X", -90)) for z in (5.9, 7.4)])
    # deux cables orange cote a cote, lies de noir : trace jusqu'au sol releve sur F-HAHF (photo 651) [M] ; suite au sol [E]
    f = p.T(M); E = lambda z: (M @ np.array([0, 0, z, 1.0]))[:3]; P = np.array(souple([E(9.35), E(10.5), (23.62, -29.0, -67.0), (24.0, -32.1, -66.05), (24.2, -36.2, -64.75), (24.2, -39.0, -64.4), (24.1, -41.4, -64.7), (23.9, -45.0, -65.65), (23.95, -48.4, -66.3), (24.4, -51.0, -65.9), (25.6, -52.55, -63.6), (28.0, -52.7, -59.6), (32.5, -52.7, -55.4), (40.0, -52.7, -51.4), (51.0, -52.7, -48.2), (63.0, -52.7, -45.5)], .25)); P = trace(P, 10.5, 9.0)
    u = np.gradient(P, axis=0); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.abs(u[:, 1:2]); s = np.cross(u, w * np.array([1.0, 0, 0]) + (1 - w) * np.array([0, 1.0, 0])); s /= np.linalg.norm(s, axis=1, keepdims=True); q = balaye(P + .285 * s, .275, 9, "silicone_orange") + balaye(P - .285 * s, .275, 9, "silicone_orange")
    for y in (-28.3, -40.4, -49.2): i = int(np.argmin(np.abs(P[:, 1] - y))); q += bloc(ovale(1.20, .64, 12), -.13, .13, .03, "noir_mat", bas=.03).T(repere(P[i], u[i], s[i]))
    return [d_(f + q, "GPU_CABLE_PARC", FU, "Fiche rouge du groupe de parc, enfoncée dans la prise, et ses deux câbles orange jusqu'au sol", "[M] F-HAHF : inclinaison, câbles, tracé jusqu'au sol ; [P] N900 ; [E] cotes de la fiche, suite au sol", (10, -12, 0), densite=.55)]


# ================================================================== 9. panneau du filtre a carburant (ventre gauche)
CARB = [(18.0, -79.2), (18.0, -91.2), (8.1, -90.6), (8.1, -79.2)]; R_CARB = [1.65, 1.70, .50, .50]                                               # joint du panneau (x, a) [M] LVYd, F-HAHF ; bord interieur [E]
VIS_CARB = [(17.0, -79.95), (17.5, -81.9), (17.5, -83.85), (17.5, -85.9), (17.5, -87.9), (17.05, -89.8), (15.9, -90.5), (10.0, -90.22), (16.0, -79.6), (14.0, -79.55), (12.0, -79.55), (10.0, -79.55), (8.55, -81.2), (8.55, -83.4), (8.55, -85.6), (8.6, -87.85)]


def sur_tole(X, N, r, nom="PEAU_AV_V"):
    """hauteur, sur la surface theorique, de la tole deja construite sous une tete de vis de rayon r : la tole est a facettes et passe par endroits .005 a .018 au-dessus, ce qui cachait deux vis. 0 si la peau n'est pas dans la scene."""
    import bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree
    o = bpy.data.objects.get(nom); H = np.zeros(len(X))
    if o is None: return H
    me = o.data; c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); W = np.array(o.matrix_world); c = c.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; b = BVHTree.FromPolygons(c.tolist(), [tuple(p.vertices) for p in me.polygons])
    for i, (x, n) in enumerate(zip(X, N)):
        u = B.norme(np.cross(n, [0, 0, 1.0])); v = np.cross(n, u)
        for q in [(0, 0)] + [(k * r * math.cos(t), k * r * math.sin(t)) for k in (.5, 1) for t in np.linspace(0, 2 * PI, 16, endpoint=False)]:
            h = b.ray_cast(Vector(x + n * .5 + q[0] * u + q[1] * v), Vector(-n), 1.0)
            if h[0] is not None: H[i] = max(H[i], .5 - h[3])
    return H


def filtre():
    L = []; k = TC.KV; X = TC.ventre(VIS_CARB); q = k.de_points(X); N_ = k.normale(q); h = sur_tole(X, N_, .18); L.append(d_(tetes([(X[i] + N_[i] * h[i], N_[i], 41 * i) for i in range(len(X))], .36), "CARB_VIS", FU, "Seize vis à tête fraisée du panneau du filtre à carburant", "[M] dix ou onze vues sur LVYd et F-HAHF ; [E] bord intérieur", (0, -6, 0), atlas="U", ouvert=1))
    # petite porte miroir en forme de maison, son fond sombre, son papillon
    m = TC.maison(0.0); p = tole_plate(k, m, (), -.055, 0, (1.2, 1.2), "inox_poli", "alu_brut", "inox") + tole_plate(k, TC.maison(.30), (), -.20, -.13, (1.6, 1.6), "noir_mat", "noir_mat", "noir_mat"); pt = p
    c = TC.ventre([(15.22, -88.80)]); R = T.reperes(k, k.de_points(c), 0.0, (0, 1))[0]; s = [(.33, .05), (.33, .10), (.13, .17), (.115, .22), (.29, .29), (.355, .35), (.345, .41), (.25, .45), (.12, .42), (0, .37)]      # haut de .45 : la photo le double de son reflet sur la porte polie (F-HAHF, N330KT, LVYd) [M]
    s = s + [(-x, z) for x, z in s[-2::-1]]
    p = tige(-.03, .065, .31, 20, "plastique_noir", .025) + bloc(s, -.07, .07, .022, "plastique_noir", bas=.022).T(G.rot("X", 90)); p = p.T(R); q = T.reperes(k, k.de_points(TC.ventre([(16.5, -91.45)])), 0.0)[0]; p += revolution([(-.06, 0), (-.06, .17), (.02, .17), (.04, .14), (.05, .115), (.22, .115), (.265, .085), (.275, 0)], 14, "plastique_noir", seuil=40).T(q)
    L.append(d_(pt + p, "CARB_PORTE", FU, "Petite porte polie de purge du filtre à carburant, sa fermeture papillon noire, et le poussoir noir juste derrière le panneau", "[M] LVYd, F-HAHF ; [E] épaisseur, rôle du poussoir", (0, -8, 0), densite=1.2)); return L


def LIGNES():
    C = np.array(adouci(CARB, R_CARB, 15)); C = np.r_[C, C[:1]]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.unique(np.r_[d, np.arange(0, d[-1], 1.4)]); Q = np.stack([np.interp(t, d, C[:, i]) for i in (0, 1)], 1)
    return [dict(genre="joint", largeur=.045, P=[tuple(float(c) for c in q) for q in TC.ventre(Q)])]


def etiquettes():
    """etiquettes posees sur les pieces : dessinees par dessins_fus_coffre.py, sauf la plaque 17 qui va sur le capot (sans effet si CAPOT_INF n'est pas dans la scene)."""
    L = []; v = lambda q: tuple(float(c) for c in q)

    def pose(nom, sur, o, n, x, libelle, ref, **k): l, h = DE.TAILLES[nom]; L.append(dict(nom=nom, sur=sur, o=v(o), n=v(n), x=v(x), l=l, h=h, libelle=libelle, ref=ref, **k))
    y = 5.17; a = K.bord(y, False) + 3.65; q = KS.de_points([[float(x_peau(np.array([y]), a, 0)[0]), y, a]]); pose("coffre_charge", "SOUTE_PORTE_DOUBLURE", KS.point(q, -1.045)[0], -KS.normale(q)[0], (0, 0, -1), "Placard de charge maximale du coffre avant : 50 kg", "[O] texte, plaquette n° 5 ; [M] place sur LVYd")
    g = lambda u, a: np.array([(u, a)]); q = KC.flanc([(-69.50, -17.0)]); pass
    q = g(-.73, -69.28); pose("gpu_trappe_notice", "GPU_TRAPPE_PEAU", KC.point(q, 0)[0], KC.normale(q)[0], (0, 0, -1), "Étiquette de la trappe de la prise de parc", "[M] place et taille ; [E] contenu")
    q = g(-.82, -69.43); pose("gpu_trappe_lignes", "GPU_TRAPPE_CADRE", KC.point(q, -.105)[0], -KC.normale(q)[0], (0, 0, -1), "Deux lignes claires sur la bande intérieure de la trappe", "[M] place, LVYd ; [E] contenu")
    for n, (x0, x1, a0, a1) in PERFORE: xm, am = (x0 + x1) / 2, (a0 + a1) / 2; o = INCL @ np.array([xm, Y_TAB, am, 1.0]); pose(n, "SOUTE_TABLETTE", o[:3], INCL[:3, :3] @ np.array([0, -1.0, 0]), (1.0, 0, 0), "Trous de la tablette du coffre : rangs en quinconce", "[M] pas des trous mesuré par autocorrélation sur LVYd")
    pose("calculateur", "SOUTE_CALCULATEUR", H_CAL(X_E, Y_E + 3.03, 3.45), (1, 0, 0), (0, 0, -1), "Plaque du calculateur : FADEC, voies A et B", "[O] noms donnés par le manuel ; [E] plaque")
    pose("coffre_eps", "SOUTE_ELEC", (12.70, 11.35, -84.60), (1, 0, 0), (0, 0, -1), "Plaque du coffret électrique (EPS)", "[O] nom, contenu et place du coffret, manuel 7.9 ; [E] plaque"); pose("coffre_dctu", "SOUTE_DCTU", H_CAL(4.75, 3.95, 1.62), (1, 0, 0), (0, 0, -1), "Plaque du boîtier de données du moteur", "[O] nom, manuel 7.15.8 ; [E] plaque")
    if M_HOUSSE: pose("coffre_housse", "SOUTE_HOUSSES_FERRURES", M_HOUSSE[0][0], M_HOUSSE[0][1], M_HOUSSE[0][2], "Marquage blanc de la housse rouge", "[E]")
    pose("coffret_creme", "SOUTE_COFFRET_CREME", (21.41, -2.02, A_AV - 1.25), (0, 0, -1), (-1, 0, 0), "Étiquette blanche à filet noir du coffret crème", "[M] place, taille, filet noir, LVY1 ; [E] contenu"); return L


def pieces():
    L = cadre() + porte() + loquets() + compas() + parois() + tablette() + arrimage() + remorquage() + housses() + verrou() + calculateur() + trappe() + prise() + cable_parc() + filtre(); DECORS[:] = etiquettes(); return L
