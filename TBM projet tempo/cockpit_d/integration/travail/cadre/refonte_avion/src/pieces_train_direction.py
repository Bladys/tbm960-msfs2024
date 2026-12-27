# -*- coding: utf-8 -*-
"""Module direction du train avant : tete tournante (bague, came, butee), amortisseur de shimmy, arbres canneles, leviers a galet, leviers bas,
bielle de liaison, bielle de direction, levier-relais et son support, tube a ressort.
Repere T de la jambe (X gauche de l'avion, Y le long de la jambe, Z vers l'avant) pour tout ce qui entoure la jambe, repere H pour le relais et le tube a ressort. Pouces.
Formes relevees par homographie sur les pieces reelles T700A3250... photographiees demontees [C] ; positions et mouvements : cotes_train.py (K)."""
import math
import numpy as np
import bpy
from geo import *
from formes import *
import fonte as fd
from fonte import boule, capsule, cylindre, pave, prisme, tourne, plan, boudin, union, moins, inter, gonfle, place, miroir, coule
import atlas as AT
import cotes_train as K

UX, UY, UZ, O = (1.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0), (0.0, 0, 0)
AXEY = repere(O, UY, UX)                          # z local = Y : revolution autour d'une verticale de la jambe
PXZ = repere(O, UY, UZ)                           # contour donne en (Z, X), extrude suivant Y
XA, ZA, (YA0, YA1), RA = K.DIR_ARBRE["x"], K.DIR_ARBRE["z"], K.DIR_ARBRE["y"], K.DIR_ARBRE["r"]
Y_BRIDE = getattr(K, "Y_BRIDE", K.Y_SOMMET)       # face de la bride d'amortisseur du corps


# ================================================================== outils
def vert(x, z, y=0.0, a=0.0):
    """Repere d'une piece de revolution d'axe parallele a la jambe, passant par (x, z)."""
    return tra(x, y, z) @ AXEY @ rot("Z", a)


_six_brut = six_pans


def six_pans(*a, **k):
    """geo.six_pans sans les sommets inutilises de la face d'appui."""
    return propre(_six_brut(*a, **k))


def pas_doux(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def _aretes(f, V, F, pas, tours=2):
    """La grille laisse les sommets de part et d'autre des aretes usinees : chacun est ramene au point le plus proche des plans tangents des faces voisines."""
    n = len(V); k = np.maximum(np.bincount(F.ravel(), minlength=n).astype(float), 1)
    for _ in range(tours):
        C = fd._projette(f, V[F].mean(1), 2, pas); N = fd.gradient(f, C, .003); d = (N * C).sum(1); A = np.zeros((n, 3, 3)); b = np.zeros((n, 3))
        for i in range(3):
            for p in range(3):
                b[:, p] += np.bincount(F[:, i], N[:, p] * d, n)
                for q in range(p, 3):
                    A[:, p, q] += np.bincount(F[:, i], N[:, p] * N[:, q], n)
        A[:, 1, 0], A[:, 2, 0], A[:, 2, 1] = A[:, 0, 1], A[:, 0, 2], A[:, 1, 2]; l = .02 * k; A[:, [0, 1, 2], [0, 1, 2]] += l[:, None]
        D = np.linalg.solve(A, (b + l[:, None] * V)[..., None])[..., 0] - V; m = np.linalg.norm(D, axis=1, keepdims=True); V = V + D * np.minimum(1, .7 * pas / np.maximum(m, 1e-9))
    return V


def _ferme(F):
    """Vrai si chaque arete des triangles F appartient a deux faces exactement."""
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); return bool((np.unique(e, axis=0, return_counts=True)[1] == 2).all())


def moule(f, lo, hi, nom, triangles, fin="train_blanc", pas=.045, zones=(), vif=.035, M=None):
    """fonte.coule avec des aretes nettes ; champ decrit dans T (ou dans le repere de M). Si la grille laisse un trou, elle est decalee et le maillage refait."""
    brute = fd.maille

    def nette(f_, lo_, hi_, pas_=.05):
        for k in range(6):
            V, F = brute(f_, tuple(a - .31 * k * pas_ for a in lo_), hi_, pas_)
            if _ferme(F):
                break
        return _aretes(f_, V, F, pas_), F
    fd.maille = nette
    try:
        return _plats(coule(f, lo, hi, nom, triangles, fin, K.T2H if M is None else M, pas, zones=zones, vif=vif), f, K.T2H if M is None else M)
    finally:
        fd.maille = brute


def _plats(o, f, M):
    """Les triangles poses sur une face usinee gardent une normale unique : l'arrondi de l'arete voisine ne deborde pas sur la face."""
    me = o.data; n = len(me.polygons); W = np.linalg.inv(np.diag([fd.IN] * 3 + [1.0]) @ VERS_BLENDER @ np.asarray(M, float)); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
    F = np.empty(n * 3, np.int32); me.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 3); T = V[F]; C = T.mean(1); Q = np.concatenate([C] + [C + (T[:, i] - C) * k for i in range(3) for k in (.45, .75)]); G = fd.gradient(f, fd._projette(f, Q, 1, .03)).reshape(7, n, 3); m = G[:4].mean(0); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    ec = (G * m[None]).sum(2); plat = (np.sort(ec, 0)[2] > math.cos(math.radians(2.5))) & (ec[0] > math.cos(math.radians(2.5))); N = np.empty(n * 9, np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(n, 3, 3); R = np.linalg.inv(W[:3, :3]); R /= np.linalg.norm(R[:, 0]); N[plat] = (m @ R.T)[plat][:, None]
    me.normals_split_custom_set(N.reshape(-1, 3).tolist()); me.update(); return o


def fusionne(nom, *objs):
    """Un seul objet pour une piece reelle faite d'une forge et de pieces tournees (levier et son roulement) : chaque coque garde ses normales et ses UV."""
    V, F, UV, N, MI, noms, base = [], [], [], [], [], [], 0
    for o in objs:
        if hasattr(o, "v"):
            o = objet(o, nom + "_p")
        if o.get("normales") != "champ":
            AT.normales_ponderees(o)
        me = o.data; nl, nf = len(me.loops), len(me.polygons); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); vi = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", vi); st = np.empty(nf, np.int32); tt = np.empty(nf, np.int32); mi = np.empty(nf, np.int32)
        me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); me.polygons.foreach_get("material_index", mi); uv = np.empty(nl * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", uv); n = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get("vector", n)
        table = []
        for m in me.materials:
            if m.name not in noms:
                noms.append(m.name)
            table.append(noms.index(m.name))
        V.append(co.reshape(-1, 3)); F += [tuple(int(i) + base for i in vi[a:a + b]) for a, b in zip(st, tt)]; UV.append(uv); N.append(n.reshape(-1, 3)); MI.append(np.array(table)[mi]); base += len(me.vertices); jette(o)
    me = bpy.data.meshes.new(nom); me.from_pydata(np.vstack(V).tolist(), [], F); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate(UV))
    for x in noms:
        me.materials.append(matiere(x))
    me.polygons.foreach_set("material_index", np.concatenate(MI)); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update(); me.normals_split_custom_set(np.vstack(N).tolist()); me.update()
    r = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(r); r["normales"] = "champ"; return r


def arc(cx, cy, r, a0, a1, pas=9.0):
    """Points d'un arc de cercle, bouts compris (degres)."""
    return cercle(cx, cy, r, max(2, math.ceil(abs(a1 - a0) / pas)), a0, a1) if a1 > a0 else cercle(cx, cy, r, max(2, math.ceil(abs(a1 - a0) / pas)), a1, a0)[::-1]


def vers_zx(P): return [(z, x) for x, z in P]


# ------------------------------------------------------------------ plaques usinees : contours superposes, sans triangle perdu
def couvercle(contour, z, trous=(), fin="train_blanc", dec=0.0):
    """Face plane a percements."""
    e = extrusion(contour, 0, 1, trous, fin); n = len(contour) + sum(len(q) for q in trous); g = [i for i, a in enumerate(e.f) if all(x < n for x in a)]; f = Piece(); V = e.v.copy(); V[:, 2] = z
    f.v, f.f, f.uv, f.m = V, [e.f[i] for i in g], [[(a + dec, b) for a, b in e.uv[i]] for i in g], [fin] * len(g); return propre(f)


def bandes(N, dec, fin="train_blanc"):
    """Flancs entre des contours superposes [(z, contour)] de meme nombre de points."""
    m = len(N[0][1]); p = Piece(); F, UV = [], []; h = 0.0; ref = N[1][1]; l = [math.dist(ref[i], ref[(i + 1) % m]) for i in range(m)]
    for k in range(len(N) - 1):
        dz = max(math.dist((*N[k][1][0], N[k][0]), (*N[k + 1][1][0], N[k + 1][0])), .008); arc_, d = 0.0, dec
        for i in range(m):
            if arc_ > 8:
                arc_ = 0.0; d += 40
            j = (i + 1) % m; F.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); UV.append([(d + arc_, h), (d + arc_ + l[i], h), (d + arc_ + l[i], h + dz), (d + arc_, h + dz)]); arc_ += l[i]
        h += dz
    return p.ajoute([(x, y, z) for z, C in N for x, y in C], F, UV, fin)


def plaque(C, z0, z1, c, poches=(), fin="train_blanc", trous=()):
    """Plaque chanfreinee, avec des poches borgnes ouvertes vers z1 : [(contour, niveau du fond, conge)], et des percages traversants."""
    ccw = lambda a: [tuple(q) for q in (a if aire(a) > 0 else a[::-1])]; C = ccw(C); Q = rentre(C, c); P = [(ccw(a), zf, r) for a, zf, r in poches]; B = [ccw(a) for a in trous]
    p = bandes([(z0, Q), (z0 + c, C), (z1 - c, C), (z1, Q)], 3000, fin) + couvercle(Q, z1, [a for a, _, _ in P] + B, fin) + couvercle(Q, z0, B, fin, 200)
    for i, a in enumerate(B):
        p = p + bandes([(z1, a), (z0, a)], 7000 + 100 * i, fin)
    for i, (a, zf, r) in enumerate(P):
        N = [(z1, a), (z1 - .022, rentre(a, .018)), (zf + r, rentre(a, .035))] + [(zf + r * (1 - math.sin(u)), rentre(a, .035 + r * (1 - math.cos(u)))) for u in (math.pi / 6, math.pi / 3, math.pi / 2)]
        p = p + bandes(N, 5000 + 500 * i, fin) + couvercle(N[-1][1], zf, (), fin, 400 + 20 * i)
    return p


# ------------------------------------------------------------------ boulonnerie : axe Z local, piece serree entre z = 0 et z = l, tete en dessous
def rondelle(z, r, e=.05, n=9, fin="visserie"):
    return revolution([(z, 0), (z, r), (z + e, r), (z + e, 0)], n, fin, seuil=20)


def rond(z0, z1, r, n=8, fin="visserie"):
    """Cylindre sans chanfrein : futs caches et goupilles."""
    return revolution([(z0, 0), (z0, r), (z1, r), (z1, 0)], n, fin, seuil=20)


def bout_tige(z0, z1, r, n=8, fin="visserie", ch=.025):
    return revolution([(z0, 0), (z0, r), (z1 - ch, r), (z1, r - ch), (z1, 0)], n, fin, seuil=20)


def creneaux(z, d, h, fin, n=6):
    """Couronne a creneaux d'un ecrou goupille."""
    r, q = .80 * d, .47 * d; C = []
    for k in range(n):
        a = 360 / n * k; C += [polaire(r, a - 17), polaire(r, a + 17), polaire(q, a + 180 / n)]
    return extrusion(C, z, z + h, fin=fin)


def goupille_v2(z, d, a=43.0):
    """Goupille fendue d'un ecrou a creneaux : tige transversale et branche rabattue."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return rond(-1.02 * d, 1.08 * d, .10 * d, 4, "inox").T(repere((0, 0, z), (c, s, 0))) + rond(0, .62 * d, .085 * d, 4, "inox").T(repere((1.02 * d * c, 1.02 * d * s, z), (-.35, .5, -.9)))


def boulon(l, d=.25, plat=None, h=None, ecrou_="creneaux", fin="visserie", fin_e=None, tourne_=0.0, plate=False):
    """Boulon complet : tete six pans (ou axe a tete ronde plate, sans rondelle), rondelles, fut, ecrou a creneaux goupille ou ecrou frein."""
    plat = plat or 1.75 * d; h = h or .62 * d; e = .05; fe = fin_e or fin; rr = .60 * plat; p = rond(-.02, l + .02, d / 2, 8, fin)
    p = p + (revolution([(-h, 0), (-h, .80 * d), (-h + .02, .86 * d), (0, .86 * d), (0, 0)], 12, fin, seuil=30) if plate else six_pans(plat, h, fin=fin).T(tra(0, 0, -e) @ rot("X", 180) @ rot("Z", tourne_)) + rondelle(-e, rr, e - .004, fin=fin))
    z = l + .004; p = p + rondelle(z, rr, .05, fin=fin); z += .05
    if ecrou_ == "creneaux":
        return p + six_pans(plat, .55 * d, fin=fe).T(tra(0, 0, z) @ rot("Z", 13)) + creneaux(z + .55 * d - .012, d, .40 * d, fe).T(rot("Z", 13)) + rond(z + .5 * d, z + 1.16 * d, .44 * d, 7, fin) + goupille_v2(z + .76 * d, d)
    return p + six_pans(plat, .62 * d, fin=fe).T(tra(0, 0, z) @ rot("Z", 13)) + revolution([(z + .60 * d, 0), (z + .60 * d, .76 * d), (z + .98 * d, .70 * d), (z + 1.06 * d, .58 * d), (z + 1.06 * d, 0)], 7, fe, seuil=30) + rond(z + d, z + 1.42 * d, .44 * d, 7, fin)


def filetage(z0, z1, d, n=8, fin="visserie", pas=.125):
    """Tige filetee : gorges visibles, pas elargi pour rester leger."""
    n = min(n, 7)
    k = max(2, round((z1 - z0) / pas)); q = (z1 - z0) / k; r = d / 2; P = [(z0, 0)]
    for i in range(k):
        P += [(z0 + q * i, r * .84), (z0 + q * (i + .5), r)]
    return revolution(P + [(z1, r * .84), (z1, 0)], n, fin, seuil=70)


def roulement(M, e, re=.46, ri=.155, b=.25, n=14, fin="acier_phosphate"):
    """Roulement a rotule serti : bague exterieure sombre affleurante, joint en retrait, bague interieure claire saillante. Centre de M, axe Z ; e : demi-epaisseur du levier."""
    a, c, m = e + .014, e - .014, ri + .072; P = [(-b, ri), (-b, m), (-c, m), (-a, re - .10), (-a, re), (a, re), (a, re - .10), (c, m), (b, m), (b, ri)]
    return revolution(P, n, fin, ferme=True, seuil=20, fins=["acier_usine"] * 2 + ["gris_boitier"] + [fin] * 3 + ["gris_boitier"] + ["acier_usine"] * 3).T(M)


def sertissage(M, z, r, n=6, a0=0.0, fin="train_blanc", w=.215, l=.055, h=.026):
    """Coups de sertissage autour d'un roulement : petites levres relevees vers l'exterieur, a faible distance de la bague."""
    q = Piece(); r = r + .010
    for k in range(n):
        a = math.radians(a0 + 360 / n * k); c, s = math.cos(a), math.sin(a); q = q + extrusion([(r, -.012), (r + l, -.03), (r + l, h)], -w / 2, w / 2, fin=fin).T(repere((0, 0, z), (s, -c, 0), (c, s, 0)))
    return q.T(M)


# ================================================================== 1. bague de tete et bouchon
TROUS_CAME = [(-1.751, .689), (-1.351, 1.090), (.253, -1.708), (1.695, .271)]        # vis de la came dans la bague (X, Z), releves sur la came et sur la bague [C]
AZIMUTS = [(-1.647, -1.013), (-1.013, 1.647), (1.647, 1.013), (1.013, -1.647)]       # goupilles radiales de la bague dans le tube [C]


def bague_tete():
    """Bague 22600 : couronne blanche, quatre taraudages, quatre goupilles radiales en retrait et leurs vis d'arret ; dessous en aluminium nu."""
    B = K.DIR_BAGUE; (y0, y1), r, ri = B["y"], B["r"], B["r_int"]; y1 -= .012; n = 38
    prof = [(y0, ri), (y0, 1.80), (y0, r - .08), (y0 + .08, r), (y1 - .03, r), (y1, r - .03), (y1, ri)]; ob = objet(revolution(prof, n, "train_blanc", ferme=True, seuil=35.0, fins=["alu_brut"] + ["train_blanc"] * 6).T(K.T2H @ AXEY), "DIR_BAGUE_TETE"); C = []
    for x, z in TROUS_CAME:
        C.append(objet(rond(y1 - .40, y1 + .05, .125, 9, "acier_phosphate").T(K.T2H @ vert(x, z)), "c"))
    for x, z in AZIMUTS:
        d = np.array([x, 0, z]) / math.hypot(x, z); C.append(objet(revolution([(r - .075, 0), (r - .075, .19), (r + .06, .19), (r + .06, 0)], 10, "train_blanc", fins=["acier_usine"] + ["train_blanc"] * 2).T(K.T2H @ repere((0, (y0 + y1) / 2, 0), d, UY)), "c"))
        C.append(objet(rond(y1 - .09, y1 + .05, .06, 7, "acier_phosphate").T(K.T2H @ vert(x, z)), "c"))
    booleen(ob, C); jette(*C); nettoie(ob); return ob


def bouchon_tete():
    """Bouchon du tube tournant : disque blanc, joint torique, ecrou dore a creneaux sur le tirant de l'amortisseur."""
    y = K.TUBE_TOURNANT["y"][1]; p = revolution([(y - .10, 0), (y - .10, .770), (y + .055, .770), (y + .085, .735), (y + .085, .42), (y + .070, .40), (y + .070, 0)], 20, "train_blanc")
    p = p + revolution([(y - .02, .755), (y + .004, .800), (y + .032, .755)], 16, "joint_brun", ferme=True, seuil=90)
    p = p + rondelle(y + .066, .33, .045, 12, "or_verin") + six_pans(.50, .13, fin="or_verin").T(tra(0, 0, y + .108)) + creneaux(y + .232, .27, .085, "or_verin") + bout_tige(y + .20, y + .36, .115, 9, "acier_usine", .02) + rond(-.27, .27, .025, 5, "inox").T(repere((0, 0, y + .275), (math.cos(math.radians(30)), math.sin(math.radians(30)), 0)))
    return p.T(K.T2H @ AXEY)


# ================================================================== 2. came
_AVG = [(4.931, -.071), (4.797, .06), (4.597, .214), (4.396, .362), (4.19, .487), (3.875, .653), (3.661, .744), (3.444, .817), (3.275, .842), (2.973, .769), (2.732, .71), (2.491, .647), (2.251, .583), (2.134, .562), (2.021, .567), (1.913, .599)]
_AVD = [(-2.392, .62), (-2.532, .524), (-2.622, .503), (-2.726, .503), (-3.042, .548), (-3.253, .572), (-3.359, .575), (-3.575, .533), (-3.793, .455), (-4.012, .351), (-4.234, .199), (-4.455, .037), (-4.679, -.182), (-4.792, -.314)]
_POCHE_G = [(3.93, -.23), (3.86, -.29), (3.72, -.314), (3.203, -.329), (2.446, -.354), (2.30, -.345), (2.19, -.285), (2.142, -.19), (2.14, -.03), (2.175, .16), (2.222, .284), (2.33, .335), (2.551, .384), (2.944, .477), (3.337, .557), (3.588, .545), (3.77, .478), (3.875, .336), (3.921, .164), (3.94, -.05)]
_POCHE_D = [(-2.172, -.30), (-2.298, -.375), (-2.50, -.394), (-2.964, -.398), (-3.62, -.401), (-3.77, -.36), (-3.855, -.22), (-3.858, -.058), (-3.795, .069), (-3.668, .152), (-3.456, .245), (-3.29, .308), (-3.148, .304), (-2.789, .247), (-2.43, .176), (-2.26, .123), (-2.16, .01), (-2.143, -.152)]
Z_AR_REEL, R_CONGE = -.50, .543                   # bord arriere des bras de la piece reelle, conge entre les bras et l'arc [C]


def _recale():
    """La piece reelle a son bord arriere a Z -0,50 ; K le place plus en avant pour que les galets touchent. Le bord arriere suit K, le bord avant suit de moins en moins vers la jambe."""
    d = K.DIR_CAME["z_ar"] - Z_AR_REEL; s = lambda x: float(pas_doux((abs(x) - 2.4) / 2.2)); av = lambda p: (p[0], p[1] + d * s(p[0]))

    def po(p):
        x, z = p; q = sorted((abs(a), b) for a, b in (_AVG if x > 0 else _AVD)); zf = float(np.interp(abs(x), [a for a, _ in q], [b for _, b in q])); t = min(1, max(0, (z - Z_AR_REEL) / (zf - Z_AR_REEL))); return x, z + d * ((1 - t) + t * s(x))
    return av, po


def contour_came():
    """Contour de la came vu de dessus, (X, Z) ; renvoie aussi les deux bords avant, pour les bandes d'usure."""
    D = K.DIR_CAME; z, r, ri = D["z_ar"], D["r"], D["r_int"]; av, _ = _recale(); xc = math.sqrt((r + R_CONGE) ** 2 - (R_CONGE - z) ** 2); a = math.degrees(math.atan2(R_CONGE - z, xc)); zc = z - R_CONGE
    g = [av(p) for p in _AVG]; d = [av(p) for p in _AVD]; e = D["x_oreille"]; dr = lambda x, z_: (lambda q: (x * (1 + (ri - 1.33) * max(0, 1 - (q - 1.33) / .17) / q), z_ * (1 + (ri - 1.33) * max(0, 1 - (q - 1.33) / .17) / q)))(math.hypot(x, z_))
    C = [(e, z), (xc, z)] + arc(xc, zc, R_CONGE, 90, 180 - a)[1:] + arc(0, 0, r, -a, -180 + a, 7)[1:-1] + arc(-xc, zc, R_CONGE, a, 90)
    C += [(-e, z), (-e + .035, d[-1][1] - .02)] + d[::-1][:-1]                                                             # bras droit, du bout vers le pied
    C += [(-1.985, 1.018), (-1.75, 1.253)] + arc(*TROUS_CAME[1], .415, 138, -10, 14)[1:] + [dr(*p) for p in ((-.985, .924), (-1.043, .818), (-1.111, .714), (-1.194, .579), (-1.258, .419))]
    C += arc(0, 0, ri, 168, 367, 7) + [dr(1.268, .34), (1.298, .43), (1.36, .533)] + arc(*TROUS_CAME[3], .402, 118, 52, 14)[1:] + g[::-1]
    return C, g[::-1], d


def secteur(r0, r1, a0, a1, R):
    """Poche du fer a cheval : secteur de couronne a coins arrondis."""
    P = arc(0, 0, r1, a0, a1, 8) + arc(0, 0, r0, a1, a0, 8); n = len(P); k = len(arc(0, 0, r1, a0, a1, 8)); rr = [.6] * n
    for i in (0, k - 1, k, n - 1):
        rr[i] = R
    return adouci(P, rr, 18)


# oreilles pendantes : (signe, |X| du trou, Y du trou, debut et fin en Z depuis le bord arriere) ; la gauche est en retrait [C]. La droite va de -0,13 a +0,16 sur la piece reelle ; elle est mise a fleur, sinon le galet la traverse, et un peu amincie pour garder le replat devant elle [E]
OREILLES = [(1, 4.665, 29.15, .26, .55), (-1, 4.635, 29.135, 0.0, .23)]


def came():
    D = K.DIR_CAME; y0, y1 = D["y"]; z, dx = D["z_ar"], D["x_oreille"] - 4.90; C, g, d = contour_came(); av, po = _recale(); C = vers_zx(C)
    f = prisme(C, PXZ, y0, y1, .035); trous = [cylindre((x, y0 - .3, zz), (x, y1 + .3, zz), .168 if i < 2 else .150, 0) for i, (x, zz) in enumerate(TROUS_CAME)]
    for s, xt, yb, za, zb in OREILLES:                                                        # flanc interieur oblique, pied fondu dans le bras
        xt += dx; r = .27; P = [(s * x, y) for x, y in [(xt + r, y0 + .12), (xt + r, yb)] + arc(xt, yb, r, 0, -168, 6)[1:] + [(xt - .335, 29.42), (xt - .47, 29.76), (xt - .60, y0 + .02), (xt - .60, y0 + .12)]]
        f = union(f, prisme(P, repere(O, UZ, UX), z + za, z + zb, .035), r=.16); trous.append(cylindre((s * xt, yb, z - .6), (s * xt, yb, z + .9), .14, 0))
        if s < 0:
            trous.append(cylindre((s * xt, yb, z - .6), (s * xt, yb, z + za + .05), .195, 0))
    f = inter(f, prisme(C, PXZ, 28, y1 + 1, 0))                                               # le bout en biais du bras se prolonge sur l'oreille [C]
    poches = [prisme(vers_zx(courbe([po(p) for p in P], 2)), PXZ, y0 - .3, y0 + .165, .07) for P in (_POCHE_G, _POCHE_D)]
    poches += [prisme(vers_zx(secteur(1.462, 1.985, a, b, .19)), PXZ, y0 - .3, y0 + .165, .07) for a, b in ((321.5, 357.3), (291.5, 314.8), (231, 265.5), (177.7, 221.5))]
    f = moins(f, pave(tra(-4.4, 29.6, z - .5), 1.5, 2.0, 1.0, 0))                             # le conge du pied d'oreille ne deborde pas sur la piste du galet
    o = moule(moins(moins(f, *poches, r=.02), *trous), (-5.1, 28.8, -2.2), (5.1, 30.3, 1.6), "DIR_CAME", 1350, pas=.042)
    # bandes sombres du bord avant, la ou les bras viennent se poser sur les toles de recentrage, train rentre [C]
    b = Piece()
    for s, L in ((1, g), (-1, d)):
        q = np.array(sorted([p for p in L if 2.8 < s * p[0]], key=lambda p: s * p[0])); xb = 4.77 + dx; zb = float(np.interp(xb, s * q[:, 0], q[:, 1])); q = np.vstack([q[s * q[:, 0] < xb - .05], (s * xb, zb)]); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); n *= np.sign(n[:, 1:])
        b = b + extrusion([tuple(p) for p in vers_zx(q + n * .012)] + [tuple(p) for p in vers_zx(q - n * .03)][::-1], y0 + .022, y1 - .022, fin="gris_boitier").T(PXZ)
    return fusionne("DIR_CAME", o, b.T(K.T2H))


def butee():
    """Boulon de butee de l'oreille gauche, tete ronde a six pans vers l'arriere, contre-ecrou ; bague vide dans l'oreille droite [C]."""
    z, dx = K.DIR_CAME["z_ar"], K.DIR_CAME["x_oreille"] - 4.90; f = "acier_nu"; (_, xg, yg, za, zb), (_, xd, yd, zc, ze) = OREILLES
    M = repere((xg + dx, yg, z + za), (0, 0, -1), UX); p = six_pans(.40, .13, fin=f, deux_faces=True).T(tra(0, 0, .006) @ rot("Z", 10)) + filetage(.12, .50, .235, 8, f, .095) + rond(za - zb - .05, .14, .117, 8, f)
    p = p + rondelle(.48, .16, .05, 10, f) + six_pans(.375, .25, fin=f).T(tra(0, 0, .525) @ rot("Z", 10)) + revolution([(.76, 0), (.76, .180), (.83, .165), (.885, .110), (.905, 0)], 9, f, seuil=60)
    q = revolution([(zc - ze + .09, .125), (zc - ze + .09, .15), (-.055, .15), (-.055, .185), (.012, .180), (.012, .125)], 10, "visserie", ferme=True)
    return (p.T(M) + q.T(repere((-xd - dx, yd, z + zc), (0, 0, -1), UX))).T(K.T2H)


TRAITS = [((.66, -1.56), -26.0), ((2.03, .345), 4.0)]                                          # traits rouges de freinage sur la came : centre (X, Z), direction depuis X vers -Z [C]


def visserie_came():
    """Quatre vis de la came : deux au fer a cheval, deux a travers la plaque a doigt ; traits de peinture rouge."""
    y = K.DIR_CAME["y"][1]; p = Piece()
    for i, (x, z) in enumerate(TROUS_CAME):
        yh = y + (EP_DOIGT if i < 2 else 0.0); p = p + (six_pans(.4375 if i > 1 else .375, .15 if i > 1 else .11, fin="visserie").T(tra(0, 0, .046) @ rot("Z", 17 * i)) + rondelle(.002, .26 if i > 1 else .20, .05, 12) + rond(-.60 - (EP_DOIGT if i < 2 else 0), .03, .12, 8, "visserie")).T(vert(x, z, yh))
    for (x, z), a in TRAITS:
        p = p + boite((-.125, .125), (-.024, .024), (-.02, .008), fin="rouge_vif").T(vert(x, z, y, a))
    return p.T(K.T2H)


# ================================================================== 10. amortisseur de shimmy
EP_DOIGT = .20                                    # plaque a doigt [C]
TROUS_BRIDE = [(.23, -.79), (-.79, .21), (.65, .61)]                                           # vis du socle, autour de l'axe fixe : ceux de la bride du corps [C]


def _longueurs():
    """Longueurs de l'amortisseur de -28 a +28 degres, lues dans la cinematique."""
    a, m = (np.array(K.AMORT[k], float) for k in ("fixe", "mobile")); L = []
    for q in np.radians(np.linspace(-28, 28, 15)):
        c, s = math.cos(q), math.sin(q); L.append(math.hypot(m[0] * c + m[2] * s - a[0], -m[0] * s + m[2] * c - a[2]))
    return min(L), max(L), float(np.linalg.norm(m - a))


def shimmy_socle():
    """Embase triangulaire vissee sur la bride du corps, axe etage a bande creme, gorge et tete."""
    x, _, z = K.AMORT["fixe"]; ya = Y_BRIDE + 1.40; y = Y_BRIDE + .003; C = enveloppe([(b, a, .275) for a, b in TROUS_BRIDE], 18); h = y + .275; p = plaque(C, y, h, .025, fin="acier_nu").T(tra(x, 0, z) @ PXZ)
    P = [(h - .02, 0), (h - .02, .48), (h + .008, .47), (h + .014, .30), (h + .045, .265), (ya - .53, .265), (ya - .195, .213), (ya + .235, .210), (ya + .25, .145), (ya + .335, .145), (ya + .345, .213), (ya + .425, .213), (ya + .44, .195), (ya + .44, 0)]
    F = ["acier_nu"] * 5 + ["mastic_creme"] + ["acier_poli"] + ["acier_nu"] + ["cadmium_jaune"] * 2 + ["acier_usine"] * 3; p = p + revolution(P, 14, "acier_nu", seuil=30, fins=F).T(vert(x, z))
    for i, (a, b) in enumerate(TROUS_BRIDE):                                                    # une vis par trou, empreintes de tete de 0,43 autour des trois trous [C] ; forme des tetes [E]
        noyee = i == 2 and K.DIR_LIAISON["y"] > 25.2                                            # la bielle de liaison de K, trop haute, passerait a travers la tete de la vis avant quand le train est rentre
        p = p + (revolution([(h - .02, 0), (h - .02, .195), (h + .006, .19), (h + .008, .13), (h - .010, .115), (h - .010, 0)], 10, "acier_usine", seuil=30) if noyee else six_pans(.4375, .15, fin="visserie").T(tra(0, 0, h + .034) @ rot("Z", (0, 34, 57)[i])) + rondelle(h + .002, .222, .034, 12)).T(vert(x + a, z + b))
    return p.T(K.T2H)


H_DOIGT = (.17, .457, 1.17)                       # au-dessus de la plaque : fin de l'embase, debut de la partie polie, bout [C, ajuste sur la photo]


def shimmy_doigt():
    """Plaque d'acier a deux bagues emmanchees dans le pied droit de la came, doigt poli vers le haut sur une embase a conge."""
    y = K.DIR_CAME["y"][1] + .012; m = (K.AMORT["mobile"][0], K.AMORT["mobile"][2]); C = enveloppe([(z, x, .33) for x, z in (TROUS_CAME[0], TROUS_CAME[1], m)], 20); e = EP_DOIGT - .012; h = y + e; h1, h2, h3 = (h + k for k in H_DOIGT)
    p = plaque(C, y, h, .025, fin="acier_chaud").T(PXZ) + revolution([(h - .02, 0), (h - .02, .325), (h + .03, .295), (h1, .280), (h1 + .10, .222), (h1 + .20, .175), (h2, .154), (h3 - .03, .152), (h3, .125), (h3, 0)], 13, "acier_chaud", seuil=40, fins=["acier_chaud"] * 6 + ["acier_poli"] * 3).T(vert(*m))
    for x, z in TROUS_CAME[:2]:                                                                 # bagues : debordent dessous, dans les trous agrandis de la came
        p = p + revolution([(y - .19, 0), (y - .19, .160), (h, .160), (h, .195), (h + .014, .188), (h + .014, 0)], 10, "acier_usine").T(vert(x, z))
    return p.T(K.T2H)


def _bouts_shimmy():
    """Centres des deux yeux : en haut de la portee de l'axe fixe, en bas de la partie polie du doigt ; l'amortisseur monte donc de 4,5 degres vers le doigt [E]."""
    a, m = (np.array(K.AMORT[i], float) for i in ("fixe", "mobile")); a[1] = Y_BRIDE + 1.51; m[1] = K.DIR_CAME["y"][1] + EP_DOIGT + H_DOIGT[1] + .135; return a, m


def _axe_shimmy(k):
    """Repere pose sur l'axe fixe ou le doigt, z local vers l'autre bout, x local vers le haut."""
    a, m = _bouts_shimmy(); return repere(a, m - a, UY) if k == "fixe" else repere(m, a - m, UY)


def shimmy_corps():
    """Corps de l'amortisseur : oeil a rotule sur l'axe fixe, cylindre gris, bouts visses, racleur, alesage ou coulisse la tige [E]."""
    L0, L1, L = _longueurs(); f = L0 - .42; fond = 2 * L0 - L1 - .84; p = _oeil(.210).T(_axe_shimmy("fixe")) + _bille_oeil(.210, _bouts_shimmy()[0])
    q = revolution([(.24, 0), (.24, .135), (.36, .150), (.44, .235), (.53, .245), (.55, .305), (.57, .318), (f - .32, .318), (f - .28, .29), (f - .24, .318), (f - .05, .318), (f - .02, .30), (f - .02, .19), (f + .03, .180), (f + .03, .155), (fond, .155), (fond, 0)], 14, "gris_boitier", seuil=30, fins=["acier_usine"] * 4 + ["alu_brut"] + ["gris_boitier"] * 3 + ["alu_brut"] * 4 + ["caoutchouc_noir"] * 4)
    return (p + q.T(_axe_shimmy("fixe"))).T(K.T2H)


def _oeil(ra):
    """Anneau d'un oeil a rotule (axe de l'oeil = x local)."""
    return revolution([(-.11, ra + .045), (-.11, .295), (.11, .295), (.11, ra + .045)], 14, "acier_usine", ferme=True).T(repere(O, UX, UZ))


def _bille_oeil(ra, c):
    """Bille de la rotule, dans l'axe du doigt ou de l'axe fixe."""
    return revolution([(-.125, ra + .008), (-.125, ra + .028), (0, ra + .062), (.125, ra + .028), (.125, ra + .008)], 12, "bronze", ferme=True, seuil=50).T(vert(c[0], c[2], c[1]))


def shimmy_tige():
    """Tige de l'amortisseur et son oeil, monte sur le doigt ; reste engagee dans le corps en extension [E]."""
    L0, L1, L = _longueurs(); lt = L1 - (L0 - .42) + .34; p = revolution([(.25, 0), (.25, .13), (.30, .145), (.42, .145), (.43, .112), (lt, .112), (lt, 0)], 12, "chrome", seuil=30, fins=["acier_usine"] * 4 + ["chrome"] * 2) + six_pans(.31, .10, fin="acier_usine", deux_faces=True).T(tra(0, 0, .33))
    return (_oeil(.155).T(_axe_shimmy("mobile")) + _bille_oeil(.155, _bouts_shimmy()[1]) + p.T(_axe_shimmy("mobile"))).T(K.T2H)


# ================================================================== 3. arbres canneles
def arbre(s):
    """Arbre 5100 : quatre trains de cannelures, deux gorges pour les boulons de serrage, deux portees rectifiees, corps mat."""
    P = [(.012, 0), (.012, .235), (1.29, .235), (1.31, RA), (1.92, RA), (1.93, RA - .014), (2.10, RA - .014), (2.11, RA - .007), (4.56, RA - .007), (4.585, RA), (5.18, RA), (5.21, .235), (6.388, .235), (6.388, 0)]
    p = revolution(P, 13, "acier_usine", fins=["acier_usine"] * 3 + ["acier_poli"] + ["acier_phosphate"] * 2 + ["acier_nu"] * 2 + ["acier_phosphate"] + ["acier_poli"] + ["acier_usine"] * 3); n = 18; C = []
    for k in range(n):
        C += [polaire(RA - .004, 360 / n * k), polaire(.272, 360 / n * (k + .5))]
    for a, b in ((0, .46), (.63, 1.26), (5.25, 5.82), (5.99, 6.40)):
        p = p + extrusion(C, a, b, fin="acier_usine")
    return p.T(K.T2H @ tra(s * XA, YA0, ZA) @ AXEY)


# ================================================================== 4. leviers a galet (9109 a gauche, 9108 a droite)
T0 = 31.30                                        # dessus du moyeu ; niveaux relatifs cales sur les vues de profil [C]
AXE_BOULON = math.radians(24.0)                   # le boulon de serrage passe derriere l'arbre, perpendiculaire a la fente [C]
CONTOUR_MOYEU = [(-.482, -.473), (-.591, -.209), (-.712, .089), (-.673, .196), (-.491, .373), (-.289, .515), (-.213, .55), (-.08, .591), (.097, .594), (.276, .575), (.424, .462), (.463, .389), (.661, .192), (.702, .064), (.695, -.076), (.636, -.282), (.541, -.411), (.379, -.537), (.214, -.616), (.011, -.621), (-.162, -.599), (-.337, -.556)]
BRAS_GALET = [(.10, -.70), (.596, -.731), (1.018, -.745), (1.437, -.755), (1.851, -.769), (2.125, -.778), (2.398, -.780), (2.67, -.752), (2.942, -.699), (3.216, -.599), (3.40, -.49), (3.636, -.307), (3.78, -.17), (3.90, .0)] + [(3.63 + .38 * math.cos(math.radians(a)), .30 + .38 * math.sin(math.radians(a))) for a in (-20, 20, 60, 100, 140)] + [(3.255, .50), (3.125, .385), (2.98, .277), (2.838, .207), (2.696, .151), (2.556, .117), (2.274, .107), (1.85, .126), (1.421, .152), (.988, .174), (.77, .193), (.10, .20)]
BOSSAGE_BOULON = [(-.25, -.03), (.03, -.03), (.138, -.075), (.227, -.17), (.271, -.271), (.288, -.372), (.279, -.492), (.224, -.594), (.124, -.71), (.038, -.796), (.0, -.875), (.0, -.945), (-.25, -.945)]   # profil releve sur la silhouette arriere [C]


def _repere_galet():
    """Repere du levier gauche : x vers le galet, y vers l'avant, z = Y ; le galet tombe exactement sur K.DIR_GALET."""
    dx, dz = XA - K.DIR_GALET["x"], K.DIR_GALET["z"] - ZA; a = math.atan2(dz, dx) + math.atan2(.30, 3.63); return repere((XA, 0, ZA), UY, (-math.cos(a), 0, math.sin(a)))


T_TETE, T_ECROU = -.652, .66                      # portees du boulon le long de son axe


def levier_galet(s):
    """Levier forge : moyeu fendu a dessus plat, ventre rond devant et toit derriere, bras a flancs ronds, coude en J, bossage du galet ; reference en relief sur le dessus."""
    M = _repere_galet(); L = lambda u, v, y: tuple((M @ (u, -v, y, 1))[:3]); y0, y1 = T0 - .95, T0; gx, gz = 3.63, .30; cb, sb = math.cos(AXE_BOULON), math.sin(AXE_BOULON); B = lambda t, y, w=0.0: L(-.36 * sb + t * cb - w * sb, .36 * cb + t * sb + w * cb, y); yb = T0 - .37; v = lambda P: [(u, -w) for u, w in P]
    moy = prisme(adouci(v(CONTOUR_MOYEU), .10, 30), M, y0, y1, .03); axe_b = np.subtract(B(1, yb), B(0, yb)); axe_w = np.subtract(B(0, yb, 1), B(0, yb))
    ventre = tourne([(y0, 0), (y0, .72), (y0 + .03, .75), (T0 - .60, .775), (T0 - .38, .755), (T0 - .02, .64), (T0 - .02, 0)], repere(L(0, 0, 0), UY, UX)); ventre = inter(ventre, plan(B(T_TETE, yb), -axe_b), plan(L(0, .06, 0), np.subtract(L(0, 1, 0), L(0, 0, 0))), plan(L(.66, 0, 0), np.subtract(L(1, 0, 0), L(0, 0, 0))), r=.06)
    toit = prisme(adouci([(-w, y) for w, y in BOSSAGE_BOULON], .05, 25), repere(np.add(B(0, 0), (0, T0, 0)), axe_b, -axe_w), T_TETE, .70, .05); moy = union(moy, ventre, toit, r=.05)
    bras = prisme(v(BRAS_GALET), M, T0 - .625, T0 - .175, .14); bos = cylindre(L(gx, gz, 30.447), L(gx, gz, T0 - .026), .375, .055); f = union(moy, bras, r=.15); f = union(f, bos, r=.17)
    f = moins(f, cylindre(L(gx, gz, T0 - .026), L(gx, gz, T0 + 1), .60, 0))                    # rien ne depasse le plan de joint du manchon
    d = repere(L(0, 0, (y0 + y1) / 2), UY, axe_w); f = moins(f, cylindre(L(0, 0, 30), L(0, 0, 32), .317, 0), place(pave(tra(.6, 0, 0), 1.2, .060, 1.4, 0), d), cylindre(B(-1, yb), B(1, yb), .128, 0)); f = moins(f, cylindre(B(T_ECROU, yb), B(1.1, yb), .30, .02), r=.02)
    if s < 0:
        f = miroir(f)
    lo, hi = (3.0, 30.2, -2.0), (8.2, 31.5, .6); o = moule(f, lo if s > 0 else (-8.2, 30.2, -2.0), hi if s > 0 else (-3.0, 31.5, .6), "g", 760, pas=.042, vif=.03)
    return fusionne("DIR_LEVIER_GALET_G" if s > 0 else "DIR_LEVIER_GALET_D", o)          # la reference en relief est sur le dessus, contre le plafond du puits : personne ne la voit, relief(s) la garde pour la fiche


def texte(t, h, ep=.05, res=1):
    """Texte en volume ferme, centre, hauteur de capitale h, epaisseur ep, dans le plan XY (police de Blender)."""
    c = bpy.data.curves.new("t", "FONT"); c.body = t; c.size = h / .70; c.resolution_u = res; c.extrude = ep / 2; c.align_x = "CENTER"; c.align_y = "CENTER"; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_limit(bm, angle_limit=.03, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update(); V = [v.co[:] for v in bm.verts]; F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); bpy.data.meshes.remove(me); V = np.array(V); p = Piece()
    return p.ajoute(V, F, [[(float(V[i][0]) + 5, float(V[i][1] + V[i][2])) for i in f] for f in F], "train_blanc")


def relief(s):
    """Reference venue de forge, en relief sur le dessus du bras."""
    M = _repere_galet(); y = T0 - .175; q = Piece(); N = np.eye(4) if s > 0 else np.diag([-1.0, 1, 1, 1])      # a droite : meme texte lisible, place en miroir
    for t, u, v, h, l in (("A3250009", 1.486, -.435, .135, .90), ("109" if s > 0 else "108", 2.63, -.445, .135, .265)):
        p = texte(t, h); x = [k[0] for k in p.v]; q = q + p.T(N @ M @ tra(u, -v, y - .009) @ np.diag([l / (max(x) - min(x)) * s, 1.0, 1, 1]))
    return q.T(K.T2H)


def galet(s):
    """Manchon blanc creux au-dessus du bossage, axe, galet brun a levre, rondelle, ecrou a creneaux et sa goupille."""
    G = K.DIR_GALET; y0, y1 = G["y"]; r = G["r"]; yj = T0 - .026; h = 33.18; f = "acier_chaud"
    p = revolution([(yj + .008, 0), (yj + .008, .375), (h - .02, .375), (h, .36), (h, .338), (h - .60, .333), (h - .60, 0)], 18, "train_blanc", fins=["train_blanc"] * 5 + ["alu_brut"])
    p = p + rond(y1 - .004, y1 + .022, .23, 12, "acier_phosphate") + revolution([(y0, 0), (y0, r - .02), (y0 + .015, r + .012), (y0 + .055, r + .012), (y0 + .08, r - .024), (y0 + .11, r), (y1 - .02, r), (y1, r - .02), (y1, 0)], 20, f, seuil=30, fins=["acier_nu"] * 3 + ["acier_phosphate"] * 2 + [f] * 3)
    e = rondelle(.004, .25, .04, 12, "acier_nu") + six_pans(.40, .13, fin="acier_nu").T(tra(0, 0, .04) @ rot("Z", 11)) + creneaux(.158, .235, .10, "acier_nu").T(rot("Z", 11)) + rond(.1, .30, .095, 7, "acier_usine") + rond(-.20, .20, .024, 4, "inox").T(repere((0, 0, .215), (math.cos(math.radians(41)), math.sin(math.radians(41)), 0)))
    return (p.T(vert(s * G["x"], G["z"])) + e.T(repere((s * G["x"], y0, G["z"]), (0, -1, 0), UX))).T(K.T2H)


def boulon_galet(s):
    M = _repere_galet(); cb, sb = math.cos(AXE_BOULON), math.sin(AXE_BOULON); d = M[:3, :3] @ np.array([cb, -sb, 0]); p = (M @ (-.36 * sb + T_TETE * cb, -(.36 * cb + T_TETE * sb), T0 - .37, 1))[:3]; q = boulon(T_ECROU - T_TETE, .25, .4375, .16, "frein", "cadmium_jaune", "acier_phosphate", tourne_=12).T(repere(p, d, UY))
    return q.T(K.T2H) if s > 0 else q.T(K.T2H @ np.diag([-1.0, 1, 1, 1]))


# ================================================================== 5. leviers du bas (15000 a gauche, 12000 en V a droite)
YB0, YL = YA0 + .15, K.DIR_LIAISON["y"]; YB1 = YB0 + .956                                       # moyeux : les cannelures depassent de part et d'autre, comme en haut [C]
Y_REBORD = K.PIVOT_T[1] - K.PALIER["r"] - .05     # dessous de l'anneau de tourillon, moins le jeu : les rebords passent dessous
YBOUL, Z_BOUL, LM, EB = YA0 + .555, -.36, .742, .165                                            # boulon de serrage dans la gorge de l'arbre ; demi-largeur du moyeu ; demi-epaisseur des bouts [C]
H_MARCHE = .09                                    # hauteur des rebords a la marche, au-dessus du bout plat : 0,09 et 0,20 se superposent aussi bien a la photo, la plus basse laisse passer la chape [E]
MZY = lambda x, z: tra(x, 0, z) @ repere(O, (-1.0, 0, 0), UZ)                                   # contour (Z, Y), extrude suivant X


def _bras_poche(x, zp):
    """Moyeu carre fendu et bras a poche, communs aux leviers 15000 et 12000 : rebords en pente jusqu'a une marche droite, puis bout plat ; dessous lisse a deux plis.
    zp : fin de la poche. Les rebords restent sous l'anneau de tourillon quand K place la bielle de liaison trop haut pour la vraie pente."""
    z, b = ZA, K.DIR_LIAISON["bras"]; M = tra(x, 0, z) @ PXZ; ye = min(YL + EB + H_MARCHE, Y_REBORD); a, m = (.78, YB1), (3.22, ye); plie = a[1] + (m[1] - a[1]) * (2.5 - a[0]) / (m[0] - a[0]) > Y_REBORD
    haut = [a] + ([(2.12, Y_REBORD)] if plie else []) + [m, (3.66, ye), (3.66, YL + EB)]; bas = [(3.60, YL - EB), (.36, YB0)]
    cote = [(-.765, YB0), (-.765, YB1)] + haut + [(b + 1, YL + EB), (b + 1, YL - EB)] + bas; plan_ = enveloppe([(b, 0, .72)] + [(u, w, .012) for u in (-.753, 1.0) for w in (-LM + .012, LM - .012)], 48)
    f = inter(prisme(plan_, M, YB0 - 1.5, YB1 + .5, 0), prisme(cote, MZY(x, z), -1, 1, 0), r=.03); s = [(p, q + .16) for p, q in bas[::-1]]; fond = [(-1, 28), (-1, s[0][1])] + s + [(5, s[1][1]), (5, 28)]
    q = -1 if x > 0 else 1; f = moins(f, cylindre((x + q * (.645 + 1.6), 23, z + b - 1.22), (x + q * (.645 + 1.6), 28, z + b - 1.22), 1.6, 0), r=.03)
    poche = inter(prisme(adouci([(.82, -.54), (zp, -.54), (zp, .54), (.82, .54)], .32, 14), M, YB0 - 1.5, 28, 0), prisme(fond, MZY(x, z), -1, 1, 0), r=.15)
    canal = inter(prisme(rect(2.0, 1.08, .06, zp + .80, 0), M, YB0 - 1.5, 28, 0), plan((x, YL + EB, z), (0, -1, 0))); f = moins(f, poche, r=.022); f = moins(f, canal, r=.012)
    return moins(f, cylindre((x, 24, z), (x, 27, z), .317, 0), pave(tra(x, 25.7, z - .62), .105, 2.0, 1.0, 0), cylindre((x - .95, YBOUL, z + Z_BOUL), (x + 1, YBOUL, z + Z_BOUL), .128, 0), cylindre((x, YL - 1, z + b), (x, YL + 1, z + b), .455, 0))


def _rotule(M, e):
    """Rotule sertie d'un bout de levier : roulement et six coups de sertissage par face."""
    return roulement(M, e) + sertissage(M, e, .46, 6, 15) + sertissage(M @ rot("X", 180), e, .46, 6, 15)


def levier_bas_g():
    """Levier 15000 : moyeu fendu, bras evide par le dessus, bout plat a rotule sertie."""
    x, z, b = XA, ZA, K.DIR_LIAISON["bras"]; y = min(YB0, YL - EB) - .06
    o = moule(_bras_poche(x, 3.56), (x - .85, y, z - .85), (x + .85, YB1 + .05, z + b + .8), "g", 720, pas=.042, vif=.03); return fusionne("DIR_LEVIER_BAS_G", o, _rotule(tra(x, YL, z + b) @ AXEY, EB).T(K.T2H))


# bras exterieur du levier en V, vu de dessus, autour de l'arbre : (X vers l'avion gauche, Z vers l'avant), releve sur les deux faces de la piece [C]
ROT_V = np.array([4.80 * math.cos(math.radians(208.3)), 4.80 * math.sin(math.radians(208.3))])  # rotule de la piece reelle, a l'echelle ou le bras avant fait 4,50


def _vers_k(P):
    """Raccourcit le bras exterieur reel a la longueur et a l'angle donnes par K, sans deformer son bout."""
    a = math.radians(90 + K.DIR_V2["angle"]); s = K.DIR_V2["bras"] * np.array([math.cos(a), math.sin(a)]) - ROT_V; P = np.asarray(P, float); return P + np.clip((-P[:, :1] - 1) / 2.3, 0, 1) * s


def levier_v():
    """Levier 12000 : le meme moyeu et le meme bras a poche que le 15000, plus un bras exterieur a dessus lisse, evide par dessous, dont le bout se releve par une facette oblique."""
    x, z, b, y2 = -XA, ZA, K.DIR_LIAISON["bras"], K.DIR_V2["y"]; M = tra(x, 0, z) @ PXZ; MXY = tra(x, 0, z) @ repere(O, UZ, UX); C = lambda L: [(q[1], q[0]) for q in _vers_k(L)]; X_ = lambda *u: [float(_vers_k([(i, 0)])[0, 0]) for i in u]; r2 = _vers_k([ROT_V])[0]
    yt, yb = y2 + EB, y2 - EB; ym = YB1 + .6 * (yt - YB1); yr = max(YB0 + .27, yt - 1.25); f = _bras_poche(x, 3.40)
    # contour en plan : arriere du moyeu, conge, bord arriere, conge du bout, disque, deux coins, bord avant, conge contre le bras a poche
    t = math.radians(208.3); tour = [(ROT_V[0] + .735 * math.cos(math.radians(k)), ROT_V[1] + .735 * math.sin(math.radians(k))) for k in range(-8, -188, -12)]
    P = [(-.33 + .2 * math.cos(math.radians(k)), -.96 + .2 * math.sin(math.radians(k))) for k in range(90, 171, 16)] + [(-.545, -.975), (-3.10, -1.572), (-3.27, -1.635), (-3.40, -1.76), (-3.475, -1.95)] + tour + [(-5.02, -1.66), (-4.97, -1.56), (-4.30, -.42), (-4.21, -.405)]
    P += [(-1.09, .41), (-.95, .475), (-.84, .56), (-.765, .68), (-.742, .81), (-.4, .81), (-.2, -.755)]
    x0, x1, x3 = X_(-3.05, -3.41, -3.49); xa = -.66; cote = [(-.2, YB0), (-.2, YB1), (-.78, YB1), (x0, ym), (x1, yt), (-7, yt), (-7, yr), (x3, yr), (xa, YB0)]
    bras = inter(prisme(C(P), M, YB0 - 1, yt + 1, 0), prisme(cote, MXY, -4, 2, 0), r=.03)
    q, n = _vers_k([(-3.58, -1.64)])[0], np.array([.405, .914]); pente = max(.1, (yb - yr - .06) / .89); fac = plan((x + q[0], yb, z + q[1]), (pente * n[0], 1.0, pente * n[1]))
    dessous = inter(prisme(C(adouci([(-3.49, -.63), (-3.49, -1.62), (-3.0, -1.70), (-3.0, -4), (-7, -4), (-7, 2), (-4.07, 2), (-4.07, -.63)], [.24, 0, 0, 0, 0, 0, 0, 0], 15)), M, YB0 - 2, yt + 1, 0), plan((x, yb, z), UY), fac); bras = moins(bras, dessous, r=.02)
    dessus = [(xa - .1, YB1 - .17), (-.78, YB1 - .17), (x0, ym - .17), (x1, ym - .17), (x1, YB0 - 1), (0, YB0 - 1), (0, YB1 - .17)]
    po = inter(prisme(C(adouci([(-.655, .322), (-.655, -.786), (-3.345, -1.441), (-3.345, -.435)], .27, 14)), M, YB0 - 1, yt, 0), prisme(dessus, MXY, -4, 2, 0), r=.15); f = union(f, bras, r=.02); f = moins(f, po, r=.022)
    f = moins(f, cylindre((x, 24, z), (x, 27, z), .317, 0), pave(tra(x, 25.7, z - .62), .105, 2.0, 1.0, 0), cylindre((x - .95, YBOUL, z + Z_BOUL), (x + 1, YBOUL, z + Z_BOUL), .128, 0), cylindre((x - 1.2, YBOUL, z + Z_BOUL), (x - .64, YBOUL, z + Z_BOUL), .30, .02), cylindre((x + r2[0], y2 - 1, z + r2[1]), (x + r2[0], y2 + 1, z + r2[1]), .425, 0))
    lo = (x + r2[0] - .85, min(YB0, YL - EB) - .06, z + r2[1] - .85); o = moule(f, lo, (x + .85, max(YB1, yt) + .06, z + b + .8), "g", 1020, pas=.042, vif=.03); R2 = tra(x + r2[0], y2, z + r2[1]) @ AXEY
    return fusionne("DIR_LEVIER_V", o, (_rotule(tra(x, YL, z + b) @ AXEY, EB) + cage(R2, EB, .43) + sertissage(R2, EB, .43, 6, 10) + sertissage(R2 @ rot("X", 180), EB, .43, 6, 10)).T(K.T2H))


def cage(M, e, re):
    """Bague exterieure d'une rotule dont la bille suit la bielle."""
    a = e + .014; return revolution([(-a, .335), (-a, re), (a, re), (a, .335), (e * .45, .312), (-e * .45, .312)], 12, "acier_phosphate", ferme=True, seuil=25).T(M)


def bille(M, l=.25, r=.300, ri=.155):
    """Bille et manchon de rotule."""
    z = .20; k = math.sqrt(r * r - z * z); m = math.sqrt(r * r - .01); return revolution([(-l, ri), (-l, .215), (-z, k), (-.10, m), (.10, m), (z, k), (l, .215), (l, ri)], 12, "acier_usine", ferme=True, seuil=40).T(M)


def boulons_bas(s):
    """Boulon de serrage du levier du bas : tete claire du cote gauche de l'avion, rondelles, ecrou frein sombre (dans la poche du levier en V a droite) [C]."""
    return boulon(2 * LM + .004 if s > 0 else LM + .645, .25, .4375, .155, "frein", "visserie", "acier_phosphate", tourne_=9).T(K.T2H @ repere((s * XA + LM + .002, YBOUL, ZA + Z_BOUL), (-1, 0, 0), UY))


# ================================================================== chapes : pieces tournees puis fraisees. Repere local : axe de l'articulation = x, z vers le tube
def _usine(corps, retire=(), ajoute=(), garde=()):
    o = objet(corps, "c")
    for op, L in (("INTERSECT", garde), ("UNION", ajoute), ("DIFFERENCE", retire)):
        L = [objet(q, "o") for q in L]
        if L:
            booleen(o, L, op); jette(*L)
    n = nettoie(o)
    if n:
        print("   chape : %d aretes ouvertes" % n)
    return o


ZX, ZY = repere(O, UY, UZ), repere(O, UX, UY)     # contours donnes en (z, x) et extrudes suivant y ; en (y, z) et extrudes suivant x
E_LIAISON, E_U, E_RESSORT = .46, .365, .385       # demi-largeurs hors tout des chapes, le long de l'axe d'articulation [C]


def _fente(g, f, R, fin): return extrusion(adouci([(-1, -g), (f, -g), (f, g), (-1, g)], [0, R, R, 0], 30), -.8, .8, fin=fin).T(ZX)


def _trou(r, fin): return rond(-1, 1, r, 12, fin).T(repere(O, UX, UY))


def _joues(e, ec, h, hf, l, z0=None, R=None, n=11, fin="train_blanc"):
    """Corps plein d'une chape dont le chanfrein fait le tour du bout : e, ec demi-largeurs au plat et au chanfrein ; h, hf demi-hauteurs hors tout et du plat. Bout rond autour de l'axe, ou bout droit en z0 a coins R."""
    if z0 is None:
        S = lambda r: [(r, l), (-r, l)] + [polaire(r, 180 + 180 * k / n) for k in range(n + 1)]
    else:
        S = lambda r: (lambda q, zb: [(r, l), (-r, l)] + arc(-r + q, zb + q, q, 180, 270, 30) + arc(r - q, zb + q, q, 270, 360, 30))(R if r == h else R * .35, z0 if r == h else z0 + .03)
    return (bandes([(-e, S(hf)), (-ec, S(h)), (ec, S(h)), (e, S(hf))], 3000, fin) + couvercle(S(hf), e, (), fin) + couvercle(S(hf), -e, (), fin, 200)).T(ZY)


def _entre_plats(e, z, fin):
    """Les plats des joues entament la collerette jusqu'au niveau z."""
    return extrusion([(-2, -e), (z, -e), (z, -1), (4, -1), (4, 1), (z, 1), (z, e), (-2, e)], -1, 1, fin=fin).T(ZX)


def chape_liaison(M, fin="acier_chaud"):
    """Chape longue de la bielle 11002 : joues chanfreinees tout autour, collerette ronde entamee par les plats, col en trompette [C, cotes tirees du contour de steer4_00] ; largeur hors tout [E]."""
    e = E_LIAISON; corps = revolution([(1.16, 0), (1.16, .35), (1.24, .39), (1.30, .455), (1.36, .512), (1.42, .53), (1.48, .518), (1.53, .468), (1.61, .365), (1.69, .262), (1.77, .174), (1.87, .128), (1.87, 0)], 15, fin, seuil=40)
    return _usine(corps.T(M), [_fente(.265, 1.27, .13, fin).T(M)], [_joues(e, .324, .387, .208, 1.41, n=9, fin=fin).T(M)], [_entre_plats(e, 1.47, fin).T(M)])


def chape_u(M, fin="acier_nu"):
    """Etrier en U de la bielle 17000 : joues minces et longues, fond rond, base conique [C, superpose a steer3_20] ; hauteur des joues [E]."""
    g, f, e = .300, 1.02, E_U; ex = [(-.55, .345), (-.30, .355), (.15, e), (.83, e), (.94, .34), (1.05, .275), (1.14, .205), (1.22, .162), (1.31, .14)]; dedans = [(-1, -g)] + arc(f - g, 0, g, -90, 90, 18) + [(-1, g)]
    u = extrusion(ex + [(z, -x) for z, x in ex[::-1]], -.31, .31, fin=fin).T(ZX); base = revolution([(-.7, 0), (-.7, .50), (.80, .50), (.95, .40), (1.06, .30), (1.15, .215), (1.23, .168), (1.32, .142), (1.32, 0)], 14, fin); bout = extrusion(enveloppe([(0, -.15, .335), (0, 3, .335)], 22), -.6, .6, fin=fin).T(ZY)
    return _usine(u.T(M), [extrusion(dedans, -.8, .8, fin=fin).T(ZX).T(M)], [], [base.T(M), bout.T(M)])


def chape_ressort(M, fin="acier_usine"):
    """Chape avant du tube a ressort : corps tourne plus large vers l'axe, deux joues plates fraisees, bout a pans coupes, col court [C, superpose a steer4_01] ; profondeur de la fente [E]."""
    c = revolution([(-.7, 0), (-.7, .53), (.30, .53), (.93, .485), (1.56, .40), (1.70, .30), (1.79, .17), (1.92, .155), (1.92, 0)], 17, fin, seuil=30); e = E_RESSORT; d = [(-.56, 3), (-.56, -.02), (-.475, -.35), (-.385, -.545), (-.20, -.625)]
    biais = [(-.70, e - .085), (-.34, e), (-.34, e + .3), (-.70, e + .3)]                           # bout des joues aminci en biais : il passe sous le verin a fond de braquage [E]
    return _usine(c.T(M), [_fente(.265, 1.05, .20, fin).T(M)] + [extrusion([(z, s * x) for z, x in biais], -.9, .9, fin=fin).T(ZX).T(M) for s in (1, -1)], [], [extrusion(d + [(-y, z) for y, z in d[::-1]], -e, e, fin=fin).T(ZY).T(M)])


def chape_arriere(M, fin="train_blanc"):
    """Fourche arriere blanche du tube a ressort : joues chanfreinees, collerette entamee par les plats, col, epaulement conique emmanche dans le tube [C, superpose a steer4_11]."""
    e = .47; c = revolution([(1.02, 0), (1.02, .38), (1.10, .455), (1.165, .53), (1.235, .51), (1.40, .395), (1.47, .385), (1.86, .385), (1.93, .412), (2.35, K.RESSORT["r"]), (Z_JOINT, K.RESSORT["r"]), (Z_JOINT, 0)], 17, fin, seuil=30)
    return _usine(c.T(M), [_fente(.27, 1.06, .2, fin).T(M), _trou(.19, fin).T(M)], [_joues(e, .34, .43, .25, 1.16, -.484, .21, fin=fin).T(M)], [_entre_plats(e, 1.20, fin).T(M)])


def axe_chape(e, d=.25, tete=.155, plate=False):
    """Boulon d'articulation d'une chape de demi-largeur e : tete dessus (+x local), ecrou a creneaux goupille dessous."""
    return boulon(2 * e, d, 1.75 * d, tete, "creneaux", "visserie", "cadmium_jaune", tourne_=8, plate=plate).T(repere((e, 0, 0), (-1, 0, 0), UY))


def contre_ecrou(z, plat, h, rf, rt, fin="cadmium_jaune", a=0.0, double=False):
    """Contre-ecrou serre contre le bout d'un tube, avec son frein a languettes (une languette large, ou une fourche de deux) ; le tube commence en z + h."""
    p = six_pans(plat, h, fin=fin, deux_faces=True).T(tra(0, 0, z) @ rot("Z", a)) + rondelle(z + h - .004, rf, .038, 12, fin); L = ((-.255, -.065), (.065, .255)) if double else ((-.105, .105),); l = .46 if double else .31
    for u in L:
        p = p + boite(u, (rt - .004, rt + .034), (0, l), fin=fin).T(tra(0, 0, z + h + .01) @ rot("Z", a))
    return p + boite((-.10, .10), (plat / 2 - .004, plat / 2 + .032), (-.16, .012), fin=fin).T(tra(0, 0, z + h + .012) @ rot("Z", a + 180))


def rivets(r, z, n=4, a0=0.0, d=.10, h=.022, fin="train_blanc"):
    """Tetes de rivets noyees dans la peinture d'un tube d'axe z."""
    q = Piece()
    for k in range(n):
        a = math.radians(a0 + 360 / n * k); u = (math.cos(a), math.sin(a), 0); q = q + revolution([(-.03, 0), (-.03, d), (h * .7, d * .85), (h, 0)], 6, fin, seuil=75).T(repere((r * u[0], r * u[1], z), u))
    return q


def bielle_liaison():
    """Bielle 11002, longueur fixe : tube blanc a bouts retreints, chapes brunes reglables, contre-ecrous freines, rivets sous la peinture."""
    A, B = (np.array(K.bout_liaison(c), float) for c in (1, -1)); ax = np.array(K.dt(0, 1, 0), float); L = float(np.linalg.norm(B - A)); O_ = []; p = Piece()
    for a, b, s in ((A, B, 1), (B, A, -1)):
        M = repere(a, b - a, ax); O_.append(chape_liaison(M)); q = filetage(1.85, 2.40, .25, 8, "acier_nu", .14) + contre_ecrou(2.355, .4375, .16, .265, .225, "acier_nu", -50 if s > 0 else 160) + axe_chape(E_LIAISON) + rivets(.31, 4.09, 4, 25)
        for d in ((-20, 1), (70, 1))[:1] if s > 0 else ((65, 1),):                                # trou d'ecoulement du bout retreint [C]
            u = (math.cos(math.radians(d[0])), math.sin(math.radians(d[0])), 0); q = q + rond(-.02, .010, .034, 7, "acier_phosphate").T(repere((.225 * u[0], .225 * u[1], 3.04), u))
        p = p + q.T(M)
    M = repere(A, B - A, ax); z = 2.548; r1, r2 = .225, .31; pr = [(z, 0), (z, r1), (3.50, r1), (3.56, r1 + .03), (3.64, r2)]; pr = pr + [(L - a, b) for a, b in pr[::-1]]
    return fusionne("DIR_BIELLE_LIAISON", *O_, (p + revolution(pr, 15, "train_blanc", seuil=30).T(M)))


def bielle():
    """Bielle 17000 : du bras exterieur du levier en V au levier-relais ; la rotule avant suit la bielle. Le boulon avant est un axe a tete plate, tete en bas [E] : ecrou en bas, il entrerait dans la peau du capot au-dela de 16 deg de braquage."""
    A, B = np.array(K.BIELLE_DIR_AV, float), np.array(K.RELAIS_B, float); u = (B - A) / np.linalg.norm(B - A); L = float(np.linalg.norm(B - A)); ya = np.array(K.dt(0, 1, 0), float); ya -= (ya @ u) * u; yb = np.array(UY) - u[1] * u; O_ = []; p = Piece()
    for a, d, ax in ((A, u, ya), (B, -u, yb)):
        M = repere(a, d, ax); O_.append(chape_u(M)); p = p + (filetage(1.29, 1.62, .28, 8, "acier_nu", .11) + contre_ecrou(1.57, .625, .22, .345, .285, "cadmium_jaune", 20) + (axe_chape(E_U, .30, .10, plate=True).T(rot("Z", 180)) if a is A else axe_chape(E_U, .30))).T(M)
    M = repere(A, B - A, ya); z = 1.815; pr = [(z, 0), (z, .322), (z + .17, .325), (z + .18, .285), (z + .68, .285), (z + .80, .30)]; pr = pr + [(L - a, b) for a, b in pr[::-1]]
    b = bille(repere(A, ya, u)); return fusionne("DIR_BIELLE", *O_, p + revolution(pr, 14, "train_blanc", seuil=30).T(M) + b)


# ================================================================== 8. levier-relais et son support (repere H)
def relais():
    """Levier-relais 7000 : trois rotules, dessus evide d'une poche a conges, dessous plat ; contours releves sur les deux faces de la piece [C]."""
    P, A, B = (np.array(q, float) for q in (K.RELAIS_P, K.RELAIS_A, K.RELAIS_B)); a, b = A - P, B - P; a, b = np.array([a[0], a[2]]), np.array([b[0], b[2]]); da, db = a - (5.14, 0), b - (3.98, .80); e = E_RELAIS; y = P[1]; dep = lambda d, L: [tuple(np.add(q, d)) for q in L]
    C = arc(0, 0, .766, 97.3, 278.2, 18) + dep(da, [(4.02, -.222), (4.20, -.208), (4.31, -.228), (4.405, -.287), (4.495, -.37), (4.575, -.462)]) + arc(a[0], a[1], .733, -130, 70, 18) + dep((da + db) / 2, [(5.18, .697), (5.03, .70), (4.91, .717), (4.82, .758), (4.75, .825), (4.70, .91)]) + arc(b[0], b[1], .717, 15, 118, 18) + dep(db, [(3.55, 1.37), (3.47, 1.30), (3.38, 1.24), (3.26, 1.195), (3.10, 1.17)])
    PO = [(1.10, .775), (.96, .735), (.85, .66), (.775, .55), (.74, .42), (.80, -.16), (.84, -.29), (.92, -.385), (1.03, -.445), (1.16, -.468), (1.30, -.465)] + dep(db, [(3.10, -.243), (3.25, -.205), (3.38, -.13), (3.475, -.01), (3.51, .13), (3.50, .26), (3.46, .37), (3.39, .50), (3.33, .62), (3.29, .74), (3.25, .84), (3.18, .93), (3.08, .985), (2.95, .998)])
    q = plaque(vers_zx(C), y - e, y + e, .035, [(vers_zx(PO), y - e + .12, .15)], trous=[cercle(c[1], c[0], r - .04, 11) for c, r in (((0, 0), .52), (a, .45), (b, .45))]).T(tra(P[0], 0, P[2]) @ PXZ)
    for c, r, ri, h0, h1 in ((P, .52, .19, 51, 7), (A, .45, .155, 33, 29), (B, .45, .155, 17, 50)):       # azimuts des coups de sertissage releves sur chaque face
        R = tra(*c) @ AXEY; q = q + roulement(R, e, r, ri) + sertissage(R, e, r, 6, h0) + sertissage(R @ rot("X", 180), e, r, 6, h1)
    return lisse(q, 35)


E_RELAIS = .18                                    # demi-epaisseur du levier-relais : bagues interieures saillantes de 0,07 [C]


A_CLOISON = -74.1                                 # face avant de la cloison qui porte le relais


def support_relais():
    """Ferrure du pivot du relais, vissee sur la cloison : semelle en equerre, deux oreilles a bout rond, voile exterieur, gousset [E]."""
    x, y, z = (float(v) for v in K.RELAIS_P); a0, a1 = A_CLOISON + .012, A_CLOISON + .17; zi = a1 - .03; f = "soute_blanc"; MZ = repere(O, (-1.0, 0, 0), UZ)
    p = plaque(adouci([(x - 1.85, y - .80), (x - .92, y - .80), (x - .92, y + .30), (x + .90, y + .30), (x + .90, y + 1.62), (x - 1.85, y + 1.62)], [.2, .12, .15, .2, .2, .2], 30), a0, a1, .025, fin=f, trous=[cercle(u, v, .105, 8) for u, v in _vis_support()]).T(repere(O, UZ, UX))
    for b, y0, y1 in ((.76, y + .262, y + .442), (-.95, y - .442, y - .262)):                     # l'oreille du bas ne touche la semelle que sous le voile : le bout du relais passe la, a fond de braquage
        p = p + plaque(enveloppe([(zi, x - 1.12, 0), (zi, x + b, 0), (z, x, .52), (z, x - 1.02, .10)], 16), y0, y1, .03, fin=f, trous=[cercle(z, x, .20, 12)]).T(PXZ)
    p = p + boite((x - 1.11, x - .94), (y - .43, y + .43), (zi, z + .05), fin=f) + plaque([(zi, y + .42), (z - .50, y + .42), (zi, y + 1.32)], -x - .08, -x + .08, .025, fin=f).T(MZ)
    p = p + extrusion([(zi, y + .43), (a1 + .10, y + .43), (zi, y + .555)], -x - .70, -x + 1.06, fin=f).T(MZ) + extrusion([(zi, x - 1.10), (zi, x - 1.235), (a1 + .10, x - 1.10)], y - .42, y + .42, fin=f).T(PXZ)      # cordons
    return lisse(p, 35)


def _vis_support():
    x, y, _ = K.RELAIS_P; return [(x - 1.55, y + 1.32), (x + .60, y + 1.32), (x - 1.42, y - .52), (x + .60, y + .62)]


def visserie_support():
    """Axe du relais, ecrou dessus pour garder la garde sous la ferrure, et quatre vis de la semelle."""
    P = np.array(K.RELAIS_P, float); p = boulon(.885, .37, .5625, .13, "creneaux", "visserie", "cadmium_jaune", tourne_=5).T(repere(P - (0, .446, 0), (0, 1, 0), UX))
    for i, (u, v) in enumerate(_vis_support()):
        p = p + (six_pans(.375, .13, fin="visserie").T(tra(0, 0, .045) @ rot("Z", 13 * i)) + rondelle(.002, .20, .046)).T(repere((u, v, A_CLOISON + .17), UZ, UX))
    return p


# ================================================================== 9. tube a ressort
A_FIN_TUBE = -97.55                               # axe de la fourche arriere : le tube est raccourci pour tenir dans le volume modelise [E] ; piece reelle : K.PEDALES_LOIN
A_GRAISSEUR = -87.7                               # tete a six pans du graisseur, tournee vers la roue : relevee sur trois images de la video d'un TBM 900 [V]


Z_JOINT = 2.544                                   # de l'axe de la fourche arriere au joint avec le tube [C]


def tube_ressort():
    """Tube a ressort 19000 : chape avant, contre-ecrou et frein a fourche, manchon brun, tige chromee, collier a bague de fond, tube blanc rivete, graisseur et bossage oppose, fourche arriere."""
    A, B = np.array(K.RELAIS_A, float), np.array(K.PEDALES_LOIN, float); d = (B - A) / np.linalg.norm(B - A); up = np.array(UY) - d[1] * d; M = repere(A, d, up); S = K.RESSORT; zc = (S["collier"] - A[2]) / d[2]; zf = (A_FIN_TUBE - A[2]) / d[2]; zt = zf - Z_JOINT; r, rc, rt = S["r"], S["r_collier"], S["r_tige"]
    p = filetage(1.90, 2.18, .31, 8, "acier_usine", .095) + contre_ecrou(2.12, .625, .24, .40, .30, "or_verin", -90, True) + axe_chape(E_RESSORT, .28, .058, True)
    p = p + revolution([(2.362, 0), (2.362, .295), (2.56, .295), (2.72, .325), (2.92, .350), (2.96, rt), (zc - .50, rt), (zc - .50, 0)], 15, "chrome", seuil=20, fins=["acier_chaud"] * 5 + ["chrome"] * 2)
    p = p + revolution([(zc - .55, rc - .20), (zc - .55, rc - .05), (zc - .50, rc), (zc + .47, rc), (zc + .55, rc - .06), (zc + .57, r + .012), (zc + .50, r - .06)], 20, "train_blanc", ferme=True, seuil=30)
    p = p + revolution([(zc - .65, rt + .012), (zc - .65, rc - .09), (zc - .63, rc - .06), (zc - .575, rc - .06), (zc - .575, rc - .11), (zc - .53, rc - .11), (zc - .53, rt + .012)], 15, "mastic_creme", ferme=True, seuil=30, fins=["mastic_creme"] * 3 + ["joint_brun"] * 2 + ["mastic_creme"] * 2)
    p = p + revolution([(zc + .30, 0), (zc + .30, r), (zt - .02, r), (zt, r - .015), (zt, 0)], 20, "train_blanc"); ray = lambda z, a, k=0.0: repere(((r + k) * math.cos(math.radians(a)), (r + k) * math.sin(math.radians(a)), z), (math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
    for z, a in ((zt - .50, 48), (zt - .50, 228), (zt - 1.20, -50), (zt - 1.20, 130)):              # quatre rivets de la fourche arriere, en quinconce [C]
        p = p + revolution([(-.05, 0), (-.05, .105), (.04, .105), (.058, .075), (.058, 0)], 8, "train_blanc").T(ray(z, a))
    zg = (A_GRAISSEUR - A[2]) / d[2]; p = p + (rond(-.06, .035, .30, 11, "train_blanc") + six_pans(.46, .16, fin="train_blanc", z0=.02) + rond(.17, .20, .10, 8, "acier_nu")).T(ray(zg, 90)) + revolution([(-.06, 0), (-.06, .22), (.08, .215), (.08, 0)], 8, "train_blanc", seuil=30).T(ray(zg, 270))
    N = repere(A + d * zf, -d, up)
    for s in (1, -1):                                                                              # bagues de la fourche
        p = p + revolution([(-.03, .165), (-.03, .235), (.013, .235), (.013, .20), (.004, .165)], 11, "train_blanc", ferme=True, fins=["cadmium_jaune", "train_blanc", "train_blanc", "cadmium_jaune", "cadmium_jaune"]).T(np.linalg.inv(M) @ N @ repere((.47 * s, 0, 0), (s, 0, 0), UY))
    return fusionne("DIR_TUBE_RESSORT", chape_ressort(M), chape_arriere(N), p.T(M))


# ================================================================== liste
CHOIX = None                                      # essais : ne construire que les pieces dont le nom contient un de ces textes


def pieces():
    T = []

    def d(f, nom, os_, libelle, ref, eclate, niv=0):
        if CHOIX is None or any(c in nom for c in CHOIX):
            q = f(); q = q if not hasattr(q, "data") else q
            if hasattr(q, "name"):
                q.name = nom
            T.append(dict(p=q, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, niv=niv))
    d(bague_tete, "DIR_BAGUE_TETE", "TOURNANT", "Bague de tête, goupillée sur le tube tournant : elle porte la came de direction", "[C] T700A3250022600, [P]", (0, 7.5, 0))
    d(bouchon_tete, "DIR_BOUCHON_TETE", "TOURNANT", "Bouchon qui ferme le haut du tube tournant, tenu par un écrou goupillé", "[C], niveau [E]", (0, 9.0, 0))
    d(came, "DIR_CAME", "TOURNANT", "Came en fer à cheval : les deux galets poussent son bord arrière pour orienter la roue", "[C] T700A3250013900, place [P], oreille droite mise à fleur du bord arrière et amincie [E]", (0, 11.0, 0))
    d(butee, "DIR_BUTEE", "TOURNANT", "Butée réglable au bout du bras gauche de la came, bloquée par un contre-écrou", "[C]", (0, 11.0, -2.5))
    d(visserie_came, "DIR_VISSERIE_CAME", "TOURNANT", "Vis de la came et leurs traits de peinture rouge, qui montrent si une vis a tourné", "[C]", (0, 13.5, 0), 1)
    for s, c, l in ((1, "G", "gauche"), (-1, "D", "droit")):
        g = "LEVIER_GALET_" + c; x = s * 6.0
        d(lambda s=s: arbre(s), "DIR_ARBRE_" + c, g, "Arbre cannelé " + l + " : il relie le levier à galet, en haut, au levier du bas", "[C] T700A3250005100", (x, 0, -2.0))
        d(lambda s=s: levier_galet(s), "DIR_LEVIER_GALET_" + c, g, "Levier à galet " + l + " : il pousse la came pour tourner la roue", "[C] T700A32500091" + ("09" if s > 0 else "08"), (x, 4.0, -2.0))
        d(lambda s=s: galet(s), "DIR_GALET_" + c, g, "Galet d'acier du levier " + l + ", qui roule sur la came, et son manchon blanc", "[C]", (x, 6.5, -2.0))
        if s > 0:
            d(levier_bas_g, "DIR_LEVIER_BAS_G", g, "Levier bas gauche, entraîné par la bielle de liaison", "[C] T700A3250015000, bras aplati et hauteur des rebords au bout [E]", (x, -4.0, 0))
        else:
            d(levier_v, "DIR_LEVIER_V", g, "Levier en V, en bas de l'arbre droit : la bielle de direction le tourne, il entraîne la bielle de liaison", "[C] T700A3250012000, bras avant et extérieur aplatis [E]", (x, -4.0, 0))
        d(lambda s=s: boulon_galet(s) + boulons_bas(s), "DIR_VISSERIE_" + c, g, "Boulons qui serrent les deux leviers sur les cannelures de l'arbre " + l, "[C]", (x, 0, -5.0), 1)
    d(bielle_liaison, "DIR_BIELLE_LIAISON", "BIELLE_LIAISON", "Bielle de liaison : elle fait tourner ensemble les leviers gauche et droit", "[C] T700A3250011002, largeur hors tout et fente des chapes [E]", (0, -5.0, 5.0))
    d(bielle, "DIR_BIELLE", "BIELLE_DIRECTION", "Bielle de direction, du levier-relais au levier en V, réglable à ses deux bouts", "[C] T700A3250017000, hauteur des joues [E]", (-6.0, -4.0, 0))
    d(relais, "DIR_RELAIS", "LEVIER_RELAIS", "Levier-relais : il renvoie le mouvement des pédales vers la bielle de direction", "[C] T700A3250007000", (0, -6.0, 0))
    d(support_relais, "DIR_SUPPORT_RELAIS", "FIXE", "Ferrure qui tient le pivot du levier-relais sur la cloison", "forme [E]", (-5.0, 0, -3.0))
    d(visserie_support, "DIR_VISSERIE_SUPPORT", "FIXE", "Axe du levier-relais et vis de sa ferrure", "[E]", (-5.0, 3.0, -1.0), 1)
    d(tube_ressort, "DIR_TUBE_RESSORT", "BIELLE_RESSORT", "Tube à ressort : il transmet la poussée des pédales au levier-relais en l'adoucissant", "[C] T700A3250019000 ; longueur, place du graisseur, fente et bout biseauté de la chape avant [E]", (0, -5.0, -6.0))
    d(shimmy_socle, "DIR_SHIMMY_SOCLE", "JAMBE", "Socle fixe de l'amortisseur de battement de la roue (shimmy), vissé sur la jambe", "[C], têtes de vis [E]", (0, 13.0, 4.0))
    d(shimmy_doigt, "DIR_SHIMMY_DOIGT", "TOURNANT", "Plaque à doigt vissée sur la came : elle entraîne l'amortisseur de shimmy", "[C]", (0, 15.0, 0))
    d(shimmy_corps, "DIR_SHIMMY_CORPS", "AMORT_CORPS", "Corps de l'amortisseur de shimmy, qui freine les battements rapides de la roue", "[E]", (0, 17.0, 2.0))
    d(shimmy_tige, "DIR_SHIMMY_TIGE", "AMORT_TIGE", "Tige chromée de l'amortisseur de shimmy, poussée et tirée par le doigt de la came", "[E]", (0, 17.0, -2.0))
    return T
