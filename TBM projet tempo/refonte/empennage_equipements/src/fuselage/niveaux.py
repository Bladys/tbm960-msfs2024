# -*- coding: utf-8 -*-
"""Outils des niveaux de detail du moteur et du capot : faces visibles, simplification, controle des UV, assemblage des noeuds."""
import math, os, time
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import msfs

IN = .0254
PART = tuple(int(x) for x in os.environ["VIS_PART"].split("/")) if os.environ.get("VIS_PART") else None      # calcul reparti entre plusieurs Blender (voir faces_cachees.sh) : chacun sa part des faces


def _part(K, pol): return K if PART is None else K[pol[K] % PART[1] == PART[0]]


def lis(col, prop, k, t=np.float32):
    a = np.zeros(len(col) * k, t); col.foreach_get(prop, a); return a.reshape(-1, k) if k > 1 else a


def tris(me):
    me.calc_loop_triangles(); return lis(me.loop_triangles, "loops", 3, np.int32)


def uvs(me):
    return lis(me.uv_layers["UVMap"].data, "uv", 2)


def ecrit_uv(me, u):
    me.uv_layers["UVMap"].data.foreach_set("uv", np.asarray(u, np.float32).ravel()); me.update()


# ------------------------------------------------------------------ faces jamais visibles
def visibles(cibles, masques, rayons=48, portee=3.0, insiste=320):
    """cibles, masques : listes (objet, matrice monde). Une face est gardee des qu'un rayon s'echappe d'un de ses points.
    Les points sont pris sur les triangles memes de l'obstacle : une facette vrillee ne se cache donc jamais elle-meme.
    insiste : seconde chance des faces encore cachees, avec autant de rayons tires au hasard (vues etroites, au fond d'un conduit)."""
    i = np.arange(rayons) + .5; ph = math.pi * (1 + 5 ** .5) * i; u = i / rayons; D = np.stack([np.sqrt(u) * np.cos(ph), np.sqrt(u) * np.sin(ph), np.sqrt(1 - u)], 1)
    V, F, n = [], [], 0

    def monde(o, M):
        return lis(o.data.vertices, "co", 3).astype(float) @ np.array(M)[:3, :3].T + np.array(M)[:3, 3]

    def triangles(me):
        t = tris(me); return lis(me.loops, "vertex_index", 1, np.int32)[t], lis(me.loop_triangles, "polygon_index", 1, np.int32)
    for o, M in masques:
        co = monde(o, M); V.append(co); F.append(triangles(o.data)[0] + n); n += len(co)
    t = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist()); out = {}; alea = np.random.default_rng(5)
    h, a = alea.random(65536), alea.random(65536) * 2 * math.pi; HASARD = np.stack([np.sqrt(1 - h * h) * np.cos(a), np.sqrt(1 - h * h) * np.sin(a), h], 1); COINS = alea.dirichlet((1, 1, 1), 65536)
    for o, M in cibles:
        me = o.data; co = monde(o, M); T, pol = triangles(me); g = np.zeros(len(me.polygons), bool); Q = co[T]; N = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); L = np.linalg.norm(N, axis=1)
        for k in _part(np.argsort(-L), pol):                               # les plus grands triangles d'abord
            if g[pol[k]] or L[k] < 1e-13:
                continue
            q = Q[k]; nn = N[k] / L[k]; aire = L[k] / 2 / IN ** 2; c = q.mean(0); x = np.cross(nn, (0, 0, 1) if abs(nn[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(nn, x); W = [Vector(w) for w in (D @ np.stack([x, y, nn])).tolist()]
            pts = [c] + [c + .82 * (z - c) for z in q]
            if aire > .3:                                                  # grand triangle : grille de points supplementaires
                m = min(6, int(math.sqrt(aire) / .5) + 1); pts += [c + f * (z - c) for f in np.linspace(.2, .97, m) for z in np.vstack([q + (np.roll(q, -1, 0) - q) * h for h in np.linspace(0, .75, min(4, m))])]
            for z in pts:
                z = Vector(z + nn * 3e-5)
                if any(t.ray_cast(z, w, portee)[0] is None for w in W):
                    g[pol[k]] = True; break
        for k in _part(np.nonzero(~g[pol] & (L > 1e-13))[0], pol) if insiste else ():
            if g[pol[k]]:
                continue
            nn = N[k] / L[k]; x = np.cross(nn, (0, 0, 1) if abs(nn[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); d = int(alea.integers(0, 65536 - insiste)); R = HASARD[d:d + insiste] @ np.stack([x, np.cross(nn, x), nn]); Z = COINS[d:d + insiste] @ Q[k] + nn * 3e-5
            for z, w in zip(Z.tolist(), R.tolist()):
                if t.ray_cast(Vector(z), Vector(w), portee)[0] is None:
                    g[pol[k]] = True; break
        out[o.name] = g
    return out


# ------------------------------------------------------------------ piece d'origine : ou lire l'image
def reunis(n, E):
    """Numero de groupe de chacun des n elements relies par les paires E."""
    l = np.arange(n)
    while len(E):
        m = np.minimum(l[E[:, 0]], l[E[:, 1]]); q = l.copy(); np.minimum.at(q, l[E[:, 0]], m); np.minimum.at(q, l[E[:, 1]], m)
        while True:
            r = q[q]
            if (r == q).all():
                break
            q = r
        if (q == l).all():
            break
        l = q[l]
    return l


class Origine:
    """Une piece au niveau 0 : rend la coordonnee d'image du point de sa surface le plus proche d'un point de l'espace, dans l'ilot voulu et du bon cote de la tole."""

    def __init__(self, me):
        t = tris(me); self.co, self.T, self.U = lis(me.vertices, "co", 3).astype(float), lis(me.loops, "vertex_index", 1, np.int32)[t], uvs(me)[t].astype(float)
        _, k = np.unique(np.c_[self.T.ravel(), np.round(self.U.reshape(-1, 2) * 65536)], axis=0, return_inverse=True); k = k.reshape(-1, 3); self.ilot = reunis(int(k.max()) + 1, np.vstack([k[:, :2], k[:, 1:]]))[k[:, 0]]
        self.tout, self.arbres = BVHTree.FromPolygons(self.co.tolist(), self.T.tolist()), {}

    def face(self, p, n):
        """Face la plus proche de p, tournee du meme cote que n ; None s'il n'y en a pas a moins de 8 pouces."""
        p, n = Vector(p), Vector(n); _, m, i, _ = self.tout.find_nearest(p)
        if i is not None and m.dot(n) > .4:
            return i
        for r in (.4, 1.5, 4, 8):
            L = [(d, i) for _, m, i, d in self.tout.find_nearest_range(p, r * IN) if m.dot(n) > .4]
            if L:
                return min(L)[1]
        return None

    def uv(self, p, k):
        """Coordonnee d'image du point de l'ilot k le plus proche de p."""
        if k not in self.arbres:
            f = np.nonzero(self.ilot == k)[0]; s, j = np.unique(self.T[f], return_inverse=True); self.arbres[k] = (f, BVHTree.FromPolygons(self.co[s].tolist(), j.reshape(-1, 3).tolist()))
        f, a = self.arbres[k]; q, _, i, _ = a.find_nearest(Vector(p)); i = f[i]; A, B, C = self.co[self.T[i]]; e, g, h = B - A, C - A, np.array(q) - A; ee, eg, gg, he, hg = e @ e, e @ g, g @ g, h @ e, h @ g; z = ee * gg - eg * eg
        if z < 1e-24:
            return self.U[i, 0]
        v, w = (gg * he - eg * hg) / z, (ee * hg - eg * he) / z; w_ = np.clip([1 - v - w, v, w], 0, 1); return w_ / w_.sum() @ self.U[i]


ORIGINES = {}                                                                     # nom de piece -> Origine ; une seule construction pour tous les niveaux


def origine(o):
    if o.name not in ORIGINES:
        ORIGINES[o.name] = Origine(o.data)
    return ORIGINES[o.name]


# ------------------------------------------------------------------ masque des ilots UV
class Masque:
    """Ilots d'un atlas en basse definition : reconnait un triangle simplifie qui deborde de son ilot, et lui donne la teinte d'un seul point.
    piece : objet du niveau 0 dont vient le maillage allege ; recale : l'image y est relue en chaque sommet, au lieu de suivre l'allegement qui la fait glisser."""
    piece, recale, MARGE = None, False, 12.0                                      # MARGE : pixels cuits autour de chaque ilot

    def __init__(self, objs, taille, n=1024):
        self.n, self.taille = n, taille; m = np.zeros((n, n), bool)
        for o in objs:
            U = uvs(o.data)[tris(o.data)] * n
            if not len(U):
                continue
            d = np.abs(U - np.roll(U, 1, 1)).max((1, 2)); k = np.ceil(1.35 ** np.ceil(np.log(np.maximum(d * 1.5, 1)) / math.log(1.35))).astype(int)
            for q in np.unique(k):
                i, j = np.meshgrid(np.arange(q + 1), np.arange(q + 1)); f = i + j <= q; W = np.stack([i[f], j[f], q - i[f] - j[f]], 1) / q; S = U[k == q]
                for a in range(0, len(S), 4000):
                    P = np.clip(np.einsum("kb,tbd->tkd", W, S[a:a + 4000]).astype(int), 0, n - 1).reshape(-1, 2); m[P[:, 1], P[:, 0]] = True
        for ax in (0, 1):
            m = m | np.roll(m, 1, ax) | np.roll(m, -1, ax)
        self.m = m

    def dedans(self, u):
        p = np.clip((u * self.n).astype(int), 0, self.n - 1); return self.m[p[..., 1], p[..., 0]]

    def repare(self, me, ppi):
        U, T, co = uvs(me), tris(me), lis(me.vertices, "co", 3) / IN; vi = lis(me.loops, "vertex_index", 1, np.int32); A = co[vi[T]]; N = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); C = A.mean(1); O = origine(self.piece) if self.piece else None; F = {}
        if O and self.recale:                                                     # chaque sommet relit sa place dans l'image, dans l'ilot de la tole que le triangle remplace
            lu = {}
            for j, t in enumerate(T):
                F[j] = f = O.face(C[j] * IN, N[j])
                if f is None:
                    continue
                for i in t:
                    k = (vi[i], O.ilot[f])
                    if k not in lu:
                        lu[k] = O.uv(co[vi[i]] * IN, k[1])
                    U[i] = lu[k]
        W = np.array([(1/3, 1/3, 1/3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)]); hors = ~self.dedans(np.einsum("kb,tbd->tkd", W, U[T]))
        l3 = np.linalg.norm(A - np.roll(A, 1, 1), axis=2); l2 = np.linalg.norm(U[T] - np.roll(U[T], 1, 1), axis=2) * self.taille; ko = hors.any(1) | ((l2 / np.maximum(l3, 1e-3)).max(1) > 2.6 * ppi); n = 0
        for j in np.nonzero(ko)[0]:
            t = T[j]; f = F[j] if j in F else O.face(C[j] * IN, N[j]) if O else None
            if f is not None and self.recale and all(np.linalg.norm(W[k] @ U[t] - O.uv(W[k] @ A[j] * IN, O.ilot[f])) * self.taille < self.MARGE for k in range(7)):
                continue                                                          # il ne depasse que dans la marge cuite autour de l'ilot : son image est bonne
            if f is not None:                                                     # la teinte de l'endroit qu'il remplace, pas celle d'un de ses coins : trois grandes taches rouges couvraient le flanc gris
                u = O.uv(C[j] * IN, O.ilot[f])
            else:
                c = np.nonzero(self.dedans(U[t]))[0]; u = U[t[c[0] if len(c) else 0]].copy()
            U[t] = u + np.array([(0, 0), (.8, 0), (0, .8)]) / self.taille; n += 1
        if n or self.recale:
            ecrit_uv(me, U)
        return n


# ------------------------------------------------------------------ simplification
def composantes(me):
    """Numero de morceau connexe de chaque sommet."""
    return reunis(len(me.vertices), lis(me.edges, "vertices", 2, np.int32))


def garde_faces(me, g):
    """Ne conserve que les faces dont le masque est vrai."""
    if g.all():
        return
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~g)[0]], context="FACES"); bm.to_mesh(me); bm.free()


def sans_petits(me, seuil, surface=0.0):
    """Retire les morceaux dont la diagonale (pouces) ou la surface (pouces carres) est sous le seuil : visserie, puis tubes fins."""
    if not (seuil or surface) or not len(me.vertices):
        return
    l = composantes(me); co = lis(me.vertices, "co", 3) / IN; lo = np.full((len(l), 3), 1e9); hi = -lo; np.minimum.at(lo, l, co); np.maximum.at(hi, l, co); d = np.linalg.norm(hi - lo, axis=1)[l]
    m = np.array([l[p.vertices[0]] for p in me.polygons]); a = np.bincount(m, lis(me.polygons, "area", 1) / IN ** 2, len(l)); garde_faces(me, (d[m] >= seuil) & (a[m] >= surface))


def applique(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); v = o.data; o.data = me; me.validate(clean_customdata=False)
    if v.users == 0:
        bpy.data.meshes.remove(v)


def adoucit(me, angle=42):
    if "custom_normal" in me.attributes:
        me.attributes.remove(me.attributes["custom_normal"])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(angle)); me.update()


def arete_moyenne(me):
    """Longueur d'arete typique en pouces."""
    a = sum(p.area for p in me.polygons) / IN ** 2; n = max(1, len(tris(me))); return math.sqrt(2.31 * a / n)


def separe_coutures(me):
    """Separe les aretes ou la texture change d'ilot : l'allegement ne melange plus deux endroits de l'image (la livree d'une gouverne se dechirait)."""
    bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active; L = []
    for e in bm.edges:
        if len(e.link_loops) == 2:
            a, b = e.link_loops
            if a.vert != b.vert and ((a[uv].uv - b.link_loop_next[uv].uv).length > 1e-5 or (a.link_loop_next[uv].uv - b[uv].uv).length > 1e-5): L.append(e)
    if L: bmesh.ops.split_edges(bm, edges=L); bm.to_mesh(me)
    bm.free(); return len(L)


ANGLE = 42                                                                       # aretes plus vives que cela (degres) : gardees nettes apres allegement ; une arete nette double ses sommets


def simplifie(o, part, angle=None, coutures=False):
    angle = angle or ANGLE
    if part < 1 and len(o.data.polygons):
        if coutures: separe_coutures(o.data)
        d = o.modifiers.new("d", "DECIMATE"); d.decimate_type = "COLLAPSE"; d.ratio = part; d.use_collapse_triangulate = True; applique(o); adoucit(o.data, angle)
        w = o.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True; applique(o)


# ------------------------------------------------------------------ noeuds
def assemble(morceaux, nom, coll, parent, inverse):
    """Fusionne les morceaux en un seul maillage, dans le repere du noeud parent ; un sous-ensemble par materiau."""
    morceaux = [o for o in morceaux if len(o.data.polygons)]
    if not morceaux:
        return None, 0
    for o in morceaux:
        msfs.couleur_blanche(o.data)
    bpy.ops.object.select_all(action="DESELECT")
    for o in morceaux:
        o.select_set(True)
    bpy.context.view_layer.objects.active = morceaux[0]
    if len(morceaux) > 1:
        bpy.ops.object.join()
    o = morceaux[0]; me = o.data; me.transform(inverse); o.name = nom; me.name = nom
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o); o.parent = parent; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix(); msfs.couleur_blanche(me); return o, len(tris(me))
