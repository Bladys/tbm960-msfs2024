# -*- coding: utf-8 -*-
"""Caisse du groupe de parc Raystudio : coque blanche, porte gauche et panneau droit, grilles en L, quarts noirs, bande noire du bas, toit, coins de levage, feux.

Repère de travail : s vers l'arrière depuis la face avant, z hauteur VRAIE, lat vers la gauche, en millimètres. Z(h) convertit une hauteur lue sur la planche B ; H(s, z, lat) ramène dans le repère commun, en pouces.
Les panneaux sont des tôles à retours (dalles vues du dehors) ; les formes à facettes (montants, coins, toit) sont des solides à faces planes dont toutes les arêtes sont adoucies."""
import math
import numpy as np
import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import cotes_gpu as G
import tolerie as T
import formes as B
import mouv_gpu_caisse as K
from geo import Piece, somme, objet, jette, revolution, tige, IN, tra
from formes import repere

m = 1 / 25.4; PI = math.pi
Z = lambda h: float(G.hauteur(h))
BLANC, NOIR, SATIN, GRILLE, FOND, TOLE = "gpu_blanc", "gpu_chassis", "gpu_arceau", "gpu_grille", "gpu_fond", "gpu_tole_int"
MIR = np.diag([-1.0, 1, 1, 1]); CACHE = "interieur_noir"                             # dos de tôle que personne ne voit : l'atlas leur donne moins de pixels
D = G.DEMI; J = G.JEU / 2; LISO = 316.0                                           # demi-largeur ; demi-joint ; bord des montants (limite avec le module pupitre)

ZB0, ZB1, ZTOIT, ZCASSE = Z(G.H_BANDE_BAS), Z(G.H_BANDE_HAUT), Z(G.H_TOIT), Z(G.COQUE[1][1])
CG = T.CartePlane((D * m, 0, 0), (0, 0, -1), (0, 1, 0)); CD = T.CartePlane((-D * m, 0, 0), (0, 0, 1), (0, 1, 0))      # flancs gauche et droit : u le long du flanc, v en hauteur
CH = T.CartePlane((0, 0, 0), (1, 0, 0), (0, 0, -1)); CT = T.CartePlane((0, ZTOIT * m, 0), (1, 0, 0), (0, 0, -1))      # plans horizontaux vus de dessus, u = lat, v = s : au sol (d = hauteur) et sur le toit

S_PAN = G.COQUE[2][0]; PENTE = (ZTOIT - ZCASSE) / S_PAN                           # pan incliné avant : montée en mm par mm
S_AR0, S_AR1, Z_AR1 = G.COQUE[3][0], G.COQUE[4][0], Z(G.COQUE[4][1]); PENTE_AR = (ZTOIT - Z_AR1) / (S_AR1 - S_AR0)      # chanfrein arrière du toit
pan = lambda z: (z - ZCASSE) / PENTE if z > ZCASSE else 0.0                       # recul du pan avant à la hauteur z
dos = lambda z: S_AR1 - (z - Z_AR1) / PENTE_AR if z > Z_AR1 else S_AR1            # face arrière à la hauteur z
S_JOINT = G.PORTE[1][0]                                                           # joint entre montant avant et porte, sous la cassure


# ================================================================== outils
def H(s, z, lat): return np.array([lat, z, -s], float) * m
def cote(sg): return (CG if sg > 0 else CD), (lambda P: np.asarray(P, float) * m * np.array([sg, 1.0]))      # carte du flanc, et (s, z) en mm -> (u, v) de cette carte


def contour(P, sg=1, pas=.26):
    """polygone [(s, z, rayon)] en mm -> contour arrondi dans la carte du côté sg"""
    C = np.array([q[:2] for q in P], float) * m; R = [(q[2] if len(q) > 2 else 0.0) * m for q in P]; return T.arrondi(C, R, pas=pas) * np.array([sg, 1.0])


def rect(s0, s1, z0, z1, r): return [(s0, z0, r), (s1, z0, r), (s1, z1, r), (s0, z1, r)]


def solide(bm, fin, b=.06, sg=1, seuil=9.0, poche=None):
    """bm : solide fermé à faces planes, repère commun en pouces, côté gauche. Arêtes biseautées de b ; chaque biseau porte les normales des grandes faces voisines, il se voit donc comme un arrondi.
    UV à plat, une île par direction de face. sg = -1 : le même solide du côté droit. poche = (s0, s1, demi-largeur, z) : les faces situées dans cette poche, sous z, sont noires, et le dessous du solide, caché, reçoit moins de pixels."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update(); N0 = []
    for f in bm.faces:
        if not any(f.normal.dot(q) > .9995 for q in N0): N0.append(f.normal.copy())
    if b > 0:
        ar = [e for e in bm.edges if len(e.link_faces) == 2 and math.degrees(e.calc_face_angle(0)) > seuil]
        bmesh.ops.bevel(bm, geom=ar, offset=b, offset_type="OFFSET", segments=1, profile=.5, affect="EDGES", clamp_overlap=True); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5); bm.normal_update()
    bm.verts.index_update(); vn = []
    for v in bm.verts:
        n = Vector((0, 0, 0))
        for f in v.link_faces: n += f.normal * f.calc_area() * (60.0 if max(f.normal.dot(q) for q in N0) > .9995 else 1.0)
        vn.append(np.array(n.normalized()))
    V = np.array([v.co[:] for v in bm.verts]); F, N, UV, Mt = [], [], [], []
    for f in bm.faces:
        i = [v.index for v in f.verts]; k = max(range(len(N0)), key=lambda q: f.normal.dot(N0[q])); n = np.array(N0[k]); u = np.cross([0, 1.0, 0], n) if abs(n[1]) < .9 else np.array([1.0, 0, 0]); w = np.cross(n, u); w /= np.linalg.norm(w); u = np.cross(w, n)
        a = [(float(V[j] @ u) + 260.0 * k, float(V[j] @ w)) for j in i]; q = [vn[j] for j in i] if b > 0 else [np.array(f.normal)] * len(i)
        if sg < 0: i, a, q = i[::-1], a[::-1], q[::-1]
        c = V[i].mean(0) / m; F.append(tuple(i)); UV += a; N += q; Mt.append(CACHE if poche and f.normal.y < -.99 else FOND if poche and poche[0] - 1 < -c[2] < poche[1] + 1 and abs(c[0]) < poche[2] + 1 and c[1] < poche[3] - 2 else fin)
    S = np.array([sg, 1.0, 1.0]); bm.free(); return T._objet("x", V * S, F, np.array(N) * S, np.array(UV), Mt)


def plan3(a, b, c, interieur):
    """plan passant par trois points (s, z, lat), normale à l'opposé du point intérieur"""
    a, b, c, d = (H(*q) for q in (a, b, c, interieur)); n = np.cross(b - a, c - a); n /= np.linalg.norm(n); return a, (n if (d - a) @ n < 0 else -n)


def bloc(s, z, lat, plans=()):
    """pavé (intervalles en mm) coupé par des plans"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); lo, hi = (np.array(q) * m for q in ((lat[0], z[0], -s[1]), (lat[1], z[1], -s[0])))
    for v in bm.verts: v.co = Vector(lo + (np.array(v.co) + .5) * (hi - lo))
    return coupe(bm, plans)


def coupe(bm, plans):
    """garde du solide ce qui est du côté intérieur de chaque plan"""
    for p, n in plans:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=Vector(p), plane_no=Vector(n), clear_outer=True); bo = [e for e in bm.edges if len(e.link_faces) == 1]
        if bo: bmesh.ops.holes_fill(bm, edges=bo, sides=0)
    return bm


def _tube(R):
    bm = bmesh.new(); R = [[bm.verts.new(q) for q in C] for C in R]; n = len(R[0]); bm.faces.new(R[0]); bm.faces.new(R[-1][::-1])
    for a, b in zip(R[:-1], R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    return bm


def colonne(sections):
    """solide passant par des sections horizontales : [(z, [(lat, s), ...])], même nombre de points"""
    return _tube([[H(s, z, l) for l, s in C] for z, C in sections])


def creuse(bm, s, l, z, prof):
    """ouvre une poche rectangulaire (s = (s0, s1), |lat| < l, profondeur prof) dans la face du dessus d'un solide, à la hauteur z"""
    f = max(bm.faces, key=lambda q: q.calc_center_median().y); o = list(f.verts); c = f.calc_center_median(); bmesh.ops.delete(bm, geom=[f], context="FACES_ONLY"); coin = lambda v, h: bm.verts.new(H(s[0] if v.co.z > c.z else s[1], h, l if v.co.x > c.x else -l)); a, b = [coin(v, z) for v in o], [coin(v, z - prof) for v in o]
    for i in range(len(o)): j = (i + 1) % len(o); bm.faces.new((o[i], o[j], a[j], a[i])); bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(b); return bm


def poutre(C, a, b, axe="s"):
    """prisme : contour [(lat, z)] de s = a à s = b (axe s), ou [(s, z)] de lat = a à lat = b (axe lat), ou [(lat, s)] de z = a à z = b (axe z)"""
    f = dict(s=lambda q, t: H(t, q[1], q[0]), lat=lambda q, t: H(q[0], q[1], t), z=lambda q, t: H(q[1], t, q[0]))[axe]; return _tube([[f(q, t) for q in C] for t in (a, b)])


def fusion(L):
    """réunit des objets et des Pieces en un seul objet, avec leurs normales"""
    V, F, N, UV, M = [], [], [], [], []; o0 = 0
    for x in L:
        o = x if hasattr(x, "data") else objet(x, "tmp"); me = o.data; n = len(me.vertices); co = np.empty(3 * n); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) / IN; cn = np.empty(3 * len(me.loops)); me.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3); uv = np.empty(2 * len(me.loops)); me.uv_layers.active.data.foreach_get("uv", uv)
        V.append(np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)); N.append(np.stack([cn[:, 0], cn[:, 2], -cn[:, 1]], 1)); UV.append(uv.reshape(-1, 2)); fi = [q.name for q in me.materials]
        for p in me.polygons: F.append(tuple(int(i) + o0 for i in p.vertices)); M.append(fi[p.material_index])
        o0 += n; jette(o)
    return T._objet("x", np.concatenate(V), F, np.concatenate(N), np.concatenate(UV), M)


def dalle(c, C, d0, d1=0.0, b=.07, fin=BLANC, fin_dos=None, trous=()): return T.tole("x", c, C, trous, d0=d0, d1=d1, biseau=b, fin=fin, fin_dos=fin_dos or fin)
def reps(carte, P, d=0.0): return T.reperes(carte, np.asarray(P, float), d)


# ================================================================== contours, (s, z) en mm vrais
_p = [(s, Z(h)) for s, h in G.PORTE]; _k = (_p[2][1] - _p[1][1]) / (_p[2][0] - _p[1][0])      # pente du joint avant de la porte
Z_CAV, Z_CAR = Z(G.COIN_AV["h"][0]), Z(G.COIN_AR["h"][0])                         # dessous des coins noirs
ZN = Z_CAV + .8                                                                   # bord haut de la porte sous le coin avant
S_CAV1, S_CAR0 = G.COIN_AV["s"][1] + 4, G.COIN_AR["s"][0]                         # bouts des coins, du côté de la porte
PORTE0 = [(_p[0][0], _p[0][1], 8), (_p[6][0], _p[6][1], 25), (_p[5][0], _p[5][1], 25), (_p[4][0], _p[4][1], 14), (_p[4][0], Z(1498), 8), (S_CAR0 + 22, Z_CAR, 0), (S_CAR0 + 11, _p[3][1], 0),
          (S_CAV1 + .2, _p[3][1], 0), (S_CAV1 - 10.5, ZN, 5), (_p[1][0] + (ZN - _p[1][1]) / _k, ZN, 8), (_p[1][0], _p[1][1], 0)]


def decalee(C, e, creux=(), rmin=0.0):
    """polygone [(s, z, r)] parcouru dans le sens direct, décalé de e mm vers l'extérieur, rayons compris"""
    Q = T.decale(np.array([q[:2] for q in C], float), e); return [(float(x), float(z), max(q[2] - e if i in creux else q[2] + e, rmin) if q[2] or rmin else 0) for i, ((x, z), q) in enumerate(zip(Q, C))]


def porte(e, rmin=0.0): return decalee(PORTE0, e, (2, 8), rmin)


OUVERTURE, PANNEAU = porte(J), porte(-J)
_sd = _p[5][0] + (_p[3][1] - _p[5][1]) * (_p[5][0] - _p[6][0]) / (_p[5][1] - _p[6][1])      # grande diagonale de la porte prolongée jusqu'au bord haut
DOS0 = [PORTE0[0], PORTE0[1], (_sd, _p[3][1], 14), PORTE0[7], PORTE0[8][:2] + (0,)] + PORTE0[9:]                    # tracé simplifié (sans le décrochement) pour ce qui est collé au dos de la porte
# verrou : cadre, cuvette
VS, VZ = G.LOQUET["s"], (Z(G.LOQUET["h"][0]), Z(G.LOQUET["h"][1])); VC = (VS[0] + 11.5, VS[1] - 11.5, VZ[0] + 13.0, VZ[1] - 24.0)      # cuvette : s0, s1, z0, z1
ENTAILLE = (VC[0] - 3, VC[1] + 3)
# grille : l'aile gauche du cadre est plus large que G.GRILLE_CADRE, comme sur les trois planches (bord relevé sur la planche B de (1109, 675) à (1549, 1346))
_g, _o = [(s, Z(h)) for s, h in G.GRILLE_CADRE], [(s, Z(h)) for s, h in G.GRILLE_OUV]
AILE = (1109.0, 1549.0); _kd = (_g[3][0] - _g[4][0]) / (_g[3][1] - _g[4][1]); S_JAMBE = _g[4][0] - (_g[4][1] - ZB0) * _kd      # bord droit de la jambe prolongé jusqu'au plateau
S_NAPPE = 69.8                                                                    # la bande du bas, la jambe et le cadre de la grille sont une seule tôle noire, sans joint (planche A) ; devant s 70, la bande tourne autour du montant
NAPPE = [(S_NAPPE, ZB0 + .5, 0), (S_JAMBE, ZB0 + .5, 0), (_g[3][0], _g[3][1], 108), (_g[2][0], _g[2][1], 26), (_g[1][0], _g[1][1], 26), (AILE[1], _g[0][1], 88), (AILE[0] + (ZB1 - _g[5][1]) * (AILE[1] - AILE[0]) / (_g[0][1] - _g[5][1]), ZB1, 42), (S_NAPPE, ZB1, 0)]
OUV = [(_o[0][0], _o[0][1], 28), (_o[5][0], _o[5][1], 13), (_o[4][0], _o[4][1], 11), (_o[3][0], _o[3][1], 80), (_o[2][0], _o[2][1], 15), (_o[1][0], _o[1][1], 17)]
_q = [(s, Z(h)) for s, h in G.QUART_NOIR]; _kq = (_q[1][0] - _q[2][0]) / (_q[1][1] - _q[2][1]); S_QB = _q[2][0] + (ZB0 - _q[2][1]) * _kq      # quart arrière noir : pied de sa diagonale à la hauteur du plateau
S_MAR = G.LONGUEUR - G.CH_AR                                                      # arête du montant arrière sur le flanc
Z_SOUS = Z_AR1                                                                    # pied du biseau clair sous le coin arrière
gau = lambda z: _o[5][0] + (z - _o[5][1]) * (_o[0][0] - _o[5][0]) / (_o[0][1] - _o[5][1])      # bords gauche et droit de l'ouverture de grille à la hauteur z
dro = lambda z: _o[1][0] if z > _o[3][1] - 9 else _o[4][0] + (z - _o[4][1]) * (_o[3][0] - _o[4][0]) / (_o[3][1] - _o[4][1])


def flanc(sg):
    """tôle fixe du flanc : sous la porte, autour de la grille et sous le coin arrière"""
    O = OUVERTURE; bas = O[0][1]; P = [(S_JOINT + J, ZB1 - 7, 0), (AILE[0] + 17, ZB1 - 7, 0), (AILE[1] + 16, _g[0][1] - 13, 74), (_g[1][0] - 14, _g[1][1] - 13, 6), (_g[2][0] - 14, _g[2][1] + 11, 6), (_g[3][0] - 8, _g[3][1] + 11, 119), (S_JAMBE - 13, ZB0 + 1, 0), (S_QB - 1, ZB0 + 1, 0), (_q[1][0] - 1, _q[1][1], 82), (S_MAR - .5, _q[1][1], 0), (S_MAR - .5, Z_SOUS, 0), (O[3][0], Z_SOUS, 0), O[3], O[2], O[1]]
    if sg > 0: P += [(ENTAILLE[1], bas, 0), (ENTAILLE[1], VZ[0] + 6, 0), (ENTAILLE[0], VZ[0] + 6, 0), (ENTAILLE[0], bas, 0)]
    return P + [(S_JOINT + J, bas, 3)]


# ================================================================== visserie
def fraisee(d, emp="six", fin="visserie", n=10): return T.vis_fraisee(d * m, fin, emp, h=.006, prof=.05 if d > 6 else .035, n=n)


def tete(d, fin="visserie", n=12, h=.11):
    """vis à tête cylindrique basse, six pans creux ; base ouverte cachée dans la tôle"""
    r = d * m / 2; return revolution([(-.03, r), (h - .03, r)], n, fin) + T.vis_fraisee(d * m, fin, "six", h=0.0, prof=.07, n=n).T(tra(0, 0, h))


def plaque(Co, Ci, e, b, M, fin, sg=1):
    """plaque percée d'épaisseur 2e : contour Co et trou Ci (sens direct, pouces, plan local XY de M), faces planes, arêtes arrondies de b des deux côtés"""
    uni = lambda A: A / np.linalg.norm(A, axis=1, keepdims=True); V, N, F, UV = [], [], [], []; h = [e, e - b, b - e, -e]; o = []
    for C, k in ((np.asarray(Co, float), 1), (np.asarray(Ci, float), -1)):
        q = uni(T.decale(C, 1.0) - C) * k; o.append(sum(map(len, V)))
        for i, z in enumerate(h): V.append(np.c_[T.decale(C, -b * k) if i in (0, 3) else C, np.full(len(C), z)]); N.append(np.tile([0, 0, 1.0 if z > 0 else -1.0], (len(C), 1)) if i in (0, 3) else np.c_[q, np.zeros(len(C))])
    V, N = np.concatenate(V), np.concatenate(N); n, k = len(Co), len(Ci)

    def face(f, uv):
        a, c, d = V[f[0]], V[f[1]], V[f[2]]; ok = np.cross(c - a, d - a) @ N[list(f)].sum(0) > 0; f, uv = (f, uv) if ok == (sg > 0) else (f[::-1], uv[::-1]); F.append(tuple(f)); UV.extend(uv)
    for i, x in ((0, 1), (3, -1)):
        id_ = list(range(i * n, i * n + n)) + list(range(o[1] + i * k, o[1] + i * k + k))
        for tri in tessellate_polygon([[Vector(V[q]) for q in id_[:n]], [Vector(V[q]) for q in id_[n:]]]): f = [id_[q] for q in tri]; face(f, [(x * V[q][0] + 20 * i, V[q][1]) for q in f])
    for a0, C, c in ((o[0], np.asarray(Co, float), n), (o[1], np.asarray(Ci, float), k)):
        L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(C, -1, 0) - C, axis=1))]
        for i in range(3):
            y = (0, b * 1.41, b * 1.41 + 2 * (e - b), 2 * e + b)
            for q in range(c): p = (q + 1) % c; face([a0 + i * c + q, a0 + (i + 1) * c + q, a0 + (i + 1) * c + p, a0 + i * c + p], [(100 + a0 + L[q], y[i]), (100 + a0 + L[q], y[i + 1]), (100 + a0 + L[q + 1], y[i + 1]), (100 + a0 + L[q + 1], y[i])])
    S = np.array([sg, 1.0, 1.0]); W = (V @ M[:3, :3].T + M[:3, 3]) * S; Q = (N @ M[:3, :3].T) * S; return T._objet("x", W, F, np.array([Q[v] for f in F for v in f]), np.array(UV), [fin] * len(F))


def anneau(s, zb, dext, dtrou, lat, sg):
    """anneau de levage forgé : plan parallèle à la longueur, côtés droits, faces planes à arêtes rondes, trou un peu ovale, pied évasé posé sur le coin noir"""
    R, r, e = dext / 2 * m, dtrou / 2 * m, .14 * dext * m; zc = zb * m + .30 * dext * m; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, 0, -1), (0, 1, 0), (1, 0, 0), (lat * m, zc, -s * m)      # X local vers l'arrière, Y vers le haut, Z vers la gauche
    y0 = min(zb * m - zc - .14, -(1.06 * r + .80 * e) - .06); ext = np.array([(R, y0)] + [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(0, PI, 21)] + [(-R, y0)]); tr = np.array([(r * math.cos(a), 1.06 * r * math.sin(a)) for a in np.linspace(0, 2 * PI, 24, endpoint=False)])
    E, L = e / m, R / m; cadre = lambda d: [(lat - E - d, s - L - d), (lat + E + d, s - L - d), (lat + E + d, s + L + d), (lat - E - d, s + L + d)]
    return [plaque(ext, tr, e, .40 * e, M, SATIN, sg), solide(colonne([(zb - 2, cadre(6.5)), (zb + 1.2, cadre(6.5)), (zb + 6.5, cadre(.6))]), SATIN, .03, sg)]


# ================================================================== pièces
FEUX, LIGNES = [], []


def trait(P, largeur=.05):
    """joint peint dans la texture : ligne brisée [(s, z, lat)] redécoupée tous les 45 mm (le contrat demande un point tous les 2 pouces au plus)"""
    Q = [np.array(P[0], float)]
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a, float), np.array(b, float); n = max(1, math.ceil(np.linalg.norm(b - a) / 45.0)); Q += [a + (b - a) * (k + 1) / n for k in range(n)]
    LIGNES.append(dict(genre="joint", largeur=largeur, P=[tuple(float(c) for c in H(*q)) for q in Q]))


def pieces():
    L = []; mot = {1: "gauche", -1: "droit"}; let = {1: "G", -1: "D"}; milieu = (1000, 1370, 0)

    def ajoute(p, nom, libelle, ref="", os_="CHARIOT", eclate=(0, 0, 0), densite=1.0, niv=0, atlas="P", **k): L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, atlas=atlas, densite=densite, niv=niv, **k))

    # ------------------------------------------------------------------ montants avant et arrière
    chs = 30.0                                                                    # chanfrein avant : profondeur ramenée de 52 à 30 mm pour laisser voir la facette latérale (planches A et C)
    for sg in (1, -1):
        sec = lambda o: [(LISO, o), (LISO + 5, o), (D, o + chs), (D, o + S_JOINT - J), (D - 23, o + S_JOINT - J), (D - 23, o + S_JOINT - 18), (LISO, o + 17)]; zh = Z(1552)
        ajoute(solide(colonne([(ZB0 + 2, sec(0)), (ZCASSE, sec(0)), (zh, sec(pan(zh)))]), BLANC, .055, sg), "CAISSE_MONTANT_AV" + let[sg], "Montant avant %s : tôle blanche pliée, chanfreinée, qui encadre la face noire" % mot[sg], "Planches A et B ; profondeur du chanfrein 30 mm [E]", eclate=(6 * sg, 0, 6))
        sar = lambda z, e: (z, [(LISO, dos(z)), (D - e - G.CH_AR, dos(z)), (D - e, dos(z) - G.CH_AR), (D - 24, dos(z) - G.CH_AR - .5), (LISO, dos(z) - 18)])
        ajoute(solide(colonne([sar(z, e) for z, e in ((ZB0 + .5, 0), (Z_AR1, 0), (Z_AR1 + 21, 8), (Z(1534), 8))]), BLANC, .05, sg), "CAISSE_MONTANT_AR" + let[sg], "Montant arrière %s : tôle blanche chanfreinée, du plateau au toit" % mot[sg], "Planches B et C", eclate=(6 * sg, 0, -6))

    # ------------------------------------------------------------------ flancs, porte, panneau droit
    for sg in (1, -1):
        c, f = cote(sg); s0, s1 = OUVERTURE[3][0], S_MAR - .5
        w = solide(coupe(poutre([(D - .75, Z_SOUS - 3), (D - 8, Z_SOUS + 21), (D - 8, Z_CAR + 6), (D - 25, Z_CAR + 6), (D - 25, Z_SOUS - 3)], s0, s1 + 9), [plan3((dos(1330) - G.CH_AR - .5, 1330, 0), (dos(1375) - G.CH_AR - .5, 1375, 0), (dos(1375) - G.CH_AR - .5, 1375, 50), (1500, 1300, 0))]), BLANC, .05, sg)
        ajoute(fusion([dalle(c, contour(flanc(sg), sg), -.98, b=.10, fin_dos=CACHE), w]), "CAISSE_FLANC_" + let[sg], "Flanc %s fixe : tôle blanche à retours autour de la porte et de la grille, bande claire jusqu'au plateau" % mot[sg], "Planches A, B et C ; retours de 25 mm [E]", eclate=(9 * sg, 0, 0))
    P = PANNEAU; bas = P[0][1]; lis2 = T.moulure(CG, contour([(P[7][0], P[7][1] - .5, 0), P[8], (P[9][0], P[9][1], 0)]), [(-.36, -.03), (-.006, -.20), (-.006, .05), (-.045, .085)], fin=BLANC, ferme=False).T(MIR); Pg = [P[0], (ENTAILLE[0] + 1, bas, 0), (ENTAILLE[0] + 1, VC[3] + 2, 0), (ENTAILLE[1] - 1, VC[3] + 2, 0), (ENTAILLE[1] - 1, bas, 0)] + P[1:]
    lis = T.moulure(CG, contour([(P[7][0], P[7][1] - .5, 0), P[8], (P[9][0], P[9][1], 0)]), [(-.36, -.03), (-.006, -.20), (-.006, .05), (-.045, .085)], fin=BLANC, ferme=False)      # liseré blanc qui remonte contre le coin noir (planches A et B)
    ajoute(fusion([dalle(CG, contour(Pg), -.55, b=.10), lis]), "CAISSE_PORTE_G", "Porte gauche : elle se lève autour de sa charnière à piano et découvre l'intérieur", "Tracé G.PORTE ; liseré contre le coin noir, planches A et B ; bord tombé de 14 mm [E]", "PORTE", (16, 6, 0))
    ajoute(fusion([dalle(CD, contour(P, -1), -.55, b=.10, fin_dos=CACHE), lis2]), "CAISSE_PANNEAU_D", "Grand panneau droit, fixe et vissé, de même tracé que la porte", "Planche B", eclate=(-16, 6, 0))

    # ------------------------------------------------------------------ dos de la porte
    q = decalee(DOS0, -J - 33, (4,)); dbl = [dalle(CG, contour(q), -.66, -.53, .03, TOLE)]
    for s in (468.0, 905.0):                                                      # raidisseurs oméga
        dbl.append(solide(poutre([(D - 16, s - 24), (D - 24.4, s - 15), (D - 24.4, s + 15), (D - 16, s + 24)], q[0][1] + 14, (q[5][1] if s < 640 else q[2][1]) - 14, "z"), TOLE, .04))
    dbl.append(dalle(CG, contour(rect(210, 314, 1140, 1222, 8)), -(D - 347.0) * m, -.60, .04, TOLE))      # platine de la ferrure du vérin : face à lat 347, comme l'attend le module intérieur
    ajoute(fusion(dbl), "CAISSE_DOUBLURE_PORTE", "Doublure de la porte en tôle zinguée, raidie par deux profilés, avec la platine du vérin", "[E] aucune planche ne montre le dos de la porte", "PORTE", (12, 5, 0), .65)
    e = decalee(DOS0, -J - 52, (4,)); zb, zt, ztt = e[0][1], e[5][1], e[2][1]; incl = lambda z: e[6][0] + max(0.0, (z - e[6][1]) / _k); diag = lambda z: e[1][0] + (z - e[1][1]) * (e[2][0] - e[1][0]) / (e[2][1] - e[1][1])
    mo = [[(260, zb, 12), (436, zb, 12), (436, zt, 12), (incl(zt), zt, 10), (incl(1236), 1236, 8), (328, 1236, 8), (328, 1126, 8), (e[6][0] + 2, 1126, 8), (e[6][0] + 2, 990, 12), (260, 990, 12)],
          [(500, zb, 12), (873, zb, 12), (873, ztt, 12), (706, ztt, 12), (680, zt, 8), (500, zt, 12)], [(937, zb, 12), (diag(zb), zb, 14), (diag(ztt), ztt, 14), (937, ztt, 12)]]
    ajoute(fusion([dalle(CG, contour(q_, pas=.6), -.955, -.64, .10, "caoutchouc_noir") for q_ in mo]), "CAISSE_MOUSSE_PORTE", "Mousse acoustique collée au dos de la porte", "[E]", "PORTE", (9, 4, 0), .6)

    # ------------------------------------------------------------------ encadrement de la porte : tôle rentrante et joint en caoutchouc, interrompus devant le verrou
    def ouvert(C):                                                                # tour de l'ouverture dans le sens direct, de l'arrière du verrou à l'avant du verrou
        z = C[0][1]; return [(VS[1] + .5, z, 0)] + C[1:] + [C[0], (VS[0] - .5, z, 0)]
    ext, int_ = ouvert(porte(J + 3)), ouvert(porte(J - 23)); enc = [dalle(CG, contour(ext + int_[::-1], pas=.55), -.86, -.80, .015, BLANC)]
    enc.append(T.moulure(CG, contour(int_, pas=.55), [(.008, -.83), (.008, -1.08), (.063, -1.08), (.063, -.83)], fin=BLANC, ferme=False))
    ajoute(fusion(enc), "CAISSE_ENCADREMENT_G", "Encadrement de la porte : tôle rentrante de 25 mm avec son pli raidisseur", "Fiche du module ; pli [E]", eclate=(4, 0, 0), densite=.6)
    prof = [(.42, -.795), (.42, -.735)] + [(.125 * math.cos(t), -.685 + .125 * math.sin(t)) for t in np.linspace(-.35, PI + .35, 6)] + [(-.26, -.735), (-.26, -.795)]
    ajoute(T.moulure(CG, contour(ouvert(porte(J - 9, 13)), pas=.55), prof, fin="joint_caoutchouc", ferme=False), "CAISSE_JOINT_PORTE", "Joint tubulaire en caoutchouc : il ferme la fente autour de la porte", "Fiche du module", eclate=(6, 0, 0), densite=.6)
    fonds = [T.moulure(CD, contour(porte(-3, 7), -1), [(.26, -.66), (.26, -.60), (-.20, -.60), (-.20, -.66)], fin="joint_noir")]
    for sg in (1, -1): fonds.append(solide(bloc((S_JOINT - 12, S_JOINT + 14), (ZB1 - 12, OUVERTURE[0][1] + 6), (D - 34, D - 26.5)), FOND, .03, sg))
    ajoute(fusion(fonds), "CAISSE_FONDS_JOINTS", "Fonds noirs des fentes du panneau droit et des montants", "[E]", densite=.5)

    # ------------------------------------------------------------------ charnière à piano, entre les deux coins noirs
    (xa, ya, _), _b = G.CHARNIERE; xl, yl = float(xa) / m, float(ya) / m; r = 4.2 * m; s0, s1 = S_CAV1 + 26, S_CAR0 - 6; n = 33; pas = (s1 - s0) / n; fixe, mob = Piece(), Piece()
    for k in range(n):
        a, b = s0 + pas * k + .5, s0 + pas * (k + 1) - .5; q = revolution([(-b * m, 0), (-b * m, r), (-a * m, r), (-a * m, 0)], 10, BLANC, seuil=20).T(tra(xa, ya, 0))
        if k % 2: mob = mob + q
        else: fixe = fixe + q
    for a, b in ((s0 - 3, s0 + 4), (s1 - 4, s1 + 3)): fixe = fixe + tige(-b * m, -a * m, 1.7 * m, 8, "visserie", .02).T(tra(xa, ya, 0))      # bouts de la broche, dans les nœuds fixes des deux extrémités
    zi = yl + 5.6      # zi : dessous de la tôle du toit, juste au-dessus des nœuds
    ajoute(fusion([fixe, solide(bloc((s0, s1), (yl - 1, zi + .7), (xl - 7.5, xl - 4.0)), BLANC, 0)]), "CAISSE_CHARNIERE_FIXE", "Charnière à piano de la porte : nœuds du toit et broche", "Axe G.CHARNIERE ; interrompue sous les coins noirs [E]", eclate=(9, 3, 0), densite=1.1)
    ajoute(fusion([mob, solide(bloc((s0, s1), (yl - 9.0, yl - 3.2), (xl - .8, xl + 1.0)), BLANC, 0)]), "CAISSE_CHARNIERE_PORTE", "Charnière à piano de la porte : nœuds de la porte", "Axe G.CHARNIERE", "PORTE", (13, 5, 0), 1.1)

    # ------------------------------------------------------------------ verrou
    za = K.AXE_Z; cad = [dalle(CG, contour(rect(VS[0], VS[1], VZ[0], VZ[1], 11), pas=.11), .012, .22, .085, NOIR, trous=[contour(rect(*VC, 7), pas=.11)]), T.moulure(CG, contour(rect(*VC, 7), pas=.11), [(-.014, .10), (.055, .10), (.055, -.47), (-.014, -.47)], fin=FOND)]
    cad.append(dalle(CG, contour(rect(VC[0] - 1, VC[1] + 1, VC[2] - 1, VC[3] + 1, 7)), -.50, -.42, .02, NOIR, trous=[contour(rect(176, 194, za - 8, za + 15, 3))]))
    ajoute(fusion(cad), "CAISSE_VERROU_CADRE", "Verrou de la porte : cadre noir à quatre vis et cuvette encastrée", "G.LOQUET, planche C", "PORTE", (19, 4, 3), 1.6)
    pal = [dalle(CG, contour(rect(VC[0] + 2.5, VC[1] - 2.5, za - 4, VC[3] - 4, 5)), -.33, -.20, .05, NOIR)]      # bas à 4 mm de l'axe : la palette bascule sans toucher le fond de la cuvette
    for z, h, d_ in ((za + 21, 17, .17), (za + 110, 11.5, .09)): pal.append(dalle(CG, contour(rect(VC[0] + 5, VC[1] - 5, z - h, z + h, 5)), -.24, d_, .15, SATIN))      # deux grosses barres horizontales
    for z in (za + 59, za + 77): pal.append(solide(bloc((VC[0] + 7, VC[1] - 7), (z - 2.5, z + 2.5), (D - 6, D - 2.5)), SATIN, .04))
    pal.append(solide(poutre([(D - 8, za + 2), (D - 8, za + 7), (D - 30, za + 7), (D - 30, za - 14), (D - 26, za - 14), (D - 26, za + 2)], 180, 190), "inox", .02))      # crochet qui passe derrière la gâche
    ajoute(fusion(pal), "CAISSE_VERROU_PALETTE", "Palette du verrou : ses deux barres basculent vers l'extérieur et le crochet lâche la gâche", "Planche C, nervures d'après la planche A ; crochet et angle d'ouverture [E]", "LOQUET", (22, 5, 4), 1.6)
    ajoute(solide(bloc((ENTAILLE[0] - 4, ENTAILLE[1] + 4), (VZ[0] - 4, za - 2), (D - 23.3, D - 21.5)), "inox", .02), "CAISSE_GACHE", "Gâche fixe du verrou, sur le bord du flanc", "[E]", eclate=(5, 0, 2), densite=1.2)
    so, zo = G.LOQUET["oeillet"][0], Z(G.LOQUET["oeillet"][1]); pat = [dalle(CG, contour([(so - 17, VZ[1] - 6, 3), (so + 17, VZ[1] - 6, 3), (so + 17, zo + 17, 16), (so - 17, zo + 17, 16)], pas=.14), .012, .085, .03, "inox")]
    pat.append(revolution([(-.05, 0), (-.05, .43), (.02, .43), (.06, .39), (.06, .29), (.12, .27), (.17, .18), (.17, 0)], 18, "inox_poli", seuil=40).T(reps(CG, [(so * m, zo * m)], .08)[0])); ajoute(fusion(pat), "CAISSE_VERROU_PATTE", "Petite patte d'inox rivetée au-dessus du verrou", "G.LOQUET, œillet", "PORTE", (19, 5, 3), 1.6)

    # ------------------------------------------------------------------ trappe du panneau droit
    TR = (188.0, 479.0, Z(731), Z(969)); ajoute(dalle(CD, contour(rect(*TR, 21), -1), .012, .085, .035, fin_dos=CACHE), "CAISSE_TRAPPE_D", "Trappe de visite carrée du côté droit, posée sur le joint du panneau et tenue par quatre vis", "Fait B39, planche B vue droite", eclate=(-20, 3, 0))
    q = [(-u / m, v / m, -D) for u, v in contour(rect(TR[0] - 1.3, TR[1] + 1.3, TR[2] - 1.3, TR[3] + 1.3, 22), -1)]; trait(q + q[:1], .05)      # joint sombre autour de la trappe (planche B, vue droite)

    # ------------------------------------------------------------------ grilles en L : cadre, lames, barres, manchon noir ; quarts arrière noirs
    for sg in (1, -1):
        c, f = cote(sg); g = []
        for k in range(G.GRILLE_LAMES["nombre"]):                                 # bord avant de la première lame lu à h 1288, puis un pas de 35
            z = Z(1288 - G.GRILLE_LAMES["pas"] * k); C = [(D - .6, z), (D - 1.6, z + 2.8), (D - 4.0, z + 4.0), (D - 20, z + 19), (D - 22.5, z + 19), (D - 6.5, z + 1.5), (D - 6.0, z - 3.2), (D - 1.8, z - 3.2)]; a, b = gau(z + 8) - 14, dro(z + 8) + 14; p = Piece(); n = len(C); V = [H(s, y, l) for s in (a, b) for l, y in C]; u = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(C + C[:1]), axis=0).T))] * m
            p.ajoute(V, [(q, (q + 1) % n, n + (q + 1) % n, n + q) for q in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], [[(a * m, u[q]), (a * m, u[q + 1]), (b * m, u[q + 1]), (b * m, u[q])] for q in range(n)] + [[(200 + l * m, y * m) for l, y in C[::-1]], [(230 + l * m, y * m) for l, y in C]], GRILLE); p.angle = 50.0; g.append(p if sg > 0 else p.T(MIR))
            g[-1].angle = 50.0
        for s in G.GRILLE_LAMES["barres_haut"]: g.append(solide(bloc((s - 2.6, s + 2.6), (_o[2][1] - 9, _o[0][1] + 9), (D - 15, D - 7)), GRILLE, .03, sg))
        b0, b1 = ((_o[5][0] + _o[4][0]) / 2, _o[5][1]), ((gau(_o[3][1]) + _o[3][0]) / 2, _o[3][1]); kb = (b1[0] - b0[0]) / (b1[1] - b0[1]); za_, zb_ = b0[1] - 7, _o[0][1] + 7; xb = lambda z: b0[0] + (z - b0[1]) * kb      # barre du milieu de la jambe, prolongée jusqu'en haut
        g.append(solide(poutre([(xb(za_) - 3.2, za_), (xb(za_) + 3.2, za_), (xb(zb_) + 3.2, zb_), (xb(zb_) - 3.2, zb_)], D - 15, D - 7, "lat"), GRILLE, .03, sg))
        ajoute(fusion(g), "CAISSE_GRILLE_" + let[sg], "Grille latérale en L, côté %s : dix-sept lames inclinées et barres verticales derrière" % mot[sg], "Planches A, B et C ; section des lames [E]", eclate=(13 * sg, 0, -4), densite=1.1)
        ajoute(T.moulure(c, contour(OUV, sg), [(.10, -.20), (.10, -1.25), (.05, -1.25), (.05, -.20)], fin=FOND), "CAISSE_MANCHON_" + let[sg], "Manchon noir qui prolonge l'ouverture de la grille vers les ventilateurs, côté %s" % mot[sg], "[E]", eclate=(6 * sg, 0, -4), densite=.5)
        ajoute(dalle(c, contour([(S_QB - 1.1, ZB0 + 1, 0), (S_MAR - .3, ZB0 + 1, 0), (S_MAR - .3, _q[1][1] - 2, 3), (_q[1][0] - 1.1 - 2 * (_q[1][0] - S_QB) / (_q[1][1] - ZB0 - 1), _q[1][1] - 2, 82)], sg), -.55, -.07, .06, NOIR, CACHE), "CAISSE_QUART_" + let[sg], "Quart arrière noir, derrière le garde-boue, côté %s" % mot[sg], "G.QUART_NOIR ; retrait de 2 mm [E]", eclate=(9 * sg, 0, -6))

    # ------------------------------------------------------------------ bande noire du bas, sa lèvre et la poche de la lampe ambre
    fs, fz = G.FEU_COTE["s"], (Z(G.FEU_COTE["h"][0]), Z(G.FEU_COTE["h"][1])); y0, y1 = (ZB0 + .5) * m, ZB1 * m; ba = []
    for sg in (1, -1):
        av = np.array([(LISO - .2, 1.8), (LISO - .2, 0), (LISO + 5, 0), (D, chs), (D, S_NAPPE + 6)]) * m; q = T.moulure(CH, av, [(-.25, y0), (.10, y0), (.122, y0 + .025), (.122, y1 - .07), (.04, y1), (-.25, y1)], fin=NOIR, ferme=False)
        c, f = cote(sg); ba += [q if sg > 0 else q.T(MIR), dalle(c, contour(NAPPE, sg), -.30, .11, .075, NOIR, CACHE, trous=[contour(OUV, sg)] + ([contour(rect(*fs, *fz, 11), sg, .12)] if sg > 0 else []))]
    ajoute(fusion(ba), "CAISSE_BANDE", "Tôle noire d'un seul tenant : bande du bas qui tourne autour des montants, jambe et cadre des grilles, poche de la lampe ambre", "Planches A et B ; aile gauche du cadre élargie à 45 mm", eclate=(0, -3, 0))
    zc = sum(fz) / 2; sf = 942.0                                                   # la lentille occupe s 928 à 956 (planche A)
    ajoute(fusion([dalle(CG, contour(rect(fs[0] - 3, fs[1] + 3, fz[0] - 3, fz[1] + 3, 12)), -.42, -.32, .02, FOND), dalle(CG, contour(rect(fs[0] + 7, fs[1] - 7, zc - 14, zc + 14, 13.5), pas=.14), -.33, -.02, .09, "plastique_noir")]), "CAISSE_FEU_COTE", "Boîtier de la lampe ambre de côté, logé dans sa poche", "G.FEU_COTE, planche A", eclate=(12, -2, 0), densite=1.5)
    ajoute(dalle(CG, contour(rect(sf - 17, sf + 17, zc - 10.5, zc + 10.5, 7), pas=.11), -.03, .14, .075, "glace_ambre"), "CAISSE_FEU_COTE_GLACE", "Glace ambre de la lampe de côté", "Planche A", eclate=(15, -2, 0), atlas="V", densite=1.5)
    ajoute(dalle(CG, contour(rect(sf - 12, sf + 12, zc - 6, zc + 6, 3)), -.018, .035, .015, "lumiere_ambre"), "CAISSE_FEU_COTE_DIODE", "Diodes ambre de la lampe de côté", "[E]", eclate=(14, -2, 0), atlas="L")
    FEUX.append(dict(nom="GPU_FEU_COTE", genre="gabarit", p=H(sf, zc, D + 5), dir=(1, 0, 0), piece="CAISSE_FEU_COTE_DIODE"))

    # ------------------------------------------------------------------ toit : pli avant, dessus à bords biseautés, chanfrein arrière, capot relevé
    bl, bz = G.BISEAU_TOIT[0], ZTOIT - Z(G.H_TOIT - G.BISEAU_TOIT[1]); av0 = 250.0; zp = ZTOIT - 24.5
    pa = plan3((pan(1300), 1300, 0), (pan(1375), 1375, 0), (pan(1375), 1375, 50), (400, 1300, 0)); ar_ = lambda e: plan3((dos(1330) - e, 1330, 0), (dos(1375) - e, 1375, 0), (dos(1375) - e, 1375, 50), (1500, 1300, 0))
    toit = [solide(bloc((150, av0), (zp, ZTOIT), (-LISO + .5, LISO - .5), [pa, plan3((pan(zp) + 16, zp, 0), (av0, ZTOIT - 14, 0), (av0, ZTOIT - 14, 50), (av0 - 5, ZTOIT, 0))]), BLANC, .06)]
    bis = [plan3((0, ZTOIT, x * (D - bl)), (900, ZTOIT, x * (D - bl)), (0, ZTOIT - bz, x * D), milieu) for x in (1, -1)]; ang = [plan3((222, 1300, x * LISO), (222, 1400, x * LISO), (262, 1300, x * (D + 3)), milieu) for x in (1, -1)]
    toit.append(solide(bloc((av0 + .3, 2100), (zi, ZTOIT), (-D, D), bis + ang + [ar_(27.4)]), BLANC, .055))
    p, n_ = ar_(27.0); toit.append(solide(bloc((1900, 2100), (Z_AR1 + .2, ZTOIT), (-LISO + .5, LISO - .5), [ar_(0), (p, -n_)]), BLANC, .055))
    q = lambda ds, dz: (S_AR1 + ds, Z_AR1 + dz); toit.append(solide(poutre([q(-2.1, -8), q(1, -8), q(1, 6.5), q(-1.2, 10.4), (dos(Z_AR1 + 13) - .8, Z_AR1 + 13), q(-13, 8.9), q(-2.1, 8.9)], -328.5, 328.5, "lat"), BLANC, .03))      # larmier : il recouvre le bord haut du panneau arrière noir (module pupitre)
    lb = lambda z: D - (z - (ZTOIT - bz)) * bl / bz; pied_ = lambda e: [(lb(ZTOIT - bz + e), ZTOIT - bz + e), (lb(zi - .3), zi - .3), (D - 24, zi - .3), (D - 24, ZTOIT - bz + e)]
    toit.append(solide(poutre(pied_(.2), S_CAV1 - 14, S_CAR0 + 14), BLANC, .02, -1))      # à droite, pas de charnière : le biseau descend jusqu'au panneau
    toit += [solide(poutre(pied_(1.0), a, b), BLANC, .02) for a, b in ((S_CAV1 - 14, S_CAV1 + 25.4), (S_CAR0 - 5.4, S_CAR0 + 14))]      # à gauche, embouts de la charnière, contre les coins noirs
    ajoute(fusion(toit), "CAISSE_TOIT", "Toit : tôle blanche à bords biseautés, repliée sur le pan avant et sur le chanfrein arrière, avec un larmier au-dessus de la grille arrière", "Planches A, B et C ; larmier de 1 mm en saillie [E]", eclate=(0, 9, 0))
    ct = G.CAPOT_TOIT; c0, c1 = ct["s"]; cl, zc0, zc1 = ct["lat"], Z(ct["h"][0]), Z(ct["h"][1] + 16.0);      # dessus 13 mm plus haut que la cote commune : la planche A montre un capot de 36 à 40 mm, la planche B de 23
    zv = zc0 + .46 * (zc1 - zc0)
    pl_ = [plan3((0, zv, x * cl), (900, zv, x * cl), (0, zc1, x * (cl - 17)), milieu) for x in (1, -1)] + [plan3((a, zc0 + 4, 0), (a, zc0 + 4, 50), (a + d_, zc1, 0), milieu) for a, d_ in ((c0, 46), (c1, -46))]
    LO, LS, LF = 137.0, (1240.0, 1570.0), 17.0                                    # panneau à lames de la planche C : demi-largeur, longueur et profondeur de l'ouverture [E]
    ajoute(solide(creuse(bloc((c0, c1), (zc0 - 1, zc1), (-cl, cl), pl_), LS, LO, zc1, LF), BLANC, .06, poche=(*LS, LO, zc1)), "CAISSE_CAPOT_TOIT", "Capot relevé du toit, à bords biseautés", "G.CAPOT_TOIT", eclate=(0, 13, 0))
    CC = T.CartePlane((0, zc1 * m, 0), (1, 0, 0), (0, 0, -1)); cad = lambda l, a, b, q: T.arrondi(np.array([(-l, a), (l, a), (l, b), (-l, b)]) * m, q * m, pas=.3); nl = 7; pl = (LS[1] - LS[0]) / nl; la = []
    for k in range(nl): a = LS[0] + pl * k + 3; la.append(solide(poutre([(a, zc1 - 1.6), (a + 1.6, zc1 - .4), (a + 35, zc1 - 14.6), (a + 33.4, zc1 - 15.8)], -LO + .4, LO - .4, "lat"), GRILLE, 0))      # bord avant en haut : la pluie ne rentre pas en roulant
    la += [dalle(CC, cad(202, LS[0] - 52, LS[1] + 52, 14), -.03, .055, .03, trous=[cad(LO, *LS, 0)])]
    ajoute(fusion(la), "CAISSE_LAMES_TOIT", "Panneau à lames du toit : sortie d'air du compartiment arrière, tenue par quatre vis", "Planche C, vue de dessus ; absent de la planche B ; place et cotes [E]", eclate=(0, 17, 0), densite=1.1)
    trait([(s, zc1, l) for l, s in ((-190, 676), (190, 676), (202, 688), (202, 1122), (190, 1134), (-190, 1134), (-202, 1122), (-202, 688), (-190, 676))])      # panneau d'accès du capot (planche C)
    bo = G.BOUCHON_TOIT; rb = bo["d"] / 2 * m; Mb = repere(H(bo["s"], zc1, 0), (0, 1, 0)); p = revolution([(-.7, 0), (-.7, rb), (.36, rb), (.46, rb - .10), (.46, rb - .52), (.38, rb - .60), (.38, 0)], 44, "gris_boitier", seuil=30).T(Mb) + B.bloc(B.rect(2.4, .52, .2), .34, .60, .07, "gris_boitier").T(Mb)
    ajoute(p, "CAISSE_BOUCHON_TOIT", "Bouchon rond gris du toit, avec sa barrette de manœuvre", "G.BOUCHON_TOIT ; barrette [E]", eclate=(0, 17, 0))
    pil = lambda l, h, r_: T.arrondi(np.array([(-l, 422 - h), (l, 422 - h), (l, 422 + h), (-l, 422 + h)]) * m, r_ * m, pas=.30)
    ajoute(fusion([dalle(CT, pil(58, 19, 18), -.03, .10, .035, trous=[pil(52, 13, 12.5)]), dalle(CT, pil(53, 14, 13), -.025, .012, .005, BLANC)]), "CAISSE_FENTE_TOIT", "Fente à bord relevé à l'avant du toit", "Planche B, vue de dessus ; rôle inconnu [E]", eclate=(0, 12, 0), densite=1.2); q = [(v / m, ZTOIT, u / m) for u, v in pil(59.5, 20.5, 19.5)]; trait(q + q[:1], .045)

    # ------------------------------------------------------------------ coins noirs et anneaux de levage
    ca, cr, aa, ar = G.COIN_AV, G.COIN_AR, G.ANNEAU_AV, G.ANNEAU_AR; l0, l1 = ca["lat"][0], D + 3
    for sg in (1, -1):
        s0, s1 = ca["s"][0], S_CAV1; z0, z1 = Z_CAV, Z(ca["h"][1]); zr = Z(1552); lt = l1 - (z1 - zr) * bl / bz; I = (400, z1 - 8, 330)
        e = 4.6; zn = Z(1551); fa = lambda z, lat: (pan(z) + (lat - LISO - 5) * chs / (D - LISO - 5) - e, z, lat)      # nez : parallèle au chanfrein du montant, 3 mm devant lui
        P = [plan3((0, zr, l1), (900, zr, l1), (0, z1, lt), I), plan3(fa(1345, LISO), fa(1380, LISO), fa(1345, D), I), plan3((s0 + 31, z0, l1), (s0 + 10, z0 + 6, l1), (s0 - 2, zn, LISO), I), plan3((pan(zn), zn, LISO - .5), (pan(z1), z1, LISO - .5), (pan(zn) + 20, zn, l0), I),
             plan3((s1, zr, l1), (s1 - 18, z1, lt), (s1 - 30, z1, l0), I), plan3((s1, zr, l1), (s1 - 13, z0, l1), (s1, zr, l0), I), plan3((0, z0, 352), (900, z0, 352), (0, ZTOIT - 4, l0), I)]
        ajoute(fusion([solide(bloc((s0 - 30, s1), (z0, z1), (l0, l1), P), NOIR, .05, sg), *anneau(aa["s"], z1, aa["d_ext"], aa["d_trou"], aa["lat"], sg)]), "CAISSE_COIN_AV" + let[sg], "Coin avant %s du toit : pièce moulée noire à pans coupés, avec son anneau de levage" % mot[sg], "G.COIN_AV, G.ANNEAU_AV ; planches A et B ; épaisseur de l'anneau et embase [E]", eclate=(5 * sg, 9, 4))
        s0 = S_CAR0; z0, z1 = Z_CAR, Z(cr["h"][1]); zr = (z0 + z1) / 2; lt = l1 - (z1 - zr) * bl / bz; I = (1800, z1 - 8, 330); e3 = 3.6
        P = [plan3((0, zr, l1), (900, zr, l1), (0, z1, lt), I), plan3((0, zr, l1), (900, zr, l1), (0, z0, l1 - 5.5), I), plan3((s0, z1, 0), (s0 + 23, z0, 0), (s0, z1, 50), I), plan3((dos(z1) + e3, z1, 0), (dos(z0) + e3, z0, 0), (dos(z1) + e3, z1, 50), I), plan3((dos(z0) - 21, z0, l1), (dos(z1) - 21, z1, l1), (dos(z0) + e3, z0, l1 - 25), I), plan3((0, z0, 352), (900, z0, 352), (0, ZTOIT - 4, l0), I)]
        la = solide(bloc((cr["languette"] - 9, s0 + 40), (ZTOIT - 2, ZTOIT + 4.5), (LISO - 14, LISO), [plan3((cr["languette"], ZTOIT, 0), (cr["languette"] + 8, ZTOIT + 4.5, 0), (cr["languette"], ZTOIT, 50), I)]), NOIR, .04, sg)
        ajoute(fusion([solide(bloc((s0 - 30, 2100), (z0, z1), (l0, l1), P), NOIR, .05, sg), *anneau(ar["s"], z1, ar["d_ext"], ar["d_trou"], ar["lat"], sg), la]), "CAISSE_COIN_AR" + let[sg], "Coin arrière %s du toit : pièce moulée noire, languette et anneau de levage" % mot[sg], "G.COIN_AR, G.ANNEAU_AR ; languette lue sur la planche B seule ; épaisseur de l'anneau et embase [E]", eclate=(5 * sg, 9, -4))

    # ------------------------------------------------------------------ deux dômes transparents
    pied, glace, dio = [], [], []; ZC = {True: Z(ca["h"][1]), False: Z(cr["h"][1])}; R = 28 * m
    for s, h, lat in G.DOMES:
        M = repere(H(s, ZC[s < 1000], lat), (0, 1, 0)); pied += [revolution([(-.06, 0), (-.06, R + .02), (.10, R + .02), (.14, R - .03), (.14, 0)], 28, "gris_boitier", seuil=30).T(M), revolution([(.12, 0), (.12, .84), (.30, .76), (.46, .52), (1.26, .46), (1.40, .32), (1.40, 0)], 16, "phare_optique", seuil=40).T(M)]
        glace.append(revolution([(.145, 0), (.145, R - .02), (.16, R)] + [(1.32 + .62 * math.sin(t), R - .62 + .62 * math.cos(t)) for t in np.linspace(0, PI / 2, 6)] + [(1.95, 0)], 28, "glace_claire", seuil=50).T(M)); dio.append(revolution([(.62, .46), (.62, .57), (1.10, .57), (1.10, .455)], 12, "lumiere_ambre", ferme=True, seuil=30).T(M))
        FEUX.append(dict(nom="GPU_DOME_" + ("AVD" if s < 1000 else "ARG"), genre="gyro", p=H(s, ZC[s < 1000] + 20, lat), dir=(0, 1, 0), piece="CAISSE_DOMES_DIODES"))
    ajoute(somme(pied), "CAISSE_DOMES_PIEDS", "Pieds et réflecteurs des deux feux du toit", "G.DOMES, planche A ; réflecteur [E]", eclate=(0, 14, 0), densite=1.3); ajoute(somme(glace), "CAISSE_DOMES_GLACES", "Dômes transparents des deux feux du toit", "Planche A", eclate=(0, 18, 0), atlas="V"); ajoute(somme(dio), "CAISSE_DOMES_DIODES", "Couronnes de diodes ambre des deux feux du toit", "Forme et couleur [E] ; la planche A montre un reflet doré", eclate=(0, 16, 0), atlas="L")

    # ------------------------------------------------------------------ vis apparentes (fait B39) et vis peintes du panneau droit
    _, fd = cote(-1); v = [fraisee(9, "torx", n=14).T(M) for M in reps(CD, fd([(a, b) for a in (TR[0] + 17, TR[1] - 17) for b in (TR[2] + 17, TR[3] - 17)]), .085)]
    e = porte(-J - 13); PV = [tuple(np.array(e[a][:2]) + (np.array(e[b][:2]) - e[a][:2]) * (k + .5) / n) for a, b, n in ((0, 1, 3), (1, 2, 2), (6, 7, 2), (9, 10, 1)) for k in range(n)]
    PV = [q for q in PV if not (TR[0] - 12 < q[0] < TR[1] + 12 and q[1] < TR[3] + 12)]; v += [fraisee(6.5, "six", "vis_peinte", 8).T(M) for M in reps(CD, fd(PV), 0)]
    ron = revolution([(-.02, 8.6 * m), (.035, 8.6 * m), (.055, 7.6 * m), (.055, 0)], 14, "joint_noir", seuil=50); v += [(ron + tete(12, "visserie").T(tra(0, 0, .055))).T(M) for M in reps(CT, np.array([(x * 291.0, s) for x in (1, -1) for s in (995.0, 1294.0)]) * m, 0)]
    v += [fraisee(8.5, "six").T(M) for M in reps(CC, np.array([(x * 169.0, s) for x in (1, -1) for s in (LS[0] - 26, LS[1] + 26)]) * m, .055)] + [fraisee(8.5, "six", n=8).T(M) for M in reps(CC, np.array([(x * 184.0, s) for x in (1, -1) for s in (694.0, 1116.0)]) * m, 0)]
    for s, lat, fi, dd in ((290, 300, "inox_poli", 13), (560, 300, "visserie", 10), (560, -300, "inox_poli", 13), (1960, -300, "inox_poli", 13), (1665, 290, "inox_poli", 13), (1665, -290, "visserie", 10)): v.append(tete(dd, fi).T(repere(H(s, ZC[s < 1000], lat), (0, 1, 0))))
    for c in (CG, CD): v += [fraisee(6.5, "six", n=8).T(M) for M in reps(c, np.array([(84.0 if c is CG else -84.0, ZB0 + 13)]) * m, .11)]      # petite vis au pied avant de la bande (planche A)
    v += [fraisee(5.5, "croix", n=10).T(M) for M in reps(CG, np.array([(fs[0] + 14, zc), (fs[1] - 14, zc)]) * m, -.02)]
    ajoute(somme(v), "CAISSE_VIS", "Vis apparentes : trappe, panneau droit, toit et ses deux panneaux, coins, bande et lampe", "Fait B39 ; planches B et C ; vis du panneau droit [E]", niv=1, ouvert=1, densite=1.4)
    vv = [(a, b, d) for a in (VS[0] + 12, VS[1] - 12) for b, d in ((VZ[1] - 12, 8.5), (VZ[0] + 6.6, 7.5))]; ajoute(somme([fraisee(d, "torx", "inox_poli", 14).T(reps(CG, [(s * m, z * m)], .22)[0]) for s, z, d in vv]), "CAISSE_VIS_VERROU", "Quatre vis du cadre du verrou", "Planche C", "PORTE", (22, 5, 3), 1.6, 1, ouvert=1)
    for x in (1, -1): trait([(S_CAV1 + 4, ZTOIT, x * 308), (S_CAR0 - 4, ZTOIT, x * 308)])      # joints longitudinaux du toit (planche B)
    trait([(av0, ZTOIT, -262), (av0, ZTOIT, 262)])
    return L
