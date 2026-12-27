# -*- coding: utf-8 -*-
"""Petite bibliotheque de solides pour Blender : maillages propres, UV en pouces."""
import math
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

RAD = math.pi / 180
SENS_SUIT = False                                       # vrai (moteur) : la marque de garde_sens suit chaque face a travers T, + et somme. Faux : comportement d'origine (train, helice), la marque ne vaut que pour la piece rendue par garde_sens


def rot(axe, deg):
    return np.array(Matrix.Rotation(deg * RAD, 4, axe))


def tra(x=0.0, y=0.0, z=0.0):
    return np.array(Matrix.Translation((x, y, z)))


def polaire(R, deg):
    return R * math.cos(deg * RAD), R * math.sin(deg * RAD)


class Piece:
    """Sommets (pouces), faces, UV par coin (pouces), finition par face."""

    def __init__(self):
        self.v = np.zeros((0, 3)); self.f = []; self.uv = []; self.m = []

    def ajoute(self, V, F, UV, fin):
        o = len(self.v)
        self.v = np.vstack([self.v, np.asarray(V, float).reshape(-1, 3)])
        self.f += [tuple(int(i) + o for i in f) for f in F]
        self.uv += [[(float(a), float(b)) for a, b in u] for u in UV]
        self.m += ([fin] * len(F)) if isinstance(fin, str) else list(fin)
        return self

    def T(self, M):
        p = Piece()
        p.v = (np.c_[self.v, np.ones(len(self.v))] @ np.asarray(M, float).T)[:, :3]
        if np.linalg.det(np.asarray(M, float)[:3, :3]) < 0:
            p.f = [tuple(reversed(f)) for f in self.f]; p.uv = [list(reversed(u)) for u in self.uv]
        else:
            p.f = list(self.f); p.uv = [list(u) for u in self.uv]
        p.m = list(self.m)
        if SENS_SUIT and (s := faces_gardees(self)) is not None:
            p.sens_f = s
        return p

    def __add__(self, o):
        p = Piece()
        p.v = np.vstack([self.v, o.v]); n = len(self.v)
        p.f = self.f + [tuple(i + n for i in f) for f in o.f]
        p.uv = self.uv + o.uv; p.m = self.m + o.m
        if SENS_SUIT and ((a := faces_gardees(self)) is not None) | ((b := faces_gardees(o)) is not None):
            p.sens_f = (a or [False] * len(self.f)) + (b or [False] * len(o.f))
        return p

    def finition(self, fin):
        self.m = [fin] * len(self.f); return self


def faces_gardees(p):
    """[vrai, faux...], une valeur par face : celles dont le sens de creation est garde (garde_sens) ; None s'il n'y en a pas"""
    if getattr(p, "sens", False):
        return [True] * len(p.f)
    s = getattr(p, "sens_f", None)
    return None if s is None else list(s) + [False] * (len(p.f) - len(s))


def somme(ps):
    r = Piece()
    for p in ps:
        r = r + p
    return r


# ------------------------------------------------------------------ revolution
def revolution(profil, n=48, fin="acier", ferme=False, ang0=0.0, tour=360.0, seuil=35.0, fins=None, repet=1):
    """Profil [(z, R)] tourne autour de Z. Extremites sur l'axe : solide ferme.
    repet : nombre de secteurs identiques qui partagent les memes UV."""
    P = [(float(z), float(r)) for z, r in profil]
    if ferme:
        P = P + [P[0]]
    k = len(P); complet = tour >= 359.99; nj = n if complet else n + 1
    p = Piece(); idx = np.zeros((k, n + 1), int); V = []
    for i, (z, r) in enumerate(P):
        if ferme and i == k - 1:
            idx[i] = idx[0]; continue
        if r < 1e-9:
            idx[i, :] = len(V); V.append((0, 0, z)); continue
        for j in range(nj):
            t = (ang0 + tour * j / n) * RAD
            idx[i, j] = len(V); V.append((r * math.cos(t), r * math.sin(t), z))
        if complet:
            idx[i, n] = idx[i, 0]
    d = [(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(k - 1)]
    typ = ["plat" if abs(b) > 1.5 * abs(a) and min(P[i][1], P[i + 1][1]) < 0.72 * max(P[i][1], P[i + 1][1]) else "cyl" for i, (a, b) in enumerate(d)]
    # ilots : suites de segments de meme type, sans arete vive
    ilots = []; cour = [0]
    for i in range(1, k - 1):
        a = math.degrees(abs(math.atan2(d[i - 1][0] * d[i][1] - d[i - 1][1] * d[i][0],
                                        d[i - 1][0] * d[i][0] + d[i - 1][1] * d[i][1])))
        if typ[i] == typ[i - 1] and a < seuil:
            cour.append(i)
        else:
            ilots.append(cour); cour = [i]
    ilots.append(cour)
    F, UV, M = [], [], []; dec = 0.0
    for il in ilots:
        Rm = max(max(P[i][1], P[i + 1][1]) for i in il); arc = 0.0
        morceaux = max(1, math.ceil(2 * math.pi * Rm * tour / 360 / repet / 10.0)) if typ[il[0]] == "cyl" else 1      # bandes de 10 in au plus
        for i in il:
            l = math.hypot(*d[i]); r0, r1 = P[i][1], P[i + 1][1]
            for j in range(n):
                ju = j % (n // repet); t0 = (ang0 + tour * ju / n) * RAD; t1 = (ang0 + tour * (ju + 1) / n) * RAD
                q = (idx[i, j], idx[i, j + 1], idx[i + 1, j + 1], idx[i + 1, j])
                if typ[i] == "cyl":
                    u = [(t0 * Rm, arc), (t1 * Rm, arc), (t1 * Rm, arc + l), (t0 * Rm, arc + l)]
                else:
                    u = [(r0 * math.cos(t0), r0 * math.sin(t0)), (r0 * math.cos(t1), r0 * math.sin(t1)),
                         (r1 * math.cos(t1), r1 * math.sin(t1)), (r1 * math.cos(t0), r1 * math.sin(t0))]
                if r0 < 1e-9:
                    q, u = q[1:], u[1:]
                elif r1 < 1e-9:
                    q, u = q[:3], u[:3]
                sd = 60.0 * (j * morceaux * repet // n % morceaux)
                F.append(q); UV.append([(a + dec + sd, b) for a, b in u]); M.append(fins[i] if fins else fin)
            arc += l
        dec += 1000.0
    return p.ajoute(V, F, UV, M)


# ------------------------------------------------------------------ extrusion
def aire(c):
    x, y = np.asarray(c, float).T
    return 0.5 * float(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)))


def extrusion(contour, z0, z1, trous=(), fin="acier", fin_cote=None):
    contour = [tuple(q) for q in contour]
    if aire(contour) < 0:
        contour = contour[::-1]
    trous = [[tuple(q) for q in (t if aire(t) < 0 else t[::-1])] for t in trous]
    boucles = [contour] + list(trous)
    plat = [q for b in boucles for q in b]; n = len(plat)
    tri = tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in boucles])
    p = Piece(); V = [(x, y, z1) for x, y in plat] + [(x, y, z0) for x, y in plat]
    F, UV, M = [], [], []
    for a, b, c in tri:
        s = (plat[b][0] - plat[a][0]) * (plat[c][1] - plat[a][1]) - (plat[b][1] - plat[a][1]) * (plat[c][0] - plat[a][0])
        if abs(s) < 1e-12:
            continue
        if s < 0:
            b, c = c, b
        F.append((a, b, c)); UV.append([plat[i] for i in (a, b, c)]); M.append(fin)
        F.append((a + n, c + n, b + n)); UV.append([(-plat[i][0] + 2000, plat[i][1]) for i in (a, c, b)]); M.append(fin)
    o = 0; dec = 4000.0
    for b in boucles:
        arc = 0.0; m = len(b)
        for i in range(m):
            j = (i + 1) % m; l = math.dist(b[i], b[j])
            if arc > 9.0:
                arc = 0.0; dec += 30.0
            F.append((o + i, o + i + n, o + j + n, o + j))
            UV.append([(dec + arc, z1), (dec + arc, z0), (dec + arc + l, z0), (dec + arc + l, z1)]); M.append(fin_cote or fin)
            arc += l
        o += m; dec += 1000.0
    return p.ajoute(V, F, UV, M)


def cercle(cx, cy, r, n=24, a0=0.0, a1=360.0):
    if a1 - a0 >= 359.99:
        return [(cx + r * math.cos((a0 + 360 * i / n) * RAD), cy + r * math.sin((a0 + 360 * i / n) * RAD)) for i in range(n)]
    return [(cx + r * math.cos((a0 + (a1 - a0) * i / n) * RAD), cy + r * math.sin((a0 + (a1 - a0) * i / n) * RAD)) for i in range(n + 1)]


def courbe(points, n=6, ferme=True):
    """Catmull-Rom centripete par des points 2D."""
    P = [np.array(q, float) for q in points]; m = len(P); out = []
    for i in range(m if ferme else m - 1):
        p0, p1, p2, p3 = (P[(i + k) % m] if ferme else P[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for s in range(n):
            t = s / n
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t**3)))
    if not ferme:
        out.append(tuple(P[-1]))
    return out


def boite(x, y, z, fin="acier", chanfrein=0.0):
    if chanfrein <= 0:
        return extrusion([(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])], z[0], z[1], fin=fin)
    c = chanfrein
    return extrusion([(x[0] + c, y[0]), (x[1] - c, y[0]), (x[1], y[0] + c), (x[1], y[1] - c), (x[1] - c, y[1]),
                      (x[0] + c, y[1]), (x[0], y[1] - c), (x[0], y[0] + c)], z[0], z[1], fin=fin)


# ------------------------------------------------------------------ visserie
def six_pans(plat, h, trou=0.0, fin="cadmium", z0=0.0, deux_faces=False, n_trou=12):
    """Ecrou ou tete six pans chanfreinee, base en z0."""
    Rc = plat / math.sqrt(3); Ri = plat / 2; c = (Rc - Ri) * 0.62
    p = Piece(); V = []; F = []; UV = []
    bas = z0 + (c if deux_faces else 0)
    for k in range(6):
        a = 60 * k; b = a + 30
        V += [(*polaire(Rc, a), bas), (*polaire(Rc, a), z0 + h - c), (*polaire(Ri, a), z0 + h), (*polaire(Ri, b), z0 + h),
              (*polaire(Ri, a), z0), (*polaire(Ri, b), z0)]
    I = lambda k, j: (k % 6) * 6 + j
    for k in range(6):
        x = 100 + 1.1 * plat * k; w = Rc
        F.append((I(k, 0), I(k + 1, 0), I(k + 1, 1), I(k, 3), I(k, 1)) if not deux_faces else
                 (I(k, 0), I(k, 5), I(k + 1, 0), I(k + 1, 1), I(k, 3), I(k, 1)))
        UV.append([(x, 0), (x + w, 0), (x + w, h - c), (x + w / 2, h), (x, h - c)] if not deux_faces else
                  [(x, c), (x + w / 2, 0), (x + w, c), (x + w, h - c), (x + w / 2, h), (x, h - c)])
        for a, b_, d in ((I(k, 1), I(k, 3), I(k, 2)), (I(k + 1, 1), I(k + 1, 2), I(k, 3))):
            F.append((a, b_, d)); UV.append([(V[i][0], V[i][1]) for i in (a, b_, d)])
        if deux_faces:
            for a, b_, d in ((I(k, 0), I(k, 4), I(k, 5)), (I(k + 1, 0), I(k, 5), I(k + 1, 4))):
                F.append((a, b_, d)); UV.append([(-V[i][0] + 50, V[i][1]) for i in (a, b_, d)])
    haut = [I(k, j) for k in range(6) for j in (2, 3)]
    base = [I(k, j) for k in range(6) for j in (4, 5)] if deux_faces else [I(k, 0) for k in range(6)]
    if trou <= 0:
        F.append(tuple(haut)); UV.append([(V[i][0], V[i][1]) for i in haut])
        F.append(tuple(reversed(base))); UV.append([(-V[i][0] + 50, V[i][1]) for i in reversed(base)])
    else:
        o = len(V)
        for z in (z0 + h, z0):
            for i in range(n_trou):
                V.append((*polaire(trou, 360 * i / n_trou), z))
        for i in range(n_trou):
            j = (i + 1) % n_trou
            F.append((o + i, o + i + n_trou, o + j + n_trou, o + j)); s = 2 * math.pi * trou / n_trou
            UV.append([(200 + i * s, h), (200 + i * s, 0), (200 + (i + 1) * s, 0), (200 + (i + 1) * s, h)])
        for cote, ext in ((0, haut), (1, base)):
            int_ = [o + cote * n_trou + i for i in range(n_trou)]
            m = len(ext); r = n_trou // m if n_trou >= m else 1
            for i in range(m):
                a, b_ = ext[i], ext[(i + 1) % m]
                q = [int_[(i * r + s) % n_trou] for s in range(r + 1)]
                fce = (a, b_, *reversed(q)) if cote == 0 else (b_, a, *q)
                F.append(fce); sg = 1 if cote == 0 else -1
                UV.append([(sg * V[t][0] + (0 if cote == 0 else 50), V[t][1]) for t in fce])
    return p.ajoute(V, F, UV, fin)


def douze_pans(plat, h, fin="cadmium", bride=1.25, e=0.09):
    """Tete douze pans a collerette, base en z = 0."""
    Rc = plat / math.sqrt(3); Ri = plat / 2 / math.cos(15 * RAD)
    c = [polaire(Rc if i % 2 == 0 else Ri, 15 * i) for i in range(24)]
    return revolution([(0, 0), (0, Rc * bride), (e * .7, Rc * bride), (e * 1.4, Rc), (e * 1.4, 0)], 20, fin) + extrusion(c, e, h, fin=fin)


def tige(z0, z1, r, n=16, fin="acier", ch=0.03):
    c = min(ch, r * 0.4)
    return revolution([(z0, 0), (z0, r - c), (z0 + c, r), (z1 - c, r), (z1, r - c), (z1, 0)], n, fin)


def tube(z0, z1, ri, re, n=24, fin="acier", ch=0.02):
    c = min(ch, (re - ri) * 0.3, (z1 - z0) * 0.3)
    return revolution([(z0, ri + c), (z0, re - c), (z0 + c, re), (z1 - c, re), (z1, re - c), (z1, ri + c), (z1 - c, ri), (z0 + c, ri)], n, fin, ferme=True)


def tore(z, R, r, n=48, m=8, fin="caoutchouc"):
    return revolution([(z + r * math.sin(2 * math.pi * i / m), R + r * math.cos(2 * math.pi * i / m)) for i in range(m)], n, fin, ferme=True, seuil=60)


def ressort(z0, z1, R, fil, spires, fin="ressort", n_fil=8, n_tour=22, mortes=0.8):
    """Ressort a boudin : extremites jointives et meulees."""
    total = spires; n = int(total * n_tour); h = z1 - z0; d = 2 * fil
    libre = total - 2 * mortes; pas = (h - 2 * fil - 2 * mortes * d * 0.96) / libre
    V, F, UV = [], [], []; p = Piece()
    for i in range(n + 1):
        t = i / n_tour; a = 2 * math.pi * t
        z = z0 + fil * 0.55
        z += t * d * 0.96 if t < mortes else (mortes * d * 0.96 + min(t - mortes, libre) * pas + max(0, t - mortes - libre) * d * 0.96)
        for j in range(n_fil):
            b = 2 * math.pi * j / n_fil
            r = R + fil * math.cos(b)
            V.append((r * math.cos(a), r * math.sin(a), min(z1, max(z0, z + fil * math.sin(b)))))
    pt = 2 * math.pi * R / n_tour; pf = 2 * math.pi * fil / n_fil
    for i in range(n):
        s = i % n_tour
        for j in range(n_fil):
            k = (j + 1) % n_fil
            F.append((i * n_fil + j, (i + 1) * n_fil + j, (i + 1) * n_fil + k, i * n_fil + k))
            UV.append([(s * pt, j * pf), ((s + 1) * pt, j * pf), ((s + 1) * pt, (j + 1) * pf), (s * pt, (j + 1) * pf)])
    F.append(tuple(range(n_fil))[::-1]); UV.append([(300 + fil * math.cos(2 * math.pi * j / n_fil), fil * math.sin(2 * math.pi * j / n_fil)) for j in reversed(range(n_fil))])
    F.append(tuple(n * n_fil + j for j in range(n_fil))); UV.append([(310 + fil * math.cos(2 * math.pi * j / n_fil), fil * math.sin(2 * math.pi * j / n_fil)) for j in range(n_fil)])
    return p.ajoute(V, F, UV, fin)


# ------------------------------------------------------------------ passage vers Blender
VERS_BLENDER = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])      # x droite, y haut, z nez -> Blender
IN = 0.0254


def matiere(nom):
    m = bpy.data.materials.get(nom)
    if m is None:
        m = bpy.data.materials.new(nom)
    return m


def garde_sens(piece):
    """Les coques ouvertes de la piece (creux, coutures, toles sans epaisseur) garderont le sens donne a la creation : le calcul automatique n'est sur que pour les volumes fermes, et le simulateur ne dessine pas une face vue de dos."""
    piece.sens = True
    return piece


def coques_ouvertes(bm):
    """faces des groupes qui ont au moins une arete de bord"""
    vu, R = set(), set()
    for f0 in bm.faces:
        if f0 in vu:
            continue
        vu.add(f0); pile = [f0]; g = []; ouvert = False
        while pile:
            f = pile.pop(); g.append(f)
            for e in f.edges:
                ouvert |= len(e.link_faces) == 1
                for h in e.link_faces:
                    if h not in vu:
                        vu.add(h); pile.append(h)
        if ouvert:
            R.update(g)
    return R


def en_maillage(piece, nom, vers_blender=True, recalcul=True, angle=35.0, souder=1e-5):
    M = np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER if vers_blender else np.eye(4)
    q = piece.T(M)
    noms = list(dict.fromkeys(q.m)); me = bpy.data.meshes.new(nom)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(v) for v in q.v]; bm.verts.ensure_lookup_table(); perdu = 0
    gardees = faces_gardees(piece) if SENS_SUIT else None; sg = bm.faces.layers.int.new("sens_garde") if gardees and any(gardees) else None
    for k, (f, u, m) in enumerate(zip(q.f, q.uv, q.m)):
        try:
            fa = bm.faces.new([vs[i] for i in f])
        except ValueError:
            perdu += 1; continue
        if sg is not None and gardees[k]:
            fa[sg] = 1
        fa.material_index = noms.index(m); fa.smooth = True
        for l, c in zip(fa.loops, u):
            l[uvl].uv = c
    if souder:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=souder * (IN if vers_blender else 1))
    if recalcul:
        libres = coques_ouvertes(bm) if getattr(piece, "sens", False) or sg is not None else set()
        if sg is not None:
            libres = {f for f in libres if f[sg]}
        bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f not in libres and any(len(e.link_faces) > 1 for e in f.edges)])      # une face sans voisine (aplat, lettre) garde le sens que la piece lui a donne
    bm.to_mesh(me); bm.free()
    for m in noms:
        me.materials.append(matiere(m))
    if angle:
        me.set_sharp_from_angle(angle=angle * RAD)
    if perdu:
        print("   ", nom, ":", perdu, "faces en double ignorees")
    return me


def lisse(piece, angle):
    piece.angle = angle
    return piece


def objet(piece, nom, coll=None, **kw):
    kw.setdefault("angle", getattr(piece, "angle", 35.0))
    o = bpy.data.objects.new(nom, en_maillage(piece, nom, **kw))
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


_prim = [0]


def marque(o):
    """Numero de primitive par face : sert a poser les coutures apres les booleens."""
    if "prim" not in o.data.attributes:
        _prim[0] += 1; at = o.data.attributes.new("prim", "INT", "FACE"); at.data.foreach_set("value", [_prim[0]] * len(o.data.polygons))
    return o


def booleen(base, outils, op="DIFFERENCE", solveur="MANIFOLD"):
    """Applique une serie d'operations booleennes et rend un nouveau maillage sur l'objet base."""
    for t in [base] + list(outils):
        marque(t)
    for t in outils:
        m = base.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = t; m.solver = solveur; m.material_mode = "TRANSFER"
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(base.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    base.modifiers.clear(); vieux = base.data; base.data = me
    if vieux.users == 0:
        bpy.data.meshes.remove(vieux)
    return base


def jette(*objs):
    for o in objs:
        me = o.data; bpy.data.objects.remove(o)
        if me.users == 0:
            bpy.data.meshes.remove(me)


def nettoie(ob, angle=0.6, dist=2e-5, lisse=35.0):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=dist)
    pr = bm.faces.layers.int.get("prim")
    if pr:
        for e in bm.edges:
            e.seam = len({f[pr] for f in e.link_faces}) > 1
    bmesh.ops.dissolve_limit(bm, angle_limit=angle * RAD, verts=bm.verts, edges=bm.edges, delimit={"MATERIAL", "SEAM"})
    for f in bm.faces:
        f.smooth = True
    ouv = sum(1 for e in bm.edges if not e.is_manifold)
    bm.to_mesh(ob.data); bm.free(); ob.data.set_sharp_from_angle(angle=lisse * RAD)
    return ouv


# ------------------------------------------------------------------ depliage des solides booleens
def deplie(ob, angle=35.0):
    """Coutures aux aretes vives et aux limites de primitive, tubes fendus, puis depliage."""
    from collections import deque
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
    pr = bm.faces.layers.int.get("prim")
    for e in bm.edges:
        fs = e.link_faces
        e.seam = len(fs) != 2 or e.calc_face_angle(0) > angle * RAD or fs[0].material_index != fs[1].material_index or (pr is not None and fs[0][pr] != fs[1][pr])

    def lots():
        vu = set(); out = []
        for f in bm.faces:
            if f.index in vu:
                continue
            q = [f]; vu.add(f.index); L = []
            while q:
                g = q.pop(); L.append(g)
                for e in g.edges:
                    if not e.seam:
                        for h in e.link_faces:
                            if h.index not in vu:
                                vu.add(h.index); q.append(h)
            out.append(L)
        return out
    fendus = 0
    for L in lots():
        A = sum(f.calc_area() for f in L); N = Vector((0, 0, 0))
        for f in L:
            N += f.normal * f.calc_area()
        if A <= 0 or N.length / A > 0.93:
            continue
        F = {f.index for f in L}; bord = {}                      # boucles de bord du morceau
        aretes = [e for f in L for e in f.edges if e.seam]
        par = {}

        def rac(a):
            while par.setdefault(a, a) != a:
                par[a] = par[par[a]]; a = par[a]
            return a
        for e in aretes:
            a, b = rac(e.verts[0].index), rac(e.verts[1].index)
            par[a] = b
        bouc = {}
        for e in aretes:
            for v in e.verts:
                bouc.setdefault(rac(v.index), set()).add(v)
        if len(bouc) < 2:
            continue
        def tour_(s):                                            # etendue d'une boucle
            c = np.array([v.co[:] for v in s]); return float(np.linalg.norm(np.ptp(c, axis=0)))
        B = sorted(bouc.values(), key=lambda s: -tour_(s)); dep, arr = B[0], B[1]
        if tour_(arr) < 0.3 * tour_(dep):
            continue
        import heapq
        dist = {v.index: 0.0 for v in dep}; prec = {}; tas = [(0.0, v.index) for v in dep]; heapq.heapify(tas); fin_ = None; bm.verts.ensure_lookup_table()
        arr_i = {v.index for v in arr}
        while tas:
            d, i = heapq.heappop(tas)
            if d > dist.get(i, 1e9):
                continue
            if i in arr_i:
                fin_ = i; break
            for e in bm.verts[i].link_edges:
                if not any(f.index in F for f in e.link_faces):       # une couture deja posee peut servir de chemin
                    continue
                w = e.other_vert(bm.verts[i]).index; nd = d + e.calc_length()
                if nd < dist.get(w, 1e9):
                    dist[w] = nd; prec[w] = (i, e); heapq.heappush(tas, (nd, w))
        if fin_ is None:
            print("     tube non fendu", ob.name, len(L), "faces")
        while fin_ in prec:
            i, e = prec[fin_]; e.seam = True; fin_ = i
        fendus += 1
    n = len(lots()); bm.to_mesh(ob.data); bm.free()
    if not ob.data.uv_layers:
        ob.data.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=True, correct_aspect=False, margin=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    return n, fendus
