# -*- coding: utf-8 -*-
import io
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/src/fuselage/"
def remplace(f, L):
    t = io.open(S + f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")
    for a, b in L:
        assert t.count(a) == 1, (f, t.count(a), a[:80]); t = t.replace(a, b)
    io.open(S + f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print(f, "ok", "crlf" if crlf else "lf")

NEUF = '''# ------------------------------------------------------------------ piece d'origine : ou lire l'image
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
'''
VIEUX = '''# ------------------------------------------------------------------ masque des ilots UV
class Masque:
    """Ilots d'un atlas en basse definition : reconnait un triangle simplifie qui deborde de son ilot, et lui donne la teinte d'un seul point."""
'''
VR = '''    def repare(self, me, ppi):
        U, T, co = uvs(me), tris(me), lis(me.vertices, "co", 3) / IN; vi = lis(me.loops, "vertex_index", 1, np.int32)
        W = np.array([(1/3, 1/3, 1/3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)]); hors = ~self.dedans(np.einsum("kb,tbd->tkd", W, U[T]))
        A = co[vi[T]]; l3 = np.linalg.norm(A - np.roll(A, 1, 1), axis=2); l2 = np.linalg.norm(U[T] - np.roll(U[T], 1, 1), axis=2) * self.taille; ko = hors.any(1) | ((l2 / np.maximum(l3, 1e-3)).max(1) > 2.6 * ppi)
        for t in T[ko]:
            c = np.nonzero(self.dedans(U[t]))[0]; U[t] = U[t[c[0] if len(c) else 0]] + np.array([(0, 0), (.8, 0), (0, .8)]) / self.taille
        if ko.any():
            ecrit_uv(me, U)
        return int(ko.sum())
'''
NR = '''    def repare(self, me, ppi):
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
'''
VC = '''    n = len(me.vertices); E = lis(me.edges, "vertices", 2, np.int32); l = np.arange(n)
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
'''
NC = '''    return reunis(len(me.vertices), lis(me.edges, "vertices", 2, np.int32))
'''
remplace("niveaux.py", [(VIEUX, NEUF), (VR, NR), (VC, NC)])
PV = '''def cles(c): return [(i, AF.valeur(c, i)) for i in AF.images(c)]
'''
PN = '''def cles(c): return [(i, AF.valeur(c, i)) for i in AF.images(c)]


RECALE = ("PEAU_", "PC_TOLE", "PP_PEAU", "SOUTE_PORTE_PEAU", "ISSUE_PEAU", "QUEUE_", "KARMAN_")      # toles peintes : l'image est relue sur la vraie tole en chaque sommet allege ; les bandes se cassaient au raccord des deux peintures


def morceau(nom, q, niv, faire=E.morceau):
    """Une piece au niveau q ; la reparation de l'image connait sa piece d'origine."""
    for m in E.MASQUE.values(): m.piece, m.recale = SRC[nom], nom.startswith(RECALE)
    return faire(nom, q, niv)


E.morceau = morceau
'''
remplace("exporter_fus.py", [(PV, PN)])
