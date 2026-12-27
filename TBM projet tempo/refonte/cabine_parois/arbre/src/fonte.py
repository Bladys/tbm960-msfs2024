# -*- coding: utf-8 -*-
"""Pieces de fonderie et de forge : volumes simples reunis par des conges, comme une vraie piece moulee.

Un volume est un champ : fonction f(P) -> distance signee en pouces (negative dedans), P = tableau (n, 3) dans le repere choisi (T ou H).
  primitives   : boule, capsule, cylindre, pave, prisme, tourne, tore, plan, boudin
  combinaisons : union(f, g, ..., r=conge), moins(f, g, ..., r=arrondi), inter(f, g, r=arrondi), gonfle(f, d), place(f, M), miroir(f, axe)
Puis coule(f, lo, hi, nom, triangles=..., fin=..., M=...) rend un objet Blender : maillage OpenVDB, reduction au budget demande,
normales exactes lues sur le champ (les conges restent lisses, les aretes vives restent nettes), UV depliees par regions."""
import math, time
import numpy as np
import bpy, bmesh
from concurrent.futures import ThreadPoolExecutor
from geo import IN, VERS_BLENDER, matiere

RAD = math.pi / 180


def _v(p): return np.asarray(p, float)
def _n(v): v = _v(v); return v / max(np.linalg.norm(v), 1e-12)


# ================================================================== primitives
def boule(c, r):
    c = _v(c); return lambda P: np.linalg.norm(P - c, axis=1) - r


def capsule(a, b, ra, rb=None):
    """Cone a bouts ronds de a (rayon ra) a b (rayon rb), distance exacte."""
    a, b = _v(a), _v(b); rb = ra if rb is None else rb; ba = b - a; l = float(np.linalg.norm(ba)); u = ba / max(l, 1e-12); s = float(np.clip((ra - rb) / max(l, 1e-9), -.999, .999)); c = math.sqrt(1 - s * s)

    def f(P):
        w = P - a; y = w @ u; x = np.linalg.norm(w - y[:, None] * u, axis=1); k = c * y - s * x
        return np.where(k < 0, np.hypot(x, y) - ra, np.where(k > c * l, np.hypot(x, y - l) - rb, c * x + s * y - ra))
    return f


def cylindre(a, b, r, ch=.02, rb=None):
    """Cylindre (ou tronc de cone si rb) a bouts plats de a vers b ; ch : arrondi des aretes."""
    a, b = _v(a), _v(b); l = float(np.linalg.norm(b - a)); u = (b - a) / max(l, 1e-12); rb = r if rb is None else rb; k = (rb - r) / max(l, 1e-9); c = 1 / math.sqrt(1 + k * k)

    def f(P):
        w = P - a; y = w @ u; x = np.linalg.norm(w - y[:, None] * u, axis=1); d1 = (x - (r + k * y)) * c + ch; d2 = np.abs(y - l / 2) - l / 2 + ch
        return np.minimum(np.maximum(d1, d2), 0) + np.hypot(np.maximum(d1, 0), np.maximum(d2, 0)) - ch
    return f


def pave(M, l, h, e, r=.03):
    """Pave centre sur le repere M (4x4), cotes l, h, e suivant ses axes X, Y, Z ; r : arrondi."""
    I = np.linalg.inv(_v(M)); D = np.array([l, h, e]) / 2 - r

    def f(P):
        q = np.abs(P @ I[:3, :3].T + I[:3, 3]) - D; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
    return f


def _polygone(C):
    """Distance signee a un polygone ferme du plan : tableau (n, 2) -> (n,)."""
    C = _v(C); D = np.roll(C, -1, 0) - C; L2 = np.maximum((D * D).sum(1), 1e-18)

    def f(Q):
        d = np.full(len(Q), 1e18); s = np.ones(len(Q))
        for (cx, cy), (dx, dy), l2, (ex, ey) in zip(C, D, L2, np.roll(C, -1, 0)):
            wx, wy = Q[:, 0] - cx, Q[:, 1] - cy; t = np.clip((wx * dx + wy * dy) / l2, 0, 1); d = np.minimum(d, (wx - dx * t) ** 2 + (wy - dy * t) ** 2)
            a, b, c = Q[:, 1] >= cy, Q[:, 1] < ey, dx * wy > dy * wx; s = np.where((a & b & c) | (~a & ~b & ~c), -s, s)
        return s * np.sqrt(d)
    return f


def prisme(contour, M, z0, z1, r=.03, depouille=0.0):
    """Contour ferme du plan XY du repere M, extrude de z0 a z1 suivant Z ; r : arrondi des aretes ; depouille : retrait en pouces par pouce, vers z1."""
    I = np.linalg.inv(_v(M)); g = _polygone(contour)

    def f(P):
        q = P @ I[:3, :3].T + I[:3, 3]; d1 = g(q[:, :2]) + r + depouille * (q[:, 2] - z0); d2 = np.abs(q[:, 2] - (z0 + z1) / 2) - (z1 - z0) / 2 + r
        return (np.minimum(np.maximum(d1, d2), 0) + np.hypot(np.maximum(d1, 0), np.maximum(d2, 0)) - r) / math.sqrt(1 + depouille ** 2)
    return f


def tourne(profil, M, r=0.0):
    """Solide de revolution autour de l'axe Z du repere M ; profil ferme [(z, rayon)], l'axe compris si la piece est pleine ; r : arrondi exterieur."""
    I = np.linalg.inv(_v(M)); C = _v(profil); g = _polygone(C)

    def f(P):
        q = P @ I[:3, :3].T + I[:3, 3]; return g(np.stack([q[:, 2], np.hypot(q[:, 0], q[:, 1])], 1)) - r
    return f


def tore(M, R, r):
    I = np.linalg.inv(_v(M))

    def f(P):
        q = P @ I[:3, :3].T + I[:3, 3]; return np.hypot(np.hypot(q[:, 0], q[:, 1]) - R, q[:, 2]) - r
    return f


def plan(p, n):
    """Demi-espace : l'interieur est du cote oppose a la normale n."""
    p, n = _v(p), _n(n); return lambda P: (P - p) @ n


def boudin(points, rayons, plat=None):
    """Tube a rayon variable le long d'une ligne brisee (la donner fine dans les coudes). plat = (direction, k) : section aplatie k fois suivant une direction."""
    Q = _v(points); R = np.broadcast_to(_v(rayons), len(Q)) if np.ndim(rayons) == 0 or len(np.atleast_1d(rayons)) == 1 else _v(rayons)
    if plat is not None:
        d, k = _n(plat[0]), float(plat[1]); A = np.eye(3) + (1 / k - 1) * np.outer(d, d); S = [capsule(A @ a, A @ b, ra, rb) for a, b, ra, rb in zip(Q[:-1], Q[1:], R[:-1], R[1:])]; m = min(1.0, k)
        return lambda P: np.minimum.reduce([s(P @ A.T) for s in S]) * m
    S = [capsule(a, b, ra, rb) for a, b, ra, rb in zip(Q[:-1], Q[1:], R[:-1], R[1:])]; return lambda P: np.minimum.reduce([s(P) for s in S])


# ================================================================== combinaisons
def _u2(a, b, r):
    return np.minimum(a, b) if r <= 0 else np.maximum(r, np.minimum(a, b)) - np.hypot(np.maximum(r - a, 0), np.maximum(r - b, 0))


def _i2(a, b, r):
    return np.maximum(a, b) if r <= 0 else np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))


def union(*F, r=0.0):
    """Reunion ; r : rayon des conges aux raccords. L'ordre compte peu ; pour des conges differents, imbriquer les appels."""
    def f(P):
        d = F[0](P)
        for g in F[1:]:
            d = _u2(d, g(P), r)
        return d
    return f


def moins(A, *F, r=0.0):
    """A prive des volumes suivants ; r : arrondi de l'arete de coupe."""
    def f(P):
        d = A(P)
        for g in F:
            d = _i2(d, -g(P), r)
        return d
    return f


def inter(*F, r=0.0):
    def f(P):
        d = F[0](P)
        for g in F[1:]:
            d = _i2(d, g(P), r)
        return d
    return f


def gonfle(f, d): return lambda P: f(P) - d
def place(f, M): I = np.linalg.inv(_v(M)); return lambda P: f(P @ I[:3, :3].T + I[:3, 3])          # f decrit dans le repere local de M (isometrie)
def miroir(f, axe=0): S = np.ones(3); S[axe] = -1; return lambda P: f(P * S)


# ================================================================== maillage
def _par_paquets(f, P, n=60000):
    if len(P) <= n:
        return f(P)
    L = [P[i:i + n] for i in range(0, len(P), n)]
    with ThreadPoolExecutor(8) as ex:
        return np.concatenate(list(ex.map(f, L)))


def gradient(f, P, h=.004):
    """Normale exterieure du champ aux points P."""
    n = len(P); Q = np.concatenate([P + d for d in np.vstack([np.eye(3), -np.eye(3)]) * h]); d = _par_paquets(f, Q).reshape(6, n); g = (d[:3] - d[3:]).T / (2 * h); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def _projette(f, P, tours=2, lim=.05):
    for _ in range(tours):
        d = _par_paquets(f, P); P = P - np.clip(d, -lim, lim)[:, None] * gradient(f, P)
    return P


def maille(f, lo, hi, pas=.05):
    """Sommets (n, 3) et triangles (m, 3) de la surface f = 0 dans la boite lo-hi. pas : maille de la grille, en pouces."""
    import openvdb as vdb
    lo, hi = _v(lo) - 3 * pas, _v(hi) + 3 * pas; n = np.ceil((hi - lo) / pas).astype(int) + 1; B = 12; nb = -(-n // B); fond = 4 * pas
    c = np.stack(np.meshgrid(*[lo[i] + (np.arange(nb[i]) * B + (B - 1) / 2) * pas for i in range(3)], indexing="ij"), -1).reshape(-1, 3); d = _par_paquets(f, c); demi = math.sqrt(3) * B / 2 * pas
    A = np.repeat(np.repeat(np.repeat(np.clip(d, -fond, fond).reshape(nb).astype(np.float32), B, 0), B, 1), B, 2); actif = np.abs(d) < 1.6 * demi + fond; o = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing="ij"), -1).reshape(-1, 3)
    I = np.stack(np.unravel_index(np.nonzero(actif)[0], nb), 1) * B; G = (I[:, None, :] + o[None]).reshape(-1, 3); v = np.empty(len(G), np.float32); m = 400000
    for i in range(0, len(G), m):
        v[i:i + m] = _par_paquets(f, lo + G[i:i + m] * pas)
    A[G[:, 0], G[:, 1], G[:, 2]] = np.clip(v, -fond, fond); g = vdb.FloatGrid(fond); g.copyFromArray(A, tolerance=0.0); V, T, Q = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    if not len(V):
        raise SystemExit("champ vide : la surface ne passe pas dans la boite")
    F = [np.asarray(T, np.int64).reshape(-1, 3)] + ([np.asarray(Q, np.int64)[:, [0, 1, 2]], np.asarray(Q, np.int64)[:, [0, 2, 3]]] if len(Q) else []); F = np.vstack(F); V = lo + np.asarray(V, float) * pas; V = _projette(f, V, 2, pas)
    a, b, c_ = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; N = np.cross(b - a, c_ - a); k = np.linalg.norm(N, axis=1) > 1e-10; F, N = F[k], N[k]
    if (N * gradient(f, V[F].mean(1))).sum(1).mean() < 0:                                              # orientation vers l'exterieur
        F = F[:, ::-1]
    return V, F


def _regions(V, F, D, tours=30, poids=.55):
    """Une etiquette de direction par face, lissee entre voisines : donne de grands ilots UV peu deformes."""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; N = np.cross(b - a, c - a); A = np.linalg.norm(N, axis=1); N /= np.maximum(A, 1e-12)[:, None]; S = N @ D.T
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); K = E[:, 0] * (F.max() + 1) + E[:, 1]; o = np.argsort(K, kind="stable"); K = K[o]; fa = np.tile(np.arange(len(F)), 3)[o]; d = np.nonzero(K[1:] == K[:-1])[0]; i, j = fa[d], fa[d + 1]
    L = S.argmax(1); nb = np.bincount(np.r_[i, j], minlength=len(F)); w = np.linalg.norm(V[E[o][d, 0]] - V[E[o][d, 1]], axis=1); W = np.maximum(np.bincount(np.r_[i, j], np.r_[w, w], len(F)), 1e-9)
    for _ in range(tours):
        H = np.zeros_like(S)
        for p, q in ((i, j), (j, i)):
            np.add.at(H, (p, L[q]), w)
        L2 = np.where((S > -.05), S + poids * H / W[:, None], -9).argmax(1)
        if (L2 == L).all():
            break
        L = L2
    return L, (i, j)


def _depliage(o, D, separe=False):
    """Coutures aux frontieres des regions, puis depliage. Les tres petites regions sont rendues a leur voisine ; separe : jamais a une voisine de finition differente (un petit trou etire sinon la texture autour de lui)."""
    me = o.data; n = len(me.polygons); F = np.empty(n * 3, np.int32); me.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 3).astype(np.int64); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); L, (i, j) = _regions(V, F, D); meme = True
    if separe: Mi = np.empty(n, np.int32); me.polygons.foreach_get("material_index", Mi); L = np.asarray(L) + 100 * Mi; meme = Mi[i] == Mi[j]
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; A = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    for _ in range(4):                                                                               # composantes connexes de meme etiquette
        lab = np.arange(n); m = L[i] == L[j]; p, q = i[m], j[m]
        while True:
            k = np.minimum(lab[p], lab[q]); l2 = lab.copy(); np.minimum.at(l2, p, k); np.minimum.at(l2, q, k); l2 = l2[l2]
            if (l2 == lab).all():
                break
            lab = l2
        aire = np.bincount(lab, A, n); petit = aire[lab] < .012 * A.sum() / max(1, 1)
        petit &= aire[lab] < .10 * IN * IN * 4
        x = petit[i] & (lab[i] != lab[j]) & meme; y = petit[j] & (lab[i] != lab[j]) & meme
        if not (x.any() or y.any()):
            break
        for s, t, z in ((i, j, x), (j, i, y)):
            cible = {}
            for u, w in zip(lab[s[z]], L[t[z]]):
                cible.setdefault(u, []).append(w)
            for u, w in cible.items():
                L[lab == u] = max(set(w), key=w.count)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for e in bm.edges:
        f = e.link_faces; e.seam = bool(len(f) != 2 or lab[f[0].index] != lab[f[1].index])
    bm.to_mesh(me); bm.free()
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=True, correct_aspect=False, margin=0.0); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT"); return len(np.unique(lab))


DIRECTIONS = np.vstack([np.eye(3), -np.eye(3)])


def coule(f, lo, hi, nom, triangles=8000, fin="peinture_blanche", M=None, pas=.05, zones=(), vif=.035, directions=None, bavard=True, separe=False):
    """Rend l'objet Blender de la piece moulee.
    f, lo, hi : champ et boite dans le repere de travail ; M : matrice 4x4 repere de travail -> repere du nez H (T2H pour la jambe ; None si f est deja en H)
    triangles : budget apres reduction ; zones : [(champ, finition)] : les faces dont le centre est dans ce champ prennent cette finition
    vif : rayon (pouces) au-dessous duquel une arete reste vive dans les normales"""
    t0 = time.time(); V, F = maille(f, lo, hi, pas); n0 = len(F); ob = None
    me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F.tolist()); ob = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(ob)
    if triangles and triangles < n0:
        m = ob.modifiers.new("d", "DECIMATE"); m.ratio = triangles / n0; m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data = m2; bpy.data.meshes.remove(me); me = m2
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = _projette(f, V.reshape(-1, 3), 2, .02); F = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 3)
    # normale de chaque coin : lue sur le champ un peu a l'interieur de la face, puis ramenee sur la surface
    C = V[F].mean(1); d = C[:, None] - V[F]; l = np.linalg.norm(d, axis=2, keepdims=True); Q = (V[F] + d * np.minimum(vif / np.maximum(l, 1e-9), .34)).reshape(-1, 3); Q = _projette(f, Q, 1, .03); N = gradient(f, Q); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; G = np.cross(b - a, c - a); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-12)
    Gr = np.repeat(G, 3, 0); mauvais = (N * Gr).sum(1) < .35; N[mauvais] = Gr[mauvais]                    # face reduite trop loin du champ : sa propre normale
    R = np.eye(4) if M is None else _v(M); W = np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER @ R; fins = [fin] * len(F)
    for z, nz in zones:
        for i in np.nonzero(_par_paquets(z, C) < 0)[0]:
            fins[i] = nz
    me.vertices.foreach_set("co", (V @ W[:3, :3].T + W[:3, 3]).ravel()); noms = list(dict.fromkeys(fins))
    for x in noms:
        me.materials.append(matiere(x))
    me.polygons.foreach_set("material_index", [noms.index(x) for x in fins]); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update()
    D = (DIRECTIONS if directions is None else _v(directions)); D = (D / np.linalg.norm(D, axis=1, keepdims=True)) @ (W[:3, :3] / IN).T; ni = _depliage(ob, D, separe)
    RN = W[:3, :3] / IN; me.normals_split_custom_set((N @ RN.T).tolist()); me.update(); ob["normales"] = "champ"; ob.name = nom; me.name = nom
    if bavard:
        print("   fonte %-24s %7d -> %6d triangles, %3d ilots, %.1f s" % (nom, n0, len(F), ni, time.time() - t0), flush=True)
    return ob
