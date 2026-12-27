# -*- coding: utf-8 -*-
"""forme.py : outils de forme propres a la zone plafond, au-dessus de socle/atelier.py. Longueurs locales en mm."""
import math, os, sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *
import pieces as P, repere as R, matieres as MA, gravures as G
from geo import Piece, somme, aire, cercle, tra, rot
from formes import rect, rentre, adouci
from mathutils.geometry import delaunay_2d_cdt

BA, HA = "BAS", "HAUT"


def empile(C, fin="noir_satin", fins=None, haut=True, bas=False, ferme=True):
    """Contours successifs [(x, y, z)..] de meme nombre de points (antihoraires vus de dessus) : bandes de quadrangles tournees vers l'exterieur. haut, bas : bouchons (True ou une finition)."""
    C = [np.asarray(c, float) for c in C]; n = len(C[0]); V = np.vstack(C); F, M = [], []; m = n if ferme else n - 1
    for i in range(len(C) - 1):
        for s in range(m): t = (s + 1) % n; F.append((i * n + s, i * n + t, (i + 1) * n + t, (i + 1) * n + s)); M.append(fins[i] if fins else fin)
    for ok, k, sg in ((haut, len(C) - 1, 1), (bas, 0, -1)):
        if ok:
            for f in bouchon(n, k * n, sg): F.append(f); M.append(ok if isinstance(ok, str) else (fins[-1 if sg > 0 else 0] if fins else fin))
    return Piece().ajoute(V, F, [[(0.0, 0.0)] * len(f) for f in F], M)


def bouchon(n, dep=0, sens=1):
    """Polygone ferme par des quadrangles, plus un triangle quand n est impair."""
    F = P.bouche(n, dep, 1); i = n // 2 - 1
    if n % 2: F.append((dep + i, dep + i + 1, dep + i + 2))
    return F if sens > 0 else [tuple(reversed(f)) for f in F]


def plan3(c, z):
    """Contour 2D -> 3D a la hauteur z."""
    c = np.asarray(c, float); return np.c_[c, np.full(len(c), float(z))]


def bloc(contour, prof, fin="noir_satin", fins=None, haut=True, bas=False):
    """Volume a contour quelconque convexe : prof [(retrait, z)] du pied au sommet."""
    c = contour if aire(contour) > 0 else contour[::-1]; return empile([plan3(rentre(c, d) if abs(d) > 1e-9 else c, z) for d, z in prof], fin, fins, haut, bas)


def capsule(l, h, n=6):
    r = l / 2; a = h / 2 - r; return [(r * math.cos(t), a + r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)] + [(r * math.cos(t), -a + r * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, n + 1)]


def dedans(c, G_):
    """Quels points G_ (k, 2) sont dans le contour c (regle paire)."""
    c = np.asarray(c, float); d = np.roll(c, -1, 0); x, y = G_[:, 0:1], G_[:, 1:2]; k = ((c[None, :, 1] > y) != (d[None, :, 1] > y)) & (x < (d - c)[None, :, 0] * (y - c[None, :, 1]) / np.where(np.abs((d - c)[None, :, 1]) < 1e-12, 1e-12, (d - c)[None, :, 1]) + c[None, :, 0]); return k.sum(1) % 2 == 1


def subdivise(c, pas, boucle=True):
    """Ajoute des points le long d'un contour pour qu'aucun cote ne depasse pas."""
    c = [np.asarray(q, float) for q in c]; out = []; n = len(c)
    for i in range(n if boucle else n - 1): a, b = c[i], c[(i + 1) % n]; k = max(1, math.ceil(np.linalg.norm(b - a) / pas - 1e-9)); out += [a + (b - a) * t / k for t in range(k)]
    if not boucle: out.append(c[-1])
    return np.array(out)


def peau(contour, trous=(), pas=(12.0, 24.0), fin="planche_satin", coupes=(), ecart=.42, seul=None):
    """Face plane triangulee (x, y, 0) tournee vers +z, percee, sans tranche. pas : maille interieure en x et y. coupes : segments [(x0, y0), (x1, y1)] ou la maille doit passer (limites d'ilots). Rend V (n, 2) et la liste des faces."""
    B = [np.asarray(contour, float)] + [np.asarray(t, float) for t in trous]; Q, E = [], []
    for b in B: o = len(Q); Q += [tuple(q) for q in b]; E += [(o + i, o + (i + 1) % len(b)) for i in range(len(b))]
    for a, b in coupes: o = len(Q); Q += [tuple(a), tuple(b)]; E.append((o, o + 1))
    lo, hi = B[0].min(0), B[0].max(0); nx, ny = max(1, round((hi[0] - lo[0]) / pas[0])), max(1, round((hi[1] - lo[1]) / pas[1])); g = np.stack(np.meshgrid(np.linspace(lo[0], hi[0], nx + 1)[1:-1], np.linspace(lo[1], hi[1], ny + 1)[1:-1]), -1).reshape(-1, 2)
    if len(g):
        S0 = np.vstack(B); S1 = np.vstack([np.roll(b, -1, 0) for b in B]); d = S1 - S0; t = np.clip(((g[:, None] - S0[None]) * d[None]).sum(2) / np.maximum((d ** 2).sum(1), 1e-9)[None], 0, 1); q = np.linalg.norm(g[:, None] - (S0[None] + t[..., None] * d[None]), axis=2).min(1); g = g[(q > ecart * min(pas)) & dedans(B[0], g)]
        for h in B[1:]:
            if len(g): g = g[~dedans(h, g)]
        Q += [tuple(p) for p in g]
    V, _, T, *_ = delaunay_2d_cdt([Vector(q) for q in Q], E, [], 0, 1e-6); V = np.array([v[:] for v in V]); c = np.array([V[list(t)].mean(0) for t in T]); k = dedans(B[0], c)
    for h in B[1:]: k &= ~dedans(h, c)
    F = [tuple(t) if aire(V[list(t)]) > 0 else tuple(reversed(t)) for t, b in zip(T, k) if b]; return V, F


def en_piece(V2, F, f, fin, uv=None):
    """Maille plane -> Piece par la fonction f(x, y) -> point 3D."""
    V = np.array([f(*q) for q in V2]); return Piece().ajoute(V, F, [[uv(V2[i], fa) if uv else tuple(V2[i]) for i in fa] for fa in F], fin)


def sans_ngones(o):
    """Coupe les faces de plus de quatre cotes en quadrangles et triangles."""
    bm = bmesh.new(); bm.from_mesh(o.data); f = [q for q in bm.faces if len(q.verts) > 4]
    if f: r = bmesh.ops.triangulate(bm, faces=f); bmesh.ops.join_triangles(bm, faces=list(r["faces"]), cmp_seam=False, cmp_sharp=False, cmp_uvs=False, cmp_vcols=False, cmp_materials=True, angle_face_threshold=math.radians(1), angle_shape_threshold=math.radians(40))
    bm.to_mesh(o.data); bm.free(); o.data.update(); return o


def finit(o, biseau=0.0, seg=1, angle=30.0, uv=True, coupe=50.0, quads=False):
    """Fin d'une forme basse : chanfrein, normales, textures."""
    if biseau: biseaute(o, biseau, seg, angle)
    if quads: quadrangles(o, 1.6)
    if uv: deplie(o, coupe)
    ponderees(o); return o


def paire(nom, M, fbas, fhaut=None, suff="H", biseau=0.0, bis_haut=None, uv=True, coupe=50.0, ab=30.0):
    """Une piece et sa forme haute. fbas, fhaut : Piece. bis_haut : largeur d'arrondi de la forme haute (4 pans)."""
    o = objet(fbas, nom, M, BA); finit(o, biseau, 1, ab, uv, coupe)
    if fhaut is not None:
        h = objet(fhaut, nom + "__" + suff, M, HA)
        if bis_haut: biseaute(h, bis_haut, 4, ab)
        h.data.set_sharp_from_angle(angle=math.radians(40))
    return o


def boite(l, h, p, cx=0.0, cy=0.0, z=0.0):
    """Pave l x h x p, pose en z."""
    return bloc([(cx - l / 2, cy - h / 2), (cx + l / 2, cy - h / 2), (cx + l / 2, cy + h / 2), (cx - l / 2, cy + h / 2)], [(0, z), (0, z + p)])


def tube_x(x0, x1, r, n, fin, fins=None, xs=None, bouts=(True, True), a0=0.0):
    """Cylindre d'axe X. xs : abscisses des coupures, fins : une finition par troncon."""
    X = xs or [x0, x1]; T = np.radians(a0) + 2 * np.pi * np.arange(n) / n; C = [np.c_[np.full(n, x), r * np.cos(T), r * np.sin(T)] for x in X]; return empile(C, fin, fins, bouts[1], bouts[0])


def creux(rangs, zf, rebord, prof_rebord, fin, fin_fond=None, sauf=None):
    """Creux de garniture. rangs : [(demi largeur, y)] de l'avant (-Y) vers l'arriere, contour symetrique ; zf(y) : fond ; prof_rebord : [(agrandi, z)] du bord exterieur vers le creux ; rebord(d) : contour agrandi de d, meme nombre de points que le contour des rangs.
    sauf : indices de bandes du fond a laisser ouvertes (faites a part). Rend une Piece."""
    D_ = [(w, y) for w, y in rangs]; k = len(D_); p = Piece(); cont = [(w, y) for w, y in D_] + [(-w, y) for w, y in reversed(D_)]          # antihoraire : droite de l'avant vers l'arriere, puis gauche
    A = [plan3(rebord(d), z) for d, z in prof_rebord]; p = p + empile(A + [np.array([(x, y, zf(y)) for x, y in cont])], fin, haut=False); V, F, M = [], [], []
    for i, (w, y) in enumerate(D_): V += [(w, y, zf(y)), (-w, y, zf(y))]
    for i in range(k - 1):
        if sauf and i in sauf: continue
        F.append((2 * i + 1, 2 * i, 2 * i + 2, 2 * i + 3)); M.append(fin_fond or fin)
    return p + Piece().ajoute(V, F, [[(0.0, 0.0)] * 4 for _ in F], M)
