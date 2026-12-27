# -*- coding: utf-8 -*-
"""MECANISME DES VOLETS du TBM 960 : trois rails, deux chariots et une chape a galets, deux verins a vis, transmission tournante, moteur, carenages des rails.
Les pieces sont dessinees en MILLIMETRES dans le plan de chaque rail (s vers l'arriere, h vers le haut, t vers le bout d'aile, origine sur l'axe virtuel du volet), puis posees par G.RAILS[k].mat() (dont l'axe Z est +t).
Contours : mouv_aile_mecavolet.py (lisible hors de Blender, pour les superposer aux gabarits)."""
import math
import numpy as np
import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
from geo import *
import formes as FO, fonte as FT, tolerie as T, atlas as AT
import cotes_aile as G, mouv_aile_mecavolet as V
from mouv_aile_mecavolet import coins, rond, sh, arc
K = 1 / 25.4; I4 = np.eye(4); P3 = lambda *p: np.array(p, float)
mil = lambda C: [(a * K, b * K) for a, b, *_ in C]                                   # contour en mm -> pouces
MR = {k: G.RAILS[k].mat() for k in "ICE"}
loc = lambda k, s, h, t=0.0, z=(0, 0, 1), x=None: MR[k] @ FO.repere((s * K, h * K, t * K), z, x)      # repere local pose dans le rail k : origine en mm, axes dans (s, h, t)
rev = lambda P, n, fin, **o: revolution([(z * K, r * K) for z, r in P], n, fin, **o)      # revolution, profil (z, r) en mm
ext = lambda C, a, b, trous=(), fin="rail_creme", **o: extrusion(mil(C), a * K, b * K, [mil(t) for t in trous], fin, **o)
blo = lambda C, a, b, c=.8, fin="rail_creme", bas=0.0: FO.bloc(mil(C), a * K, b * K, c * K, fin, bas=bas * K)
CREME = "rail_creme"


# ================================================================== visserie fermee, a empreinte ; base en z = 0, cotes en mm
def hexa(plat, h, tige_=0.0, fin="visserie", rondelle=0.0, d=None):
    """tete ou ecrou six pans ; rondelle : rayon ; tige_ : bout filete qui depasse"""
    p = Piece(); e = 0.0
    if rondelle: p = p + rev([(-.3, 0), (-.3, rondelle), (1.0, rondelle), (1.0, 0)], 12, fin); e = .8
    p = p + six_pans(plat * K, h * K, 0, fin, e * K)
    if tige_: r = d or plat * .29; p = p + rev([(e + h - .5, 0), (e + h - .5, r), (e + h + tige_ - .5, r), (e + h + tige_, r * .7), (e + h + tige_, 0)], 8, fin)
    return p


def crenele(plat, h, r, fin="acier_usine", goup=True, rondelle=True):
    """ecrou a creneaux avec rondelle, bout filete et goupille fendue"""
    ro = plat * .47; ri = r + .1; hb = h * .62; e = 1.4 if rondelle else 0.0; p = six_pans(plat * K, (hb + .4) * K, 0, fin, e * K)
    if rondelle: p = p + rev([(-.3, 0), (-.3, plat * .62), (e + .3, plat * .62), (e + .3, 0)], 16, "cadmium_jaune")
    for k in range(6):
        a0, a1 = 60 * k + 9, 60 * k + 51; C = [polaire(ro, a) for a in (a0, (a0 + a1) / 2, a1)] + [polaire(ri - .6, a) for a in (a1, a0)]; p = p + ext(C, e + hb, e + h, fin=fin)
    p = p + rev([(e + hb - .5, 0), (e + hb - .5, r), (e + h + .7, r), (e + h + 1.5, r * .72), (e + h + 1.5, 0)], 9, fin)
    if goup: p = p + tige(-ro * 1.12 * K, ro * 1.12 * K, .85 * K, 5, "inox", .01).T(FO.repere((0, 0, (e + (hb + h) / 2) * K), (1, 0, 0)))
    return p


def fendue(r, h=1.0, prof=3.0, fin="visserie", ang=0.0, lf=1.3, pf=.9, n=16):
    """vis fendue a tete cylindrique ou fraisee, a fleur de z = h : disque et deux demi-lunes de part et d'autre de la fente"""
    p = rev([(-prof, 0), (-prof, r * .6), (h - pf - .6, r), (h - pf, r), (h - pf, 0)], n, fin); a = math.degrees(math.asin(lf / 2 / r))
    for s in (0, 180): C = [polaire(r, s + a + (180 - 2 * a) * k / (n // 2)) for k in range(n // 2 + 1)]; p = p + blo(C, h - pf - .5, h, .15, fin)
    return p.T(rot("Z", ang))


def croix(r, h=0.0, prof=2.6, fin="vis_peinte", ang=0.0, n=16, pf=1.5, fond="fond_vis"):
    """vis fraisee cruciforme fermee, a fleur de z = h"""
    l, w = r * .58, r * .17; v = w * 1.12; X = [(l, -w), (l, w), (v, v), (w, l), (-w, l), (-v, v), (-l, w), (-l, -w), (-v, -v), (-w, -l), (w, -l), (v, -v)]; C = rond(0, 0, r, n); p = Piece()
    f = _face([C, X[::-1]], h, 1, fin); g = _face([[(a * .8, b * .8) for a, b in X]], h - pf, 1, fond); p = p + f + g + _lac([(a * .8, b * .8) for a, b in X], h - pf, X, h, -1, fond); D = [(a * .62, b * .62) for a, b in C]
    return (p + _lac(D, h - prof, C, h, 1, fin) + _face([D], h - prof, -1, fin)).T(rot("Z", ang))


# ================================================================== plaque usinee : contour, trous, poches a fond plat et conge, bandes nues autour des glissieres
def _dec(C, d): return FO.rentre(C, -d)                                              # contour direct decale vers l'exterieur


def _face(B, z, haut, fin, du=0.0):
    """polygone a trous dans le plan z (mm), tourne vers +z ou -z"""
    B = [[tuple(q) for q in b] for b in B]; plat = [q for b in B for q in b]; tri = tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in B]); F, U = [], []
    for t in tri:
        a, b, c = t; s = (plat[b][0] - plat[a][0]) * (plat[c][1] - plat[a][1]) - (plat[b][1] - plat[a][1]) * (plat[c][0] - plat[a][0])
        if abs(s) < 1e-7: continue
        if (s < 0) == (haut > 0): b, c = c, b
        F.append((a, b, c)); U.append([((haut * plat[i][0]) * K + du + (0 if haut > 0 else 400), plat[i][1] * K) for i in (a, b, c)])
    return Piece().ajoute([(x * K, y * K, z * K) for x, y in plat], F, U, fin)


_nl = [0]
def _lac(C0, z0, C1, z1, sens, fin, suite=None):
    """ruban entre deux contours de meme longueur, z0 < z1 ; sens +1 : bord exterieur, -1 : bord d'un trou ou d'une poche"""
    n = len(C0); assert n == len(C1), (n, len(C1)); V_ = [(x * K, y * K, z0 * K) for x, y in C0] + [(x * K, y * K, z1 * K) for x, y in C1]; F, U = [], []; _nl[0] += 1; dec = 1000.0 + 50 * _nl[0]; a = 0.0; w = max(math.hypot(z1 - z0, math.dist(C0[0], C1[0])), .3) * K
    for i in range(n):
        j = (i + 1) % n; l = math.dist(C1[i], C1[j]) * K
        if a > 8.0: a = 0.0; dec += 13.0
        q, u = (i, j, n + j, n + i), [(dec + a, 0), (dec + a + l, 0), (dec + a + l, w), (dec + a, w)]
        if sens < 0: q, u = q[::-1], u[::-1]
        F.append(q); U.append(u); a += l
    return Piece().ajoute(V_, F, U, fin)


def plaque(C, z0, z1, trous=(), poches=(), bandes=(), fin=CREME, ch=.7, fin_bande="rail_nu", conge=2.4, fin_chant=None):
    """C : contour direct (mm). trous : (contour, finition ou None). poches : (contour, cote +1/-1, z du fond, [trous qu'elle contient]). bandes : (contour, numero du trou) : anneau nu autour d'une glissiere, sur les deux faces."""
    p = Piece(); haut, bas = [_dec(C, -ch)], [_dec(C, -ch)]; dans = {i: q for q in poches for i in q[3]}; anneaux = {i: B for B, i in bandes}
    p = p + _lac(C, z0 + ch, C, z1 - ch, 1, fin_chant or fin) + _lac(C, z1 - ch, haut[0], z1, 1, fin) + _lac(bas[0], z0, C, z0 + ch, 1, fin)
    for i, (H, f) in enumerate(trous):
        f = f or fin; q = dans.get(i); a = q[2] if q and q[1] < 0 else z0; b = q[2] if q and q[1] > 0 else z1; c = min(ch, .5); E = _dec(H, c); p = p + _lac(H, a + c, H, b - c, -1, f) + _lac(H, b - c, E, b, -1, f) + _lac(E, a, H, a + c, -1, f)
        for z, L, s in ((b, haut, 1), (a, bas, -1)):
            if q and q[1] == s: continue
            if i in anneaux: L.append(anneaux[i]); p = p + _face([anneaux[i], E], z, s, fin_bande, 60.0)
            else: L.append(E)
    for P, s, zf, idx in poches:
        E = _dec(P, .7); D = _dec(P, -conge); m = _dec(P, -conge * .3); g = conge * .3; L = haut if s > 0 else bas; L.append(E); ze = z1 if s > 0 else z0
        N = [(zf, D), (zf + s * conge * .8, P), (ze - s * .7, P), (ze, E)]
        for (za, A), (zb, B) in zip(N[:-1], N[1:]): p = p + (_lac(A, za, B, zb, -1, fin) if s > 0 else _lac(B, zb, A, za, -1, fin))
        p = p + _face([D] + [_dec(trous[i][0], min(ch, .5)) for i in idx], zf, s, fin, 90.0)
    return p + _face(haut, z1, 1, fin) + _face(bas, z0, -1, fin)


_DIR = [(math.sqrt(1 - ((i + .5) / 26) ** 2) * math.cos(2.39996 * i), math.sqrt(1 - ((i + .5) / 26) ** 2) * math.sin(2.39996 * i), (i + .5) / 26) for i in range(26)]
def _sans_faces_cachees(bm, portee=3.0):
    """retire les faces qu'aucun rayon ne relie au dehors de l'objet (base des vis, dessous des rondelles, bouts enfonces) : elles ne se voient jamais, l'objet est rigide ; chaque face est eprouvee en son centre et pres de chacun de ses coins"""
    t = BVHTree.FromBMesh(bm); D = [Vector(d) for d in _DIR]; mort = []; L = portee * IN
    for f in bm.faces:
        n = f.normal
        if n.length < .5: continue
        q = n.to_track_quat("Z", "Y"); R = [q @ d for d in D]; c = f.calc_center_median(); vu = False
        for p in [c] + [v.co * .86 + c * .14 for v in f.verts] + [(e.verts[0].co + e.verts[1].co) * .43 + c * .14 for e in f.edges]:
            for d in R:
                if t.ray_cast(p + n * 2e-6, d, L)[0] is None: vu = True; break
            if vu: break
        if not vu: mort.append(f)
    if mort: bmesh.ops.delete(bm, geom=mort, context="FACES")
    return len(mort)


def leger(p, nom, angle=35.0):
    """pond, sans les faces cachees : a reserver aux assemblages de vis, d'ecrous et de tubes (objet ouvert, dit dans la liste)"""
    return pond(p, nom, angle, True)


def pond(p, nom, angle=35.0, cache=False):
    """objet a normales ponderees : les conges restent doux, les grandes faces restent planes"""
    p.angle = angle; o = objet(p, nom, angle=angle); bm = bmesh.new(); bm.from_mesh(o.data); b = [e for e in bm.edges if len(e.link_faces) != 2]
    if b: print('   ', nom, 'bords ouverts avant allegement :', len(b), [np.round(np.array(v.co) / IN, 2).tolist() for v in b[0].verts])
    k = _sans_faces_cachees(bm) if cache else 0; s = [v for v in bm.verts if not v.link_faces]
    if s: bmesh.ops.delete(bm, geom=s, context="VERTS")
    if s or k: bm.to_mesh(o.data)
    bm.free(); AT.normales_ponderees(o)
    if cache: o["ouvert"] = 1      # faces cachees retirees, voir _sans_faces_cachees
    return o


NT = dict(oreille=12, allege=30, moyen=14, petit=8, support=6, palier=20, bague=8, boulon=12)


def _rail(R, k, z0, z1, cote, fond, contient):
    """plaque d'un rail : la glissiere est le trou 0, puis la liste R["trous"] ; contient : {nom de poche : genres ou indices des trous qu'elle entoure}"""
    trous = [(R["glissiere"], "graisse")] + [(rond(s, h, r, NT[g]), None) for g, s, h, r in R["trous"]]; poches = [(_dec(c, 1.0) if k == "E" else c, cote, fond, contient.get(n, [])) for n, c in R["poches"].items()]
    return plaque(R["contour"], z0, z1, trous, poches, [(R["bande"], 0)])


def bague(k, s, h, ri, re, z0, z1, fin="bronze", n=16, jz=.4): return rev([(z0 - jz, ri), (z0 - jz, re), (z1 + jz, re), (z1 + jz, ri)], n, fin, ferme=True).T(loc(k, s, h))


def rail_i():
    p = _rail(V.RI, "I", -V.EP, V.EP, 1, V.FOND_I, dict(ame=[3, 4, 5, 6, 7, 8])).T(MR["I"])      # trous 3 et 4 : grands allegements ; 5 a 8 : moyens
    for s, h in ((-309, 552), (-296, 399)): p = p + bague("I", s, h, 4.0, 6.2, -7, 7)
    for s, h, r in ((-212, 517.5, 7.5), (-94, 484, 7.5)): p = p + bague("I", s, h, 3.9, r, 6.8, 7.0, CREME, 14, .5)
    return p


def rail_e():
    p = _rail(V.RE, "E", -V.EP, V.EP, -1, V.FOND_E, dict(ame=[4, 5, 6, 7, 8, 9, 10])).T(MR["E"])
    for s, h in ((-209, 336), (-208, 216)): p = p + bague("E", s, h, 4.0, 9.4, -7, 7, "rail_nu", 18, .4)
    return p + bague("E", -95, 209, 3.0, 7.2, -7, 6.9, "acier_usine", 14, .5)


def rail_c():
    R = V.RC; trous = [(R["glissiere"], "graisse")] + [(rond(s, h, r, 12), None) for g, s, h, r in R["trous"]]; po = [(c, 1, 1.5, []) for c in R["poches"].values()] + [(c, -1, -1.5, []) for c in R["poches"].values()]
    return plaque(R["contour"], -6.0, 6.0, trous, po, [(R["bande"], 0)], conge=2.0).T(MR["C"])


# ================================================================== chariots
def _chariot(k, triangles):
    """plaque a nervures et bossages, coulee par champ de distances (pouces, repere du rail) : ame de 27 a 30 mm du plan du rail, nervures et bossages du cote du rail"""
    D = V.CHARIOT_I if k == "I" else V.CHARIOT_E; sg = 1 if k == "I" else -1; g0, g1 = [np.array(q) for q in V.GAL[k]]; B = [np.array(q[:2]) for q in D["bloc"]]; bo = [np.array(q[:2]) for q in D["boulons"]]
    Z = lambda a, b: (min(sg * a, sg * b) * K, max(sg * a, sg * b) * K); cyl = lambda c, r, a, b, ch=.7: FT.cylindre((c[0] * K, c[1] * K, Z(a, b)[0]), (c[0] * K, c[1] * K, Z(a, b)[1]), r * K, ch * K)

    def nerv(P, e, a, b=28.0, r=1.0):
        """nervure le long d'une ligne brisee, epaisseur e, de |t| = a a b"""
        F = []
        for p, q in zip(P[:-1], P[1:]): p, q = np.array(p), np.array(q); u = (q - p) / np.linalg.norm(q - p); n = np.array([-u[1], u[0]]) * e / 2; F.append(FT.prisme(mil([p - n - u * e * .3, q - n + u * e * .3, q + n + u * e * .3, p + n - u * e * .3]), I4, *Z(a, b), r * K))
        return FT.union(*F) if len(F) > 1 else F[0]
    ame = FT.prisme(mil(D["contour"]), I4, *Z(V.T_AME, V.T_FACE), .5 * K)
    if k == "I":
        N = [nerv([g1, (g1 + B[3]) / 2 + (3, -4), B[3] + (3, 4)], 7.5, 14.5), nerv([g0, g1], 6.5, 14.5), nerv([g0, B[2] + (-1, 4)], 7.5, 14.5), nerv([g1, (61, 414)], 6.5, 17), nerv([g1, (38, 457.5)], 6.5, 18), nerv([g0, (-71, 455)], 6.5, 18), nerv([g0, (-99, 424), (-108, 408)], 6.5, 20),
             nerv([(38, 457.5), (77, 460)], 5.0, 22), nerv([(-71, 455.5), (38, 457.8)], 4.0, 23.5)]
        ch, creux = [bo[1], bo[2]], []
    else:
        N = [nerv([g0, B[2] + (-1, 3)], 8.0, 14.5), nerv([g0, g1], 8.5, 14.5), nerv([g1, B[3] + (4, 5)], 8.5, 14.5), nerv([g1, (46, 252), bo[2]], 6.5, 19), nerv([g0, (-51, 254)], 7.0, 20), nerv([B[2], B[3]], 9.0, 14.5), nerv([(-44, 276.5), (44, 277)], 4.0, 23)]
        ch, creux = [], []
    bos = [cyl(g0, 12.0, 11.9, 28.5), cyl(g1, 12.0, 11.9, 28.5)] + [cyl(b, 6.6, 19.0, 28.5) for b in ch] + [cyl(b, 5.4, 6.2, 28.5, .3) for b in B]      # bossages des axes, des boulons, piliers du bloc
    f = FT.union(FT.union(ame, *N, *bos[:2 + len(ch)], r=3.2 * K), *bos[2 + len(ch):], r=1.4 * K); tr = V.ECR[k]
    f = FT.moins(f, *[cyl(b, 2.9, 5, 32, .0) for b in bo], cyl(tr, 4.9, 24, 32, 0.0))
    P = np.array(D["contour"]); lo, hi = np.r_[P.min(0) - 2, min(sg * 5, sg * 32)] * K, np.r_[P.max(0) + 2, max(sg * 5, sg * 32)] * K
    return FT.coule(f, lo, hi, "MVOLET_CHARIOT_" + k, triangles, CREME, M=MR[k], pas=.030)


def _axes(k):
    """axes de galets (tete bronze cote volet, ecrou crenele de l'autre cote), bloc d'ecrou, vis fendues, boulons vers la nervure du volet, temoins rouges"""
    D = V.CHARIOT_I if k == "I" else V.CHARIOT_E; sg = 1 if k == "I" else -1; p = Piece(); m = lambda s, h, t, z=1, x=None: loc(k, s, h, sg * t, (0, 0, sg * z), x)
    for i, (s, h) in enumerate(V.GAL[k]):
        p = p + rev([(-14.2, 0), (-14.2, 5.4), (-13.8, 5.9), (26.0, 5.9), (26.0, 7.9), (30.9, 7.9), (31.3, 7.4), (31.3, 0)], 16, "bronze").T(m(s, h, 0)) + crenele(15.0, 6.6, 4.6).T(m(s, h, -12.4, -1, (math.cos(i + .3), math.sin(i + .3), 0)))
    B = np.array([q[:2] for q in D["bloc"]]); c = B.mean(0); u = B[1] - B[0]; u /= np.linalg.norm(u); v = np.array([-u[1], u[0]]); l = (B - c) @ np.stack([u, v], 1); x1, y0, y1 = abs(l[:, 0]).mean(), l[:2, 1].mean(), l[2:, 1].mean(); r = 6.2
    C = coins([(-x1 - r, y0 - r, r), (x1 + r, y0 - r, r), (x1 + r, y0 + r + 1, 5), (x1 + 2.6, y0 + r + 6, 5), (x1 + 2.6, y1 - r - 6, 5), (x1 + r, y1 - r - 1, 5), (x1 + r, y1 + r, r), (-x1 - r, y1 + r, r), (-x1 - r, y1 - r - 1, 5), (-x1 - 2.6, y1 - r - 6, 5), (-x1 - 2.6, y0 + r + 6, 5), (-x1 - r, y0 + r + 1, 5)], 30)
    tr = (np.array(V.ECR[k][:2]) - c) @ np.stack([u, v], 1); q = plaque(C, -6.4, .4, [(rond(*tr, 4.75, 16), None)], ch=.9) + rev([(-6.8, 4.7), (-6.8, 6.6), (-5.5, 6.6), (-5.5, 4.7)], 16, "acier_usine", ferme=True).T(tra(tr[0] * K, tr[1] * K, 0))      # bloc : z = -t local, de 0 (rail) a 6 mm
    for i, (x, y) in enumerate(l): q = q + fendue(4.9, .35, 1.5, "visserie", (35, -60, 10, 80)[i], n=14).T(tra(x * K, y * K, .4 * K)) + (ext([(x + 3, y + 5.2), (x + 5.8, y + 7.2), (x + 5.0, y + 8.4), (x + 2.2, y + 6)] if y > 0 else [(x - 1, y + 5.2), (x + 1, y + 5.2), (x + .8, y + 8.6), (x - .8, y + 8.6)], .1, .62, fin="pion_raye") if i % 2 == 0 else Piece())
    M = I4.copy(); M[:2, 0], M[:2, 1], M[2, 2] = u, v, 1; M[:3, 3] = (*(c * K), 0); q = q.T(M); S = np.diag([1, 1, -sg, 1.0]); S[2, 3] = 0; p = p + q.T(MR[k] @ S)      # le dessus du bloc regarde le rail
    for i, b in enumerate(D["boulons"]):
        p = p + rev([(26.9, 0), (26.9, 4.6), (27.6, 4.6), (27.6, 2.8), (30.2, 2.8), (30.2, 6.0), (34.6, 6.0), (34.6, 0)], 14, "visserie").T(m(b[0], b[1], 0)) if k == "I" and i == 3 else p + rev([(29.9, 0), (29.9, 6.0), (34.6, 6.0), (34.6, 0)], 14, "visserie").T(m(b[0], b[1], 0)) + hexa(9.5, 4.2, 0, "cadmium_jaune", 6.2).T(m(b[0], b[1], 27.0 if not (k == "I" and i in (1, 2)) else 19.0, -1))
    return p


def galet(k, n=22):
    """galet et ses deux joues, d'une piece : il roule sur la paroi haute de la glissiere"""
    c, r, a = ("C", 18.5, 9.6) if k == "C" else (k[0], 21.0, 11.5); i = 0 if k == "C" else int(k[1]) - 1; b = 6.4 if k == "C" else 7.4; s, h = V.GAL[c][i]
    p = rev([(-a, 6.1), (-a, r - .7), (-a + .7, r), (-b, r - .3), (-b, 12.6), (-b + .8, V.RG), (b - .8, V.RG), (b, 12.6), (b, r - .3), (a - .7, r), (a, r - .7), (a, 6.1)], n, "rail_nu", ferme=True, fins=["acier_usine"] * 4 + ["rail_nu"] * 3 + ["acier_usine"] * 5)
    for q in (0, 120, 240): p = p + rev([(a - .5, 0), (a - .5, 1.9), (a + .22, 1.7), (a + .22, 0)], 6, "vis_noire").T(tra(13.4 * math.cos(q * RAD) * K, 13.4 * math.sin(q * RAD) * K, 0))      # trois ergots : la rotation se voit
    return p.T(loc(c, s, h))


def chariot(k, triangles): o = _chariot(k, triangles); return o


# ================================================================== verins a vis : dessines une fois (mm) dans leur repere, x le long de la vis depuis le pivot, y vers le haut, z = |t| ; miroir pour le verin externe
NOIR = "verin_volet_noir"; AX = np.array([29.7, 22.9]); ZV = 17.5                     # axe de l'arbre d'entree dans ce repere ; plan de la vis
def _mv(k):
    r = G.RAILS[k]; p, e = r.sht(G.pivot(r)), r.sht(G.ecrou(r, 0.0)); u = (e - p)[:2]; u = u / np.linalg.norm(u); M = I4.copy(); M[:2, 0] = u; M[:2, 1] = (-u[1], u[0]); M[2, 2] = 1 if k == "I" else -1; M[:3, 3] = (p[0] * K, p[1] * K, 0); return MR[k] @ M
MV = {k: _mv(k) for k in "IE"}; L0 = {k: float(np.linalg.norm(np.array(V.ECR[k][:2]) - G.RAILS[k].sht(G.pivot(G.RAILS[k]))[:2])) for k in "IE"}      # longueur pivot -> ecrou, volet rentre
FX = ((1, 0, 0), (0, 1, 0))                                                          # repere tourne : Z le long de la vis, X vers le haut


def fente(r, h, fin="visserie", ang=0.0, lf=1.2, n=6):
    """petite vis a tete fendue : deux demi-lunes separees par la fente, posees sur z = 0"""
    a = math.degrees(math.asin(lf / 2 / r)); p = Piece()
    for s in (0, 180): p = p + blo([polaire(r, s + a + (180 - 2 * a) * k / n) for k in range(n + 1)], -.4, h, min(.45, h * .4), fin)
    return p.T(rot("Z", ang))


def roue(r0, r1, n, z0, z1, fin, a=.30):
    """bague ou arbre cannele : n dents"""
    C = []
    for k in range(n): C += [polaire(r1, 360 * (k + q) / n) for q in (-a / 2 - .02, a / 2 + .02)] + [polaire(r0, 360 * (k + q) / n) for q in (.5 - a / 2, .5 + a / 2)]
    return ext(C, z0, z1, fin=fin)


def filet(r, prof, pas, x0, x1, n, fin, main=-1):
    """filet a helice reelle le long de Z (mm) : deux flancs par spire, bouts fermes ; main -1 : pas a gauche ; UV = cylindre deroule"""
    m = int((x1 - x0 - pas) / pas * n); V_, F, U = [], [], []; c = 2 * math.pi * r / n * K
    for i in range(m + n + 1): f = main * 2 * math.pi * i / n; V_.append(((r - prof) * math.cos(f) * K, (r - prof) * math.sin(f) * K, (x0 + pas * i / n) * K))
    for i in range(m + 1): f = main * 2 * math.pi * i / n; V_.append((r * math.cos(f) * K, r * math.sin(f) * K, (x0 + pas * (i / n + .5)) * K))
    R, C = (lambda i: i), (lambda i: m + n + 1 + i); q = lambda i, j: ((i % n) * c, j)
    for i in range(m):
        a = (i % n) * c; z = [V_[t][2] for t in (R(i), R(i + 1), C(i + 1), C(i), R(i + n), R(i + n + 1))]
        for T_, uv in (((R(i), R(i + 1), C(i + 1), C(i)), ((a, z[0]), (a + c, z[1]), (a + c, z[2]), (a, z[3]))), ((C(i), C(i + 1), R(i + n + 1), R(i + n)), ((a, z[3]), (a + c, z[2]), (a + c, z[5]), (a, z[4])))):
            F.append(T_[::main]); U.append(list(uv)[::main])
    g = len(V_); V_ += [(0, 0, (x0 + pas) * K), (0, 0, (x1 - pas) * K)]
    for bord, som, sens in (([R(i) for i in range(n + 1)] + [C(0)], g, -main), ([R(i) for i in range(m, m + n + 1)] + [C(m)], g + 1, main)):
        for i in range(len(bord)): a, b = bord[i], bord[(i + 1) % len(bord)]; T_ = (a, b, som)[::sens]; F.append(T_); U.append([(V_[j][0] + 30, V_[j][1] + 30 * sens) for j in T_])
    return Piece().ajoute(V_, F, U, fin)


def _corps(k, tri):
    """corps du reducteur : cylindre a meplats autour de l'arbre, carter de la vis, oreille du pivot ; fondus par conges"""
    M = MV[k]; o = [0, 0, 1.0]; c = lambda x, y, r, a, b, ch=.6: FT.cylindre((x * K, y * K, a * K), (x * K, y * K, b * K), r * K, ch * K); oc = [polaire(20.2 / math.cos(math.pi / 8), 22.5 + 45 * i) for i in range(8)]
    corps = FT.inter(c(*AX, 21.0, 9.2, 46.4), FT.prisme(mil([(x + AX[0], y + AX[1]) for x, y in oc]), I4, 8 * K, 48 * K, .8 * K)); carter = FT.prisme(mil(coins([(19, -13.5, 6), (47, -13.5, 6), (47, 22, 4), (19, 22, 4)])), I4, 8.6 * K, 33.5 * K, 3.0 * K)
    ore = FT.prisme(mil(FO.enveloppe([(0, 0, 10.4), (24, 7, 15.0)], 24)), I4, 11.8 * K, 23.2 * K, .8 * K); f = FT.moins(FT.union(corps, carter, ore, r=2.6 * K), c(0, 0, 5.6, 5, 30, 0)); lo, hi = np.array([-12, -16, 7.0]) * K, np.array([53, 46, 48.0]) * K
    if k == "E": S = np.array([1, 1, -1.0]); return FT.coule(lambda P: f(P * S), np.array([lo[0], lo[1], -hi[2]]), np.array([hi[0], hi[1], -lo[2]]), "MVOLET_CORPS_" + k, tri, NOIR, M=M @ np.diag([1, 1, -1, 1.0]), pas=.045)
    return FT.coule(f, lo, hi, "MVOLET_CORPS_" + k, tri, NOIR, M=M, pas=.045)


def _habille(k):
    """tube, collier, brides, boite du capteur, connecteur, cable et vis du verin"""
    I = k == "I"; D = V.VERIN[k]; rt, (c0, c1, rc), b = D["r_tube"], D["collier"], D["bout_tube"]; p = Piece(); m = lambda x, y, z, Z=(0, 0, 1), X=None: MV[k] @ FO.repere((x * K, y * K, z * K), Z, X)
    p = p + rev([(51, 0), (51, 10.3), (56.5, 10.3), (60.0, rt + .25), (63, rt), (c0 - 2.2, rt), (c0, rc), (c1 - 4.5, rc), (c1, rt + .15), (c1 + .1, rt - .35), (b - .8, rt - .35), (b, rt - 1.0), (b, 0)], 24, NOIR).T(m(0, 0, ZV, *FX))      # tube a collier et nez
    p = p + blo(coins([(-19, 8.5, 0), (-24, 14, 0), (-24, 33.5, 0), (-18, 39.5, 0), (18, 39.5, 0), (24, 33.5, 0), (24, 14, 0), (19, 8.5, 0)]), 44.6, 53.0, 1.0, NOIR, bas=.6).T(m(0, 0, 0, *FX))      # bride cote tube, coins abattus
    for i, (y, z) in enumerate(((-18.5, 15), (-18.5, 32), (18.5, 15), (18.5, 32))): p = p + fente(3.1, 1.5, "visserie", 35 * i + 20).T(m(53.0, y, z, *FX))
    Q = coins([(6.2, -.6, 4.5), (53.2, -.6, 4.5), (53.2, 46.4, 4.5), (6.2, 46.4, 4.5)], 31); p = p + plaque(Q, 45.6, 50.8, [(rond(x, y, 1.8, 8), "fond_vis") for x in (11, 48.4) for y in (4.2, 41.6)], fin=NOIR, ch=.7).T(MV[k]) + rev([(50.3, 0), (50.3, 13.5), (52.6, 13.5), (53.6, 12.4), (53.6, 0)], 20, NOIR).T(m(*AX, 0))      # bride carree a quatre trous, cote arbre
    x0, x1 = 7.4, 50.8; ya, yb, yh = (6.4, 7.8, 45.6) if I else (24.4, 16.2, 60.5); z0, z1, zp = (-29.0, 4.6, 9.8) if I else (-21.0, 8.9, 13.4); bi = lambda cx, cy, a0: [(cx + 7 * math.cos(q * RAD), cy + 7 * math.sin(q * RAD)) for q in (a0, a0 - 30, a0 - 60, a0 - 90)]
    p = p + blo([(x0, ya)] + bi(x1, yb, 180) + bi(x1, yh, 270) + [(x0 + 4, yh), (x0, yh - 4)], z0, z1 + .6, .9, NOIR, bas=.9).T(MV[k]) + blo(coins([(x0 - 2, ya - .4 if I else 2, 3), (x1 + 2, yb - .4 if I else 2, 3), (x1 + 2, yh + 1, 3), (x0 - 2, yh + 1, 3)], 31), z1, zp, .7, NOIR, bas=.7).T(MV[k])      # boite du capteur a coins creuses, sa platine
    if I:
        for y in (yb + .8, yh - .8): p = p + fente(4.0, 2.2, "visserie", 25).T(m(x1 - .8, y, z1, (0, 0, -1)))
        p = p + rev([(z0 - 1.6, 0), (z0 - 1.6, 10.5), (z0 - .8, 11.3), (z0 + .5, 11.3), (z0 + .5, 0)], 18, NOIR).T(m(*AX, 0))
    p = p + fente(4.2, 1.8, "visserie", 40).T(m(31, -13.2, 27, (0, -1, 0))) + rev([(-.3, 0), (-.3, 5.6), (.45, 5.6), (.45, 0)], 14, "cadmium_jaune").T(m(31, -13.4, 27, (0, -1, 0)))      # vis de graissage
    for z in (11.4, 23.6): s = 1 if z > 20 else -1; p = p + rev([(-1.4, 4.75), (-1.4, 7.0), (.3, 7.0), (.3, 4.75)], 16, "bronze", ferme=True).T(m(0, 0, z, (0, 0, s)))      # bague bronze du pivot
    cx, cy, d = (-3, 53, 0) if I else (-11, 41, 9); q = lambda z: m(cx, cy, z + d)      # connecteur noir crenele, manchon gris, gaine en boucle
    p = p + roue(9.3, 10.6, 9, 33, 45, "anodise_noir").T(q(0)) + rev([(2, 0), (2, 6.6), (6, 9.3), (19, 9.6), (19.5, 8.7), (33.3, 8.7), (33.3, 0)], 14, "gaine_noire").T(q(0)) + rev([(44.8, 0), (44.8, 7.4), (46.6, 7.4), (46.6, 0)], 12, "acier_usine").T(q(0)) + rev([(-14, 0), (-14, 6.2), (2.5, 6.2), (2.5, 0)], 12, "gaine_noire").T(q(0))
    P = [(cx, cy, d - 12), (cx, cy, d - 20), (cx + 2, cy - 3, d - 25), (cx + 7, cy - 6, d - 25), (cx + 11, cy - 8, d - 21), (x0 + 3, cy - 10, d - 15)]; p = p + FO.balaye(FO.souple([tuple(np.array(v) * K) for v in P], 5 * K), 5.0 * K, 8, "gaine_noire", True).T(MV[k])
    p = p + rev([(-5.5, 6.0), (-5.5, 7.3), (-2.5, 7.3), (-2.5, 6.0)], 12, "anodise_noir", ferme=True).T(q(0)); return p


def support(k):
    """attache du pivot : interne, equerre blanche a quatre boulons et fourche orientable (vraie piece) ; externe, etrier boulonne sur les quatre trous du rail"""
    sg = 1 if k == "I" else -1; p = Piece(); S = V.SUPPORT_I if k == "I" else V.SUPPORT_E; cx, cy = S["centre"]; a = S.get("incl", 0.0); Mk = lambda s, h, t, z=(0, 0, 1), x=None: loc(k, s, h, sg * t, (z[0], z[1], sg * z[2]), x)
    W = np.diag([1, 1, sg, 1.0]); R = W @ tra(cx * K, cy * K, 0) @ rot("Z", a); l, h = S["l"] / 2, S["h"] / 2; pl = lambda C, *o, **q: plaque(C, *o, **q)
    p = p + pl(coins([(-l, -h, 8), (l, -h, 8), (l, h, 8), (-l, h, 8)], 30), 7.06, 10.4, fin="train_blanc", ch=.7).T(MR[k] @ R)
    for i, (s, y) in enumerate(S["trous"]): p = p + hexa(8.0, 3.4, 1.6, "cadmium_jaune", 5.6).T(Mk(s, y, 10.3)) + ext([(3.5, 4.4), (5.0, 3.8), (8.0, 7.6), (6.4, 8.2)], .5, 1.0, fin="pion_raye").T(Mk(s, y, 10.3))
    if k == "I":
        p = p + blo([(-9.7, 10.2), (-9.7, 16.0), (-5.2, 25.4), (5.2, 25.4), (9.7, 16.0), (9.7, 10.2)], -8.6, 11.6, .8, "train_blanc", bas=.8).T(MR["I"] @ tra(cx * K, cy * K, 0) @ FO.repere((0, 0, 0), (0, 1, 0), (-1, 0, 0)))      # bossage demi-hexagonal, axe vertical
        F = coins([(-9.2, 386.4), (9.2, 386.4), (9.2, 409)], 15); dos = [(-9.2, 386.4), (9.2, 386.4)] + [(9.2 * math.cos(q * RAD), 409 + 9.2 * math.sin(q * RAD)) for q in range(0, 181, 22)]; dos = [(x + cx, y) for x, y in dos]
        for t0, t1 in ((7.3, 10.9), (24.3, 27.9)): p = p + blo(dos, t0, t1, .5, "cadmium_jaune", bas=.5).T(MR["I"])
        p = p + blo([(x + cx, y) for x, y in ((-9.2, 386.4), (9.2, 386.4), (9.2, 392.5), (-9.2, 392.5))], 10.5, 24.7, .1, "cadmium_jaune").T(MR["I"]) + rev([(-1.6, 0), (-1.6, 9.0), (1.2, 9.0), (1.2, 0)], 18, "cadmium_jaune").T(loc("I", cx, 366.0, 17.5, (0, -1, 0))) + crenele(14.0, 6.6, 4.6, "acier_nu", True, False).T(loc("I", cx, 364.9, 17.5, (0, -1, 0), (1, 0, .3)))
    else:
        m = lambda x, y, z, Z=(0, 0, 1), X=None: MV[k] @ FO.repere((x * K, y * K, z * K), Z, X); p = p + blo([(-19, 10.2), (-12.4, 10.2), (-12.4, 24.2), (11, 24.2), (11, 27.8), (-16, 27.8), (-19, 24.8)], -9.5, 9.5, .6, "train_blanc", bas=.6).T(MV[k] @ FO.repere((0, 0, 0), (0, -1, 0), (1, 0, 0)))      # etrier : ame devant le pivot, joue du dehors
    q = G.RAILS[k].sht(G.pivot(G.RAILS[k])); p = p + rev([(4.6 if k == "I" else 9.9, 0), (4.6 if k == "I" else 9.9, 6.4), (7.4 if k == "I" else 11.2, 6.4), (7.4 if k == "I" else 11.2, 4.6), (28.0, 4.6), (28.0, 0)], 14, "acier_usine").T(Mk(q[0], q[1], 0)) + crenele(13.0, 6.2, 4.4, "acier_usine").T(Mk(q[0], q[1], 27.7, x=(.6, .8, 0)))
    return p


def vis(k):
    """vis a filet reel (pas a gauche dans l'espace : l'ecrou s'eloigne quand l'arbre tourne) et butee de bout, argentee, percee en croix"""
    D = V.VERIN[k]; r = D["r_vis"]; q = G.RAILS[k]; e = V.ECR[k]; s0, h0, t0 = q.sht(G.pivot(q)); M = loc(k, s0, h0, t0, (e[0] - s0, e[1] - h0, 0), (0, 0, 1)); a, b = D["bout"]; x0, x1 = D["fil"]
    p = filet(r, .95 if k == "I" else .72, G.PAS_VIS[k], x0, x1, 10 if k == "I" else 8, "vis_noire").T(M); R = r + (.9 if k == "I" else 1.6); C = [polaire(R, w) for w in (-52, -26, 0, 26, 52)]; C = C + [(-x, y) for x, y in C][::-1]
    p = p + rev([(a, 0), (a, R + .5), (a + 1, R + .9), (a + 4.4, R + .9), (a + 5, R), (a + 6, R), (a + 6, 0)], 18, "acier_usine").T(M) + blo(coins([(*c, 0) for c in C]), a + 5.6, b, .9, "acier_usine").T(M)
    for s in (1, -1): p = p + rev([(R - .6, 0), (R - .6, 1.9), (R + .06, 1.9), (R + .06, 0)], 10, "fond_vis").T(M @ FO.repere((0, 0, (b - 3.6) * K), (s, 0, 0)))
    return p


def ecrou(k):
    """ecrou a tourillons : nez cylindrique, corps noir a coins abattus, deux plaquettes d'acier a quatre vis fendues, bague crenelee"""
    I = k == "I"; c = 13.0 if I else 11.0; n0, rn, x1, r1 = (-25.5, 9.4, 17.0, 9.3) if I else (-16.0, 8.2, 13.6, 8.2); m = lambda x, y, z, Z=(0, 0, 1), X=None: MV[k] @ FO.repere(((x + L0[k]) * K, y * K, z * K), Z, X)
    p = blo(coins([(-c, -c + 3.4), (-c + 3.4, -c), (c - 3.4, -c), (c, -c + 3.4), (c, c - 3.4), (c - 3.4, c), (-c + 3.4, c), (-c, c - 3.4)]), ZV - 9.2, ZV + 9.2, .9, NOIR, bas=.9).T(m(0, 0, 0))
    p = p + rev([(n0, 0), (n0, rn - .7), (n0 + .7, rn), (-c - 2.5, rn), (-c - 1.5, 9.4 if I else rn + .8), (-c + .5, 9.4 if I else rn + .8), (-c + .5, 0)], 20, NOIR).T(m(0, 0, ZV, *FX)) + roue(r1 - 1.0, r1, 10, c - .5, x1, "acier_usine", .55).T(m(0, 0, ZV, *FX))
    for z, Z in ((ZV + 9.0, 1), (ZV - 9.0, -1)): p = p + rev([(-.5, 0), (-.5, 6.4), (.75, 6.4), (.75, 4.55), (4.2 if Z > 0 else 8.6, 4.55), (4.6 if Z > 0 else 9.0, 4.1), (4.6 if Z > 0 else 9.0, 0)], 16, "bronze").T(m(0, 0, z, (0, 0, Z)))      # tourillons, rondelles
    for s in (1, -1):
        F = ((0, s, 0), (1, 0, 0)); b = c - 3.9; p = p + blo(coins([(-b, -7.6, 1.6), (b, -7.6, 1.6), (b, 7.6, 1.6), (-b, 7.6, 1.6)], 46), -.4, 1.3, .35, "acier_usine").T(m(0, s * c, ZV, *F))
        for i, (x, z) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): p = p + fente(2.7, .75, "inox", (20, 95, 60, 140)[i], .9, 5).T(m(x * (b - 3.3), s * (c + 1.3), ZV + z * 4.4, *F))
    return p


def arbre(k):
    """arbre d'entree cannele : traversant sur le verin interne, d'un seul cote sur l'externe"""
    m = lambda z, Z=1: MV[k] @ FO.repere((AX[0] * K, AX[1] * K, z * K), (0, 0, Z)); bout = lambda z, Z: rev([(-.6, 0), (-.6, 5.6), (5.2, 5.6), (5.2, 0)], 12, "acier_usine").T(m(z, Z)) + roue(5.9, 7.0, 10, 4.8, 15.0, "acier_usine", .42).T(m(z, Z)); return bout(53.6, 1) + (bout(-30.6, -1) if k == "I" else Piece())


# ================================================================== transmission
CR = "acier_usine"
def _joint(z, sens, boulon=True, n=13):
    """accouplement : manchon cannele perce en croix avec son boulon, soufflet de caoutchouc du cardan, collier ; z = debut du manchon, sens = vers le tube"""
    S = np.diag([1, 1, sens, 1.0]); S[2, 3] = z * K; p = rev([(0, 0), (0, 9.8), (.8, 10.6), (23, 10.6), (23, 0)], n, CR).T(S)
    p = p + rev([(20, 0), (20, 12.4), (25.5, 17.4), (29.5, 15.2), (33, 16.6), (36.5, 14.2), (40, 14.6), (43.5, 12.0), (50, 11.6), (50, 0)], n, "joint_caoutchouc").T(S)
    if boulon: p = p + (hexa(8.0, 4.2, 0, "cadmium_jaune", 0).T(FO.repere((0, 10.0 * K, 0), (0, 1, 0))) + hexa(8.0, 3.4, 2.2, "cadmium_jaune", 0).T(FO.repere((0, -10.0 * K, 0), (0, -1, 0)))).T(tra(0, 0, (z + sens * 10) * K))
    return p


B_DEB = [0, 38.8, 24, 24, 24]; B_FIN = [150, 24, 24, 24, 38.8]                       # debut et fin des manchons depuis les points nominaux (mm)
def bielle(i):
    """tube d'aluminium, un joint a soufflet a chaque bout, bouts d'arbre des paliers"""
    a, b = map(np.array, G.BIELLES[i]); l = float(np.linalg.norm(b - a)) * 25.4; M = FO.repere(tuple(a), tuple(b - a), (0, 1, 0)); r = G.R_BIELLE * 25.4; z0, z1 = B_DEB[i], l - B_FIN[i]
    p = _joint(z0, 1) + _joint(z1, -1) + rev([(z0 + 46, 0), (z0 + 46, r), (z1 - 46, r), (z1 - 46, 0)], 18, "bielle_alu")
    for z, s, ok in ((z0, 1, i in (2, 3, 4)), (z1, -1, i in (1, 2, 3))):
        if ok: p = p + rev([(-8.5, 0), (-8.5, 5.6), (1.0, 5.6), (1.0, 0)], 12, CR).T(_z(z, s))
    return p.T(M)


def _z(z, s): S = np.diag([1, 1, s, 1.0]); S[2, 3] = z * K; return S


def _axe(j):
    """repere d'un palier : Z le long de la bielle, X vers l'arriere, Y vers le haut"""
    a, b = G.BIELLES[j + 1 if j < 3 else 4]; x = G.FERRURES_LOGEMENT[j]; P = G.ligne_bielles(x); return FO.repere(tuple(P), tuple(np.array(b) - a), (0, 0, -1.0))


def palier(j):
    """palier AVIAC : corps noir a deux bossages, bride en deux coquilles a filet clair, chapeaux, deux vis six pans"""
    M = _axe(j); C = FO.enveloppe([(0, 0, 20), (-13.5, 15.5, 7.6), (13.5, 15.5, 7.6)], 22); B = FO.enveloppe([(0, 0, 22.4), (-14.5, 17, 8.8), (14.5, 17, 8.8)], 22)
    p = blo(C, -14, 7.6, 1.0, NOIR, bas=1.0) + blo(B, 7.2, 11.4, .4, NOIR, bas=.7) + ext(FO.rentre(C, -1.8), 11.2, 12.0, fin="caoutchouc_noir") + blo(B, 11.8, 16.0, .7, NOIR, bas=.4) + rev([(-16.6, 0), (-16.6, 13.6), (-15.8, 14.8), (-13.6, 14.8), (-13.6, 0)], 18, NOIR) + rev([(15.6, 0), (15.6, 14.6), (19.6, 14.6), (19.6, 0)], 18, NOIR)
    for s in (-1, 1): p = p + hexa(8.0, 4.0, 0, "cadmium_jaune", 5.4).T(FO.repere((s * 13.5 * K, 15.5 * K, -13.8 * K), (0, 0, -1)))
    return p.T(M)


def ferrure(j):
    """petite nervure blanche visible dans l'encoche du panneau : ame percee, corniere du bord arriere a deux vis six pans, pied sur le longeron, plaque du palier"""
    x = G.FERRURES_LOGEMENT[j]; M = _axe(j); N = np.linalg.inv(M); P = G.ligne_bielles(x); e = float(G.y_haut(x, P[2]) - G.y_bas(x, P[2])); f = e / 6.8; av = -(float(G.LONGERON_AR(x)) - P[2]) * 25.4 + .6; hb = lambda X: (float(G.y_haut(x, P[2] - X * K)) - .22 * e - P[1]) * 25.4 - 4; ar = 34 * f + 2
    C = [(av, -46 * f), (av + 26, -46 * f), (ar - 4, -26 * f), (ar, -20 * f), (ar, hb(ar)), (av, hb(av))]; F = coins([(av + 14, -30 * f, 9), (-26, -30 * f, 9), (-26, hb(-26) - 13, 9), (av + 14, hb(av) - 13, 9)], 46) if j < 3 else coins([(av + 14, -28 * f, 9), (ar - 15, -16 * f, 9), (ar - 15, hb(ar) - 13, 9), (av + 14, hb(av) - 13, 9)], 30)
    p = plaque(coins([(*c, 6) for c in C], 30), 16.3, 18.4, [(F, None)] + ([(rond(0, 0, 16.4, 16), None), (rond(6, 30 * f + 2, 5.0, 8), None)] if j < 3 else []), fin="aile_int_blanc", ch=.4)
    y0, y1 = -19 * f, hb(ar) - 1; p = p + blo(coins([(18.2, y0, 0), (35, y0, 5), (35, y1, 5), (18.2, y1, 0)], 30), ar - 2.0, ar, .4, "aile_int_blanc", bas=.4).T(_yz())
    for y in (y1 - 10, y1 - 10 - 34 * f): p = p + hexa(9.5, 4.6, 0, "visserie", 0).T(FO.repere((ar * K, y * K, 27.5 * K), (1, 0, 0)))
    z0, z1 = -44 * f, hb(av) - 2; p = p + blo([(18.2, z0), (36, z0), (36, z1), (18.2, z1)], av - .3, av + 2.0, .4, "aile_int_blanc").T(_yz())
    for y in (z0 + 14, z1 - 14): p = p + hexa(9.5, 4.6, 0, "visserie", 0).T(FO.repere(((av + 2) * K, y * K, 27.5 * K), (1, 0, 0)))
    return p.T(M)


def _yz(): return np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])      # contour (z, y) extrude le long de X (retourne les faces : determinant negatif)


def sortie():
    """boitier rond a bride sur la paroi du fuselage, d'ou sort la commande"""
    a, b = map(np.array, G.BIELLES[0]); M = FO.repere(tuple(G.SORTIE_FUSELAGE), tuple(b - a), (0, 1, 0)); p = rev([(-14, 0), (-14, 17), (-12.5, 19), (4, 19), (4, 24.5), (14.5, 24.5), (17.5, 21.5), (20, 13.6), (26, 12.6), (27, 11.6), (27, 0)], 26, NOIR)
    for q in range(0, 360, 60): p = p + hexa(5.5, 2.4, 0, "visserie", 0).T(FO.repere((21.3 * math.cos(q * RAD) * K, 21.3 * math.sin(q * RAD) * K, 14.0 * K), (0, 0, 1)))
    return p.T(M)


def accouplement():
    """court bout d'arbre cannele entre la sortie du fuselage et le verin interne"""
    a, b = map(np.array, G.BIELLES[0]); M = FO.repere(tuple(b), tuple(b - a), (0, 1, 0)); return (rev([(-59, 0), (-59, 6.6), (-54, 6.6), (-54, 0)], 14, CR) + rev([(-55.5, 0), (-55.5, 9.6), (-54.6, 10.4), (-36, 10.4), (-35.2, 9.6), (-35.2, 0)], 16, CR) + hexa(8.0, 4.0, 0, "cadmium_jaune").T(FO.repere((0, 9.8 * K, -44 * K), (0, 1, 0))) + hexa(8.0, 3.2, 2.0, "cadmium_jaune").T(FO.repere((0, -9.8 * K, -44 * K), (0, -1, 0)))).T(M)


def moteur():
    """moteur AVIAC 6157-1 sous le plancher (figure 7.2.4) : carter, moteur cylindrique, boite des contacts, deux sorties, pattes, connecteur"""
    x, y, a = G.MOTEUR_VOLET; b = lambda X, Y, Z, fin, c=.06: boite((x + X[0], x + X[1]), (y + Y[0], y + Y[1]), (a + Z[0], a + Z[1]), fin, c); p = b((-1.9, 1.9), (-1.7, 1.9), (-1.6, 1.6), "gris_boitier") + b((-1.7, 1.7), (-1.5, 1.2), (-4.4, -1.55), "gris_boitier") + b((-1.2, 1.2), (-1.6, .5), (1.55, 3.2), NOIR) + b((-2.0, 2.0), (1.85, 2.0), (-1.7, 1.7), "gris_boitier", .03)
    p = p + rev([(0, 0), (0, 29), (2, 31), (86, 31), (90, 28), (104, 26), (106, 24), (106, 0)], 24, NOIR).T(FO.repere((x, y + .9, a + 1.5), (0, 0, 1)))
    for s in (-1, 1): p = p + rev([(0, 0), (0, 19), (4, 19), (4, 9), (42, 9), (42, 0)], 18, CR).T(FO.repere((x + s * 1.85, y, a), (s, 0, 0))) + b((s * 1.5 - .5, s * 1.5 + .5), (-1.95, -1.65), (-2.2, -1.2), "gris_boitier", .03) + hexa(11, 6, 0, "visserie", 8).T(FO.repere((x + s * 1.5, y - 1.66, a - 1.4), (0, 1, 0)))
    return p + rev([(0, 0), (0, 10), (14, 10), (14, 12), (26, 12), (26, 0)], 14, "anodise_noir").T(FO.repere((x + 1.15, y - .5, a + 2.4), (1, 0, 0)))


# ================================================================== attaches des rails et chape centrale
def _plans(k):
    o = np.array(G.RAILS[k].pt(0, 0, 0)); return o, *[np.array(G.RAILS[k].pt(*e)) - o for e in np.eye(3)]


def h_peau(k, s, t, face="b"):
    """hauteur h (mm) de la peau exterieure au point (s, t) du repere du rail"""
    o, es, eh, et = _plans(k); s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float)); h = np.full(s.shape, 300.0); f = G.y_haut if face == "h" else G.y_bas
    for _ in range(14): P = o + s[..., None] * es + h[..., None] * eh + t[..., None] * et; h = h + (np.asarray(f(P[..., 0].ravel(), P[..., 2].ravel())).reshape(s.shape) - P[..., 1]) / G.H_VOLET[1] * 25.4
    return h


S_LONG = dict(I=-333.1, C=-285.4, E=-232.8)                                          # face arriere du longeron dans le repere de chaque rail
def chapes():
    """ferrures en U boulonnees sur le longeron, axe, ecrou : deux par rail lateral"""
    p = Piece(); L = [("I", (-309, 552), FO.enveloppe([(-309, 552, 10.5), (-331, 557, 2), (-331, 541, 2)], 16)), ("I", (-296, 399), FO.enveloppe([(-296, 399, 11.5), (-331, 414, 2), (-331, 384, 2)], 16)),
                     ("E", (-209, 336), FO.enveloppe([(-209, 336, 10.5), (-231, 349, 2), (-231, 324, 2)], 16)), ("E", (-208, 216), [(-232.8, 247), (-224.0, 243.4), (-218.2, 214.5), (-214, 207.6), (-206, 206.0), (-199.6, 211), (-198.6, 219), (-212, 262), (-232.8, 276)])]
    for k, (s, h), C in L:
        x0 = S_LONG[k]; M = MR[k]
        for a in (-1, 1): p = p + blo([(max(q[0], x0 + .3), q[1]) for q in C], min(a * 7.8, a * 11.6), max(a * 7.8, a * 11.6), .5, "aile_int_blanc", bas=.5).T(M)
        y = [q[1] for q in C if q[0] < x0 + 6]; y0, y1 = min(y), max(y); p = p + blo(coins([(-22, y0, 4), (22, y0, 4), (22, y1, 4), (-22, y1, 4)], 46), x0 + .3, x0 + 4.6, .6, "aile_int_blanc").T(M @ FO.repere((0, 0, 0), (1, 0, 0), (0, 0, 1)) @ np.diag([1, -1, 1, 1.0]))
        for t in (-17, 17): p = p + hexa(8.0, 3.6, 1.8, "cadmium_jaune").T(M @ FO.repere(((x0 + 4.5) * K, (y0 + y1) / 2 * K, t * K), (1, 0, 0)))
        p = p + hexa(12.0, 5.0, 0, "cadmium_jaune").T(loc(k, s, h, 11.5)) + crenele(11.0, 5.4, 4.0, "acier_usine", False).T(loc(k, s, h, -11.5, (0, 0, -1)))
    return p


def chape_c():
    """chape du galet central : semelle boulonnee sous le volet, deux joues triangulaires dissymetriques, axe a ecrou crenele"""
    s0, s1 = G.RAIL_CENTRAL["chape"]["s"]; g = V.GAL["C"][0]; l = 44.0; h = h_peau("C", np.array([s0, s1, (s0 + s1) / 2, (s0 + s1) / 2]), np.array([0, 0, -l, l])); a, b = (h[1] - h[0]) / (s1 - s0), (h[3] - h[2]) / (2 * l); n = norme_((-a, 1, -b)); m = (s0 + s1) / 2; M = loc("C", m, h.mean() - .4, 0, n, (0, 0, 1))      # Z hors du volet vers le haut, X vers le bout d'aile, Y vers l'avant ou l'arriere
    if (np.linalg.inv(MR["C"]) @ M)[0, 1] < 0: M = M @ np.diag([-1, -1, 1, 1.0])
    w = (s1 - s0) / 2; C = coins([(-l, -w, 15), (-17, -w + 6, 14), (17, -w + 6, 14), (l, -w, 15), (l, w, 15), (17, w - 6, 14), (-17, w - 6, 14), (-l, w, 15)], 30); H4 = [(x, y) for x in (-31, 31) for y in (-w + 13, w - 13)]; p = plaque(C, -5.0, 0, [(rond(x, y, 3.2, 10), "bronze") for x, y in H4], ch=.8).T(M)
    for x, y in H4: p = p + rev([(0, 3.1), (0, 7.4), (.9, 7.4), (.9, 3.1)], 14, "bronze", ferme=True).T(M @ FO.repere((x * K, y * K, -4.7 * K), (0, 0, -1))) + hexa(7.5, 3.4, 1.6, "cadmium_jaune").T(M @ FO.repere((x * K, y * K, -5.4 * K), (0, 0, -1)))
    hs = h_peau("C", np.array([-46.0, 30.0]), 0.0) - 4.2; J = FO.enveloppe([(-44, hs[0] - 1.2, 1.2), (30, hs[1] - 1.2, 1.2), (g[0], g[1], 12.0)], 24)
    for a in (-1, 1): p = p + blo(J, min(a * 10.5, a * 15.5), max(a * 10.5, a * 15.5), .8, bas=.8).T(MR["C"]) + ext([(-40, hs[0] + .5), (-40, hs[0] - 7), (26, hs[1] - 7), (26, hs[1] + .5)], min(a * 15.3, a * 16.4), max(a * 15.3, a * 16.4)).T(MR["C"])
    return p + rev([(-19, 0), (-19, 5.6), (-18.4, 6.2), (-15.6, 6.2), (-15.6, 5.0), (15.6, 5.0), (15.6, 0)], 16, "acier_usine").T(loc("C", *g)) + crenele(13.0, 6.0, 4.2, "acier_usine").T(loc("C", *g, 15.4, (0, 0, 1), (.6, .8, 0)))


def norme_(v): v = np.array(v, float); return tuple(v / np.linalg.norm(v))


def attaches_c():
    """boulon du bossage, pied avant, pastille de levage octogonale, cornieres du carenage, lanieres de masse"""
    p = Piece(); s, h = -118, 279
    for z in (1, -1): p = p + rev([(-.5, 0), (-.5, 12), (1.6, 12), (1.6, 0)], 18, "acier_nu").T(loc("C", s, h, z * 5.9, (0, 0, z))) + hexa(13.0, 5.4 if z > 0 else 6.5, 0 if z > 0 else 2.5, "cadmium_jaune").T(loc("C", s, h, z * 7.4, (0, 0, z)))
    for s0, s1 in ((-137, -106), (-247, -205)):
        hh = h_peau("C", np.array([s0, s1]), 0.0); p = p + blo(coins([(s0, -19, 5), (s1, -19, 5), (s1, 19, 5), (s0, 19, 5)], 46), 0, max(1.5, float(hh.min()) - 294.2 - .5), .4, "train_blanc").T(MR["C"] @ FO.repere((0, 294.0 * K, 0), (0, 1, 0), (1, 0, 0)))
        for t in (-13, 13): p = p + hexa(8.0, 3.8, 1.6, "cadmium_jaune").T(loc("C", (s0 + s1) / 2, 294.2, t, (0, -1, 0)))
    P = G.RAIL_CENTRAL["pastille"]; hp = lambda s: float(h_peau("C", s, 0.0)); sp = -300.0
    for _ in range(6): sp += (float(G.RAIL_C.pt(sp, hp(sp), 0)[2]) - P["a"]) * 25.4
    a = (hp(sp + 20) - hp(sp - 20)) / 40; bt = float(h_peau("C", sp, 20.0) - h_peau("C", sp, -20.0)) / 40; M = loc("C", sp, hp(sp) - .4, 0, norme_((a, -1, bt)), (1, a, 0)); R = 24.0
    p = p + blo([polaire(R / math.cos(math.pi / 8), 22.5 + 45 * i) for i in range(8)], 0, 4.0, .8, "primaire_vert").T(M) + rev([(3.6, 0), (3.6, 9.5), (5.4, 9), (8.0, 7.5), (8.0, 0)], 16, "primaire_vert").T(M)
    for i in range(6): p = p + fente(3.2, .7, "cadmium_jaune", 30 * i, 1.0, 4).T(M @ FO.repere((17 * math.cos((60 * i + 30) * RAD) * K, 17 * math.sin((60 * i + 30) * RAD) * K, 4.0 * K), (0, 0, 1)))
    for t in (-30, 30):      # cornieres
        hh = h_peau("C", np.array([-238.0, -108.0]), t) - .5; C = [(-238, hh[0]), (-238, hh[0] - 16), (-222, hh[0] - 24), (-120, hh[1] - 34), (-108, hh[1] - 24), (-108, hh[1])]; p = p + plaque(coins([(*q, 4) for q in C], 46), t - .8, t + .8, [(rond(q, float(h_peau("C", q, t)) - 12, 4.6, 12), None) for q in (-226, -121)], fin="composite_blanc", ch=.3).T(MR["C"])
    return p


def lanieres():
    """petite laniere metallique a vis cruciforme et rondelle de caoutchouc, sur une bande de primaire, sous la peau fixe pres des rails I et C"""
    p = Piece()
    for k, t, s0, s1 in (("I", -48.0, -214.0, -150.0), ("C", -64.0, -190.0, -128.0)):
        h = h_peau(k, np.array([s0, s1]), t); a = (h[1] - h[0]) / (s1 - s0); M = loc(k, (s0 + s1) / 2, h.mean() - .3, t, norme_((a, -1, 0)), (1, a, 0)); l = (s1 - s0) / 2
        p = p + blo(coins([(-l, -7.5, 2), (l, -7.5, 2), (l, 7.5, 2), (-l, 7.5, 2)], 46), 0, .7, .2, "primaire_jaune").T(M) + blo(coins([(-l + 14, -5.6, 1), (l - 2, -6.6, 6), (l - 2, 6.6, 6), (-l + 14, 5.6, 1)], 46), .9, 2.1, .3, "train_blanc").T(M) + rev([(1.8, 0), (1.8, 7.0), (2.6, 7.4), (4.0, 6.6), (4.0, 0)], 16, "caoutchouc_noir").T(M @ tra((l - 10) * K, 0, 0)) + croix(4.0, 5.0, 2.0, "visserie", 25, 12, 1.1).T(M @ tra((l - 10) * K, 0, 0)) + fente(3.6, 1.8, "visserie", 60).T(M @ tra((-l + 6) * K, 0, .7 * K))
    return p


def palier_e():
    """bague du roulement interieur de l'aileron dans le rail externe, et sa plaquette a trois vis six pans, face vers l'aileron"""
    s, h = G.RAIL_EXTERNE["palier_aileron"]; m = lambda t, z=1: loc("E", s, h, t, (0, 0, z))
    p = rev([(-7.4, 5.6), (-7.4, 7.2), (-6.4, 9.0), (-6.6, 11.8), (-7.2, 12.2), (-7.2, 14.1), (7.6, 14.1), (7.6, 5.6)], 24, "acier_usine", ferme=True).T(m(0)); C = FO.enveloppe([(15.5 * math.cos(q * RAD), 15.5 * math.sin(q * RAD), 7.0) for q in (90, 210, 330)], 20); p = p + plaque(C, 7.1, 9.6, [(rond(0, 0, 9.6, 18), None)], fin="acier_nu", ch=.5).T(m(0))
    for q in (90, 210, 330): p = p + hexa(7.0, 3.0, 0, "primaire_jaune", 4.6).T(loc("E", s + 15.5 * math.cos(q * RAD), h + 15.5 * math.sin(q * RAD), 9.5))
    return p


# ================================================================== carenages : coques de 2,5 mm ; quille et flancs des cotes communes, section relevee sur les vraies pieces
QUILLES = dict(                                                                      # quille mobile abaissee de 5 mm au plus sous le bout des rails C et E (tolerance des cotes : 12 mm)
    I=G.CARENAGES["I"]["mobile"], C=[(0, 211), (70, 209.5), (140, 208.8), (220, 216), (317, 232), (363, 316)], E=[(0, 151), (70, 148.2), (132, 146.6), (200, 150), (262, 157), (308, 236)])
SECTION = dict(                                                                      # demi-largeurs (-1 : cote fuselage, 1 : cote bout d'aile) et profondeur, de la base a la quille
    C=[(-1, 0), (-.945, .06), (-.86, .2), (-.775, .42), (-.70, .62), (-.56, .81), (-.32, .95), (0, 1.0), (.32, .95), (.56, .81), (.70, .62), (.775, .42), (.86, .2), (.945, .06), (1, 0)],
    I=[(-1, 0), (-.93, .06), (-.80, .2), (-.67, .42), (-.54, .64), (-.36, .83), (-.10, .96), (.18, 1.0), (.50, .965), (.74, .86), (.88, .68), (.935, .45), (.955, .2), (.97, .06), (1, 0)],
    E=[(-1, 0), (-.94, .07), (-.86, .22), (-.76, .42), (-.62, .60), (-.38, .77), (-.02, .90), (.34, .985), (.58, 1.0), (.80, .955), (.93, .84), (.985, .66), (1.0, .42), (1.0, .2), (1.0, 0)])
JOINT = dict(fixe=-10.0, mobile=0.0)                                                 # joint droit de 10 mm entre les deux moities


def _lin(P, s):
    """ligne douce par les points (s, h) : interpolation cubique monotone par morceaux"""
    P = np.array(P, float); x, y = P[:, 0], P[:, 1]; d = np.diff(y) / np.diff(x); m = np.r_[d[0], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(d[1:] + d[:-1] == 0, 1, d[1:] + d[:-1]), 0), d[-1]]; s = np.asarray(s, float); i = np.clip(np.searchsorted(x, s) - 1, 0, len(x) - 2); l = x[i + 1] - x[i]; u = (s - x[i]) / l
    return (1 + 2 * u) * (1 - u) ** 2 * y[i] + u * (1 - u) ** 2 * l * m[i] + u * u * (3 - 2 * u) * y[i + 1] + u * u * (u - 1) * l * m[i + 1]


def s_bf(k):
    """abscisse s du bord de fuite du volet dans le plan du rail"""
    s, x = 300.0, G.RAILS[k].x
    for _ in range(12): q = G.RAILS[k].pt(s, float(h_peau(k, s, 0.0)), 0); s += (float(q[2]) - float(G.a_bf(float(q[0])))) * 25.4
    return s


def coque(k, moitie):
    """points (stations, section, 3) de la face exterieure, en mm dans le repere du rail"""
    D = G.CARENAGES[k]; t0, t1 = D["t"]; S = np.array(SECTION[k]); a, b = S.T; tm, w = (t0 + t1) / 2, (t1 - t0) / 2
    if moitie == "fixe":
        Q = D["fixe"]; s0, s1 = Q[0][0], JOINT["fixe"]; u = np.array([0, .012, .04, .09, .16, .26, .38, .52, .68, .84, 1.0]); s = np.repeat((s0 + (s1 - s0) * u)[:, None], len(a), 1); f = u ** .34; bout = dict(I=20.0, C=3.0, E=8.0)[k]; g = np.minimum(1, f * dict(I=1.3, C=1.0, E=1.7)[k])
        tl, tr = bout + (t0 - bout) * f, bout + (t1 - bout) * g; t = tl[:, None] + (tr - tl)[:, None] * (a[None] + 1) / 2
        q = _lin([(s0, 0.0)] + [(x, float(h_peau(k, x, tm)) - y) for x, y in Q[1:]] + [(s1 + 1, float(h_peau(k, s1, tm)) - Q[-1][1])], s[:, 0])[:, None]
    else:
        Q = QUILLES[k]; (se, he), (sh_, hh) = Q[-2], Q[-1]; u = np.array([0, .10, .22, .35, .48, .61, .74, .87, 1.0]); fin_ = se + (1 - b) * (sh_ - se); s = JOINT["mobile"] + (fin_[None] - JOINT["mobile"]) * u[:, None]; f = 1 - .16 * np.clip((s - 60) / (sh_ - 60), 0, 1) ** 1.3; t = tm + w * f * a[None]
        if k == "E": t = np.where(a[None] >= .98, t1, np.minimum(t + (1 - f) * w, t1))
        q = None
    hb = h_peau(k, s, t)
    if moitie == "mobile":
        te = s_bf(k); g = np.clip((s - te + 10) / (sh_ - te + 10), 0, 1); hb = np.where(s > te - 10, float(h_peau(k, te - 10, tm)) * (1 - g) + hh * g, hb); kq = _lin(list(Q[:-1]) + [(sh_, he + (he - Q[-3][1]) / (se - Q[-3][0]) * (sh_ - se))], s); h = hb - .4 - b[None] * (hb - kq)
    else: h = hb - .4 - b[None] * q * np.ones_like(s)
    return np.stack([s, h, t], -1)


def carenage(k, moitie, ep=2.5):
    """coque fermee : face exterieure peinte, face interieure stratifiee, tranches ; petite levre evasee a la base"""
    P = coque(k, moitie); n, m = P.shape[:2]; du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N = N * (1 if N[n // 2, m // 2, 1] < 0 else -1)      # vers l'exterieur (vers le bas a la quille)
    if moitie == "fixe": N[0] = N[1]
    J = P - N * ep; J[:, 0, 1] = P[:, 0, 1]; J[:, -1, 1] = P[:, -1, 1]
    if moitie == "fixe": J[0] = P[0]; J[0, :, 0] += 3.0; P[0, :, 1] -= 1.2; J[1:, :, 0] = np.maximum(J[1:, :, 0], P[0, 0, 0] + 4.0)
    J[..., 1] = np.minimum(J[..., 1], np.maximum(P[:, :1, 1], P[:, -1:, 1]) - .02)
    for j, sgn in ((0, -1), (m - 1, 1)):      # levre
        if k == "E" and j: continue
        P[:, j, 2] += sgn * 3.0
    V_ = [tuple(q * K) for q in np.concatenate([P.reshape(-1, 3), J.reshape(-1, 3)])]; F, U, X = [], [], []; I = lambda i, j, c: c * n * m + i * m + j; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[-1 if moitie == "fixe" else 0], axis=0), axis=1))] * K; EXT, INT = "fuselage_ext", "composite_int"
    for i in range(n - 1):
        for j in range(m - 1):
            for c in (0, 1): q = [I(i, j, c), I(i, j + 1, c), I(i + 1, j + 1, c), I(i + 1, j, c)]; uv = [(P[a, b, 0] * K + 60 * c, lv[b]) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; F.append(q if c == 0 else q[::-1]); U.append(uv if c == 0 else uv[::-1]); X.append(EXT if c == 0 else INT)
    def bord(L, fin, dec):
        a = 0.0
        for p, q in zip(L[:-1], L[1:]): l = float(np.linalg.norm(P[p] - P[q])) * K; F.append([I(*p, 0), I(*p, 1), I(*q, 1), I(*q, 0)]); U.append([(dec + a, 0), (dec + a, .1), (dec + a + l, .1), (dec + a + l, 0)]); X.append(fin); a += l
    bord([(i, 0) for i in range(n)], EXT, 200); bord([(i, m - 1) for i in range(n)][::-1], EXT, 230); bord([(n - 1, j) for j in range(m)], EXT, 260); bord([(0, j) for j in range(m)][::-1], EXT, 290); q = Piece()
    for fin in (EXT, INT):
        z = [i for i, x in enumerate(X) if x == fin]; q = q + Piece().ajoute(V_ if fin == EXT else V_, [F[i] for i in z], [U[i] for i in z], fin)
    p = q.T(MR[k]); nn = lambda i, j: N[i, j]
    if moitie == "fixe":      # bourrelet noir colle sur la tranche du joint
        L = J[-1] * .35 + P[-1] * .65; L[:, 0] += 2.6; p = p + FO.balaye([tuple(v * K) for v in L], 2.7 * K, 6, "joint_noir", True).T(MR[k])
    VIS = dict(fixe=dict(I=(-171.1, -174.9), C=(-167.0, -171.2), E=(-161.4, -166.6)), mobile=dict(I=(-183.0, -189.2), C=(-176.9, -180.6, -187.3), E=(-174.9, -177.6)))[moitie][k]
    for a in VIS:
        for cote in (0, 1):
            sv = 0.0
            for _ in range(8): sv += (float(G.RAILS[k].pt(sv, 300 if k != "E" else 230, 0)[2]) - a) * 25.4
            X_, Y_ = _surface(P, N, sv, 10.5, cote); plat = k == "E" and cote; p = p + croix(4.4, .25, 2.2, "vis_peinte" if not plat else "vis_noire", 30 * a % 90, 12, 1.2).T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))
    if moitie == "fixe": X_, Y_ = _surface(P, N, -51.0, None, 0); p = p + rev([(-.6, 0), (-.6, 2.5), (.06, 2.5), (.06, 0)], 10, "fond_vis").T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))      # drain
    return p


def _surface(P, N, s, prof, cote):
    """point et normale de la coque a l'abscisse s, a la profondeur prof (mm) sous la base du cote donne (None : quille)"""
    j = P.shape[1] // 2; i = int(np.clip(np.searchsorted(P[:, j, 0], s) - 1, 0, len(P) - 2)); u = float(np.clip((s - P[i, j, 0]) / (P[i + 1, j, 0] - P[i, j, 0]), 0, 1)); L, M = P[i] * (1 - u) + P[i + 1] * u, N[i] * (1 - u) + N[i + 1] * u
    if prof is None: j = int(np.argmin(L[:, 1])); return L[j], M[j] / np.linalg.norm(M[j])
    o = range(len(L)) if cote == 0 else range(len(L) - 1, -1, -1); o = list(o); h0 = L[o[0], 1]
    for a, b in zip(o[:-1], o[1:]):
        if h0 - L[b, 1] >= prof: w = (prof - (h0 - L[a, 1])) / (L[a, 1] - L[b, 1]); v = M[a] * (1 - w) + M[b] * w; return L[a] * (1 - w) + L[b] * w, v / np.linalg.norm(v)
    return L[o[2]], M[o[2]]


# ================================================================== liste
def pieces():
    L = []; add = lambda p, nom, os_, libelle, ref, ecl=(0, 0, 0), **o: L.append(dict(p=p, nom="MVOLET_" + nom, **({"ouvert": 1} if "ouvert" in p else {}), os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas=o.pop("atlas", "X"), **o))
    add(pond(rail_i(), "MVOLET_RAIL_I"), "RAIL_I", "AILE", "Rail intérieur du volet, plaque usinée à glissière en arc de cercle", "[D] fig. 7.2.5 C, [C] N101NX", (0, -10, 0))
    add(pond(rail_e(), "MVOLET_RAIL_E"), "RAIL_E", "AILE", "Rail extérieur du volet, plaque usinée à glissière en arc de cercle", "[C] pièce T700A5755054001", (0, -10, 0))
    add(pond(rail_c(), "MVOLET_RAIL_C"), "RAIL_C", "AILE", "Rail central du volet, pendu sous l'aile", "[C] N101NX, [E] rayon 266", (0, -10, 0))
    add(chariot("I", 3000), "CHARIOT_I", "VOLET", "Chariot intérieur du volet, plaque à nervures", "[C] pièce T700A5755097001", (0, -10, -8)); add(leger(_axes("I"), "MVOLET_AXES_I"), "AXES_I", "VOLET", "Axes de galets, bloc d'écrou et boulons du chariot intérieur", "[C]", (0, -10, -8))
    add(chariot("E", 2600), "CHARIOT_E", "VOLET", "Chariot extérieur du volet, plaque à nervures", "[C] pièce T700A5755098001", (0, -10, -8)); add(leger(_axes("E"), "MVOLET_AXES_E"), "AXES_E", "VOLET", "Axes de galets, bloc d'écrou et boulons du chariot extérieur", "[C]", (0, -10, -8))
    for k in ("I1", "I2", "E1", "E2", "C"): add(pond(galet(k), "MVOLET_GALET_" + k), "GALET_" + k, "GALET_" + k, "Galet du chariot, roule dans la glissière du rail", "[C] Ø 25, [E] joues de 42", (0, -10, -4))
    add(leger(palier_e(), "MVOLET_PALIER_AILERON"), "PALIER_AILERON", "AILE", "Roulement intérieur de l'aileron dans le rail extérieur, plaquette à trois vis", "[M] bague 30/19/9,5 mm, vis sur un rayon de 31 mm [E]", (6, -10, 0))
    add(leger(chapes(), "MVOLET_CHAPES"), "CHAPES", "AILE", "Ferrures en U des rails sur le longeron arrière", "[O] fig. 7.2.5, [E] formes", (0, -4, 4)); add(leger(chape_c(), "MVOLET_CHAPE_C"), "CHAPE_C", "VOLET", "Chape centrale du volet et axe de son galet", "[C] pièce 2148592 : semelle 95 x 88, joues de 5 mm", (0, -6, -4))
    add(leger(attaches_c(), "MVOLET_ATTACHES_C"), "ATTACHES_C", "AILE", "Attaches du rail central, pastille de levage et cornières du carénage", "[C] photos 2066681 et 2066684, [E] pied", (0, -5, 2)); add(leger(lanieres(), "MVOLET_LANIERES"), "LANIERES", "AILE", "Lanières métalliques et rondelles de caoutchouc sous la peau fixe", "[C] photo 2066684", (0, -3, 0), niv=1)
    # ---- verins et transmission
    for k, n in (("I", "intérieur"), ("E", "extérieur")):
        e = (0, -14, 6) if k == "I" else (0, -14, 6); g = "VERIN_VOLET_" + k; add(_corps(k, 1500), "CORPS_" + k, g, "Vérin %s du volet : réducteur à vis" % n, "[C] pièce 2-5297, [O] fig. 7.2.5", e); add(leger(_habille(k), "MVOLET_VERIN_" + k), "VERIN_" + k, g, "Vérin %s du volet : tube, brides, boîte du capteur, connecteur" % n, "[C] pièce 2-5297", e)
        add(leger(support(k), "MVOLET_SUPPORT_" + k), "SUPPORT_" + k, "AILE", "Attache du vérin %s sur le rail" % n, "[C] pièce 2148617" if k == "I" else "[E] étrier, quatre trous [C]", (0, -10, 4)); add(pond(vis(k), "MVOLET_VIS_" + k, 50), "VIS_" + k, "VIS_" + k, "Vis du vérin %s, filet réel" % n, "[M] diamètre et longueur, [E] pas", (0, -14, 2), densite=.6)
        add(leger(ecrou(k), "MVOLET_ECROU_" + k), "ECROU_" + k, "ECROU_" + k, "Écrou à tourillons du vérin %s" % n, "[C] pièce 2-5297", (0, -14, -2)); add(leger(arbre(k), "MVOLET_ARBRE_" + k), "ARBRE_" + k, "ARBRE_" + k, "Arbre d'entrée cannelé du vérin %s" % n, "[C]", (0, -14, 6))
    for i in range(1, 5): add(leger(bielle(i), "MVOLET_BIELLE_%d" % i), "BIELLE_%d" % i, "BIELLE_%d" % i, "Tube de transmission tournant, avec ses joints à soufflet", "[D] fig. 7.2.4, longueurs officielles", (0, -6, 2), densite=.35)
    for j in range(3): add(leger(palier(j), "MVOLET_PALIER_%d" % (j + 1)), "PALIER_%d" % (j + 1), "AILE", "Palier AVIAC de la transmission des volets", "[C] pièce Z00.N7680235591", (0, -8, 2))
    add(leger(somme([ferrure(j) for j in range(4)]), "MVOLET_FERRURES"), "FERRURES", "AILE", "Nervures blanches des paliers, dans les encoches du logement", "[D] fig. 7.2.5 D, [C] N101NX, [E] ame", (0, -4, 2))
    add(leger(sortie(), "MVOLET_SORTIE"), "SORTIE", "AILE", "Sortie de la commande des volets sur la paroi du fuselage", "[O] fig. 7.2.5 C", (0, -8, 2)); add(leger(accouplement(), "MVOLET_ACCOUPLEMENT"), "ACCOUPLEMENT", "BIELLE_0", "Accouplement entre le fuselage et le vérin intérieur", "[O]", (0, -8, 2))
    add(leger(bielle(0), "MVOLET_FUSELAGE_BIELLE"), "FUSELAGE_BIELLE", "BIELLE_0", "Première bielle, dans le fuselage", "[D]", (0, -8, 2), densite=.25); add(leger(moteur(), "MVOLET_MOTEUR"), "MOTEUR", "AILE", "Moteur électrique des volets, sous le plancher de cabine", "[D] fig. 7.2.4, [E] cotes", (0, -8, 0), densite=.25, cote="g")
    # ---- carenages
    for k, n in (("I", "intérieur"), ("C", "central"), ("E", "extérieur")):
        add(leger(carenage(k, "fixe"), "MVOLET_CARENAGE_FIXE_" + k, 50), "CARENAGE_FIXE_" + k, "AILE", "Carénage %s de rail de volet, moitié avant fixée sous l'aile" % n, "[M] profils de F-HAHF, N700EL, N883CA, [C] pièces de N101NX", (0, -22, 0), atlas="Y"); add(leger(carenage(k, "mobile"), "MVOLET_CARENAGE_MOBILE_" + k, 50), "CARENAGE_MOBILE_" + k, "VOLET", "Carénage %s de rail de volet, moitié arrière portée par le volet" % n, "[M] profils de F-HAHF, N700EL, N883CA", (0, -22, -10), atlas="Y")
    return L


DECORS = []
