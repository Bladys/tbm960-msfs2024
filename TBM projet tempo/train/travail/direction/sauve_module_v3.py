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


def moule(f, lo, hi, nom, triangles, fin="train_blanc", pas=.045, zones=(), vif=.035, M=None):
    """fonte.coule avec des aretes nettes ; champ decrit dans T (ou dans le repere de M)."""
    brute = fd.maille

    def nette(f_, lo_, hi_, pas_=.05):
        V, F = brute(f_, lo_, hi_, pas_); return _aretes(f_, V, F, pas_), F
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


# ------------------------------------------------------------------ boulonnerie : axe Z local, piece serree entre z = 0 et z = l, tete en dessous
def rondelle(z, r, e=.05, n=12, fin="visserie"):
    return revolution([(z, 0), (z, r), (z + e, r), (z + e, 0)], n, fin, seuil=20)


def creneaux(z, d, h, fin, n=6):
    """Couronne a creneaux d'un ecrou goupille."""
    r, q = .78 * d, .42 * d; C = []
    for k in range(n):
        a = 360 / n * k; C += [polaire(r, a - 16), polaire(r, a + 16), polaire(q, a + 22), polaire(q, a + 360 / n - 22)]
    return extrusion(C, z, z + h, fin=fin)


def boulon(l, d=.25, plat=None, h=None, ecrou_="creneaux", fin="visserie", fin_e=None, rond=True, tourne_=0.0, fut=True):
    """Boulon complet : tete six pans, rondelles, fut, ecrou a creneaux goupille, ecrou frein, ou rien."""
    plat = plat or 1.75 * d; h = h or .62 * d; e = .05 if rond else 0.0; fe = fin_e or fin; p = six_pans(plat, h, fin=fin).T(tra(0, 0, -e) @ rot("X", 180) @ rot("Z", tourne_))
    if rond:
        p = p + rondelle(-e, .56 * plat * 1.08, e - .004, fin=fin)
    if fut:
        p = p + tige(-e - .02, l + (.0 if ecrou_ else .0), d / 2, 10, fin, .01)
    if ecrou_:
        z = l + (.004 if rond else 0)
        if rond:
            p = p + rondelle(z, .56 * plat * 1.08, .05, fin=fin); z += .05
        if ecrou_ == "creneaux":
            p = p + six_pans(plat, .55 * d, fin=fe).T(tra(0, 0, z) @ rot("Z", 13)) + creneaux(z + .55 * d - .012, d, .40 * d, fe).T(rot("Z", 13)) + tige(z + .5 * d, z + 1.16 * d, .44 * d, 10, fin, .02)
            p = p + tige(-1.02 * d, 1.10 * d, .105 * d, 6, "inox", .01).T(repere((0, 0, z + .76 * d), (math.cos(math.radians(43)), math.sin(math.radians(43)), 0))) + tige(0, .62 * d, .085 * d, 5, "inox", .01).T(repere((1.02 * d * math.cos(math.radians(43)), 1.02 * d * math.sin(math.radians(43)), z + .76 * d), (-.35, .5, -.9)))
        else:
            p = p + six_pans(plat, .62 * d, fin=fe).T(tra(0, 0, z) @ rot("Z", 13)) + revolution([(z + .60 * d, 0), (z + .60 * d, .76 * d), (z + .98 * d, .70 * d), (z + 1.06 * d, .60 * d), (z + 1.06 * d, 0)], 12, fe, seuil=30) + tige(z + d, z + 1.42 * d, .44 * d, 10, fin, .025)
    return p


def filetage(z0, z1, d, n=10, fin="visserie", pas=.085):
    """Tige filetee : gorges visibles, pas elargi pour rester leger."""
    k = max(2, round((z1 - z0) / pas)); q = (z1 - z0) / k; r = d / 2; P = [(z0, 0)]
    for i in range(k):
        P += [(z0 + q * i, r * .84), (z0 + q * (i + .5), r)]
    return revolution(P + [(z1, r * .84), (z1, 0)], n, fin, seuil=70)


def roulement(M, e, re=.46, ri=.17, b=.25, n=18, fin="acier_phosphate"):
    """Roulement a rotule serti : cage noire affleurante, bague interieure saillante. Centre de M, axe Z ; e : demi-epaisseur du levier."""
    a = e + .014; c = e - .012; m = ri + .062
    P = [(-b, ri), (-b, m), (-c, m + .035), (-c, re - .11), (-a, re - .095), (-a, re), (a, re), (a, re - .095), (c, re - .11), (c, m + .035), (b, m), (b, ri)]; f = [fin] * len(P)
    for i in (0, 1, 9, 10, 11):
        f[i] = "acier_usine"
    return revolution(P, n, fin, ferme=True, seuil=25, fins=f).T(M)


def sertissage(M, z, r, n=6, a0=0.0, fin="train_blanc", ouv=26.0, l=.040, h=.014):
    """Coups de sertissage autour d'un roulement : petits arcs releves de la peau du levier."""
    q = Piece()
    for k in range(n):
        a = a0 + 360 / n * k; q = q + extrusion(cercle(0, 0, r + l, 2, a - ouv / 2, a + ouv / 2) + cercle(0, 0, r, 2, a - ouv / 2, a + ouv / 2)[::-1], z - .02, z + h, fin=fin)
    return q.T(M)


def frein(z, r, d, fin="cadmium_jaune", a=0.0):
    """Frein a languettes d'un contre-ecrou : une languette rabattue sur l'ecrou, une dans la rainure du tube."""
    p = rondelle(z, r, .035, 14, fin)
    for b, s in ((0, 1), (180, -1)):
        p = p + boite((r - .03, r + .012), (-.085, .085), (0, .17), fin=fin).T(tra(0, 0, z + (.02 if s > 0 else -.155)) @ rot("Z", a + b))
    return p


# ================================================================== 1. bague de tete et bouchon
TROUS_CAME = [(-1.751, .689), (-1.351, 1.090), (.253, -1.708), (1.695, .271)]        # vis de la came dans la bague (X, Z), releves sur la came et sur la bague [C]
AZIMUTS = [(-1.647, -1.013), (-1.013, 1.647), (1.647, 1.013), (1.013, -1.647)]       # goupilles radiales de la bague dans le tube [C]


def bague_tete():
    """Bague 22600 : couronne blanche, quatre taraudages, quatre goupilles radiales en retrait et leurs vis d'arret ; dessous en aluminium nu."""
    B = K.DIR_BAGUE; (y0, y1), r, ri = B["y"], B["r"], B["r_int"]; y1 -= .012; n = 44
    prof = [(y0, ri), (y0, 1.80), (y0, r - .08), (y0 + .08, r), (y1 - .03, r), (y1, r - .03), (y1, ri + .02), (y1 - .02, ri)]; ob = objet(revolution(prof, n, "train_blanc", ferme=True, fins=["alu_brut"] + ["train_blanc"] * 7).T(K.T2H @ AXEY), "DIR_BAGUE_TETE"); C = []
    for x, z in TROUS_CAME:
        C.append(objet(revolution([(y1 - .42, 0), (y1 - .40, .122), (y1 - .02, .122), (y1 + .01, .15), (y1 + .05, .15), (y1 + .05, 0)], 12, "acier_usine").T(K.T2H @ vert(x, z)), "c"))
    for x, z in AZIMUTS:
        d = np.array([x, 0, z]) / math.hypot(x, z); C.append(objet(revolution([(r - .075, 0), (r - .075, .185), (r - .02, .195), (r + .06, .205), (r + .06, 0)], 16, "train_blanc", fins=["acier_usine"] + ["train_blanc"] * 3).T(K.T2H @ repere((0, (y0 + y1) / 2, 0), d, UY)), "c"))
        C.append(objet(tige(y1 - .09, y1 + .05, .06, 8, "acier_phosphate", 0.0).T(K.T2H @ vert(x, z)), "c"))
    booleen(ob, C); jette(*C); nettoie(ob); return ob


def bouchon_tete():
    """Bouchon du tube tournant : disque blanc, joint, ecrou dore a creneaux sur le tirant de l'amortisseur."""
    y = K.TUBE_TOURNANT["y"][1]; p = revolution([(y - .10, 0), (y - .10, .770), (y + .055, .770), (y + .085, .735), (y + .085, .42), (y + .070, .40), (y + .070, 0)], 32, "train_blanc")
    p = p + revolution([(y - .02, .755), (y - .02, .792), (y + .012, .800), (y + .034, .792), (y + .034, .755)], 32, "joint_brun", ferme=True, seuil=60)
    p = p + rondelle(y + .066, .33, .045, 16, "or_verin") + six_pans(.50, .13, fin="or_verin").T(tra(0, 0, y + .108)) + creneaux(y + .232, .27, .085, "or_verin") + tige(y + .20, y + .36, .115, 10, "acier_usine", .02)
    p = p + tige(-.27, .27, .025, 6, "inox", .01).T(repere((0, 0, y + .275), (math.cos(math.radians(30)), math.sin(math.radians(30)), 0)))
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


# oreilles pendantes : (signe, |X| du trou, Y du trou, debut et fin en Z depuis le bord arriere) ; la gauche est en retrait, la droite deborde en arriere [C]
OREILLES = [(1, 4.665, 29.15, .26, .55), (-1, 4.635, 29.135, -.13, .16)]


def came():
    D = K.DIR_CAME; y0, y1 = D["y"]; z, dx = D["z_ar"], D["x_oreille"] - 4.90; C, g, d = contour_came(); av, po = _recale(); C = vers_zx(C)
    f = prisme(C, PXZ, y0, y1, .035); trous = [cylindre((x, y0 - .3, zz), (x, y1 + .3, zz), .168 if i < 2 else .150, 0) for i, (x, zz) in enumerate(TROUS_CAME)]
    for s, xt, yb, za, zb in OREILLES:                                                        # flanc interieur oblique, pied fondu dans le bras
        xt += dx; r = .27; P = [(s * x, y) for x, y in [(xt + r, y0 + .12), (xt + r, yb)] + arc(xt, yb, r, 0, -168, 6)[1:] + [(xt - .335, 29.42), (xt - .47, 29.76), (xt - .60, y0 + .02), (xt - .60, y0 + .12)]]
        f = union(f, prisme(P, repere(O, UZ, UX), z + za, z + zb, .035), r=.13); trous.append(cylindre((s * xt, yb, z - .6), (s * xt, yb, z + .9), .14, 0))
        if s < 0:
            trous.append(cylindre((s * xt, yb, z - .6), (s * xt, yb, z + za + .05), .195, 0))
    poches = [prisme(vers_zx(courbe([po(p) for p in P], 2)), PXZ, y0 - .3, y0 + .165, .07) for P in (_POCHE_G, _POCHE_D)]
    poches += [prisme(vers_zx(secteur(1.462, 1.985, a, b, .19)), PXZ, y0 - .3, y0 + .165, .07) for a, b in ((321.5, 357.3), (291.5, 314.8), (231, 265.5), (177.7, 221.5))]
    o = moule(moins(moins(f, *poches, r=.02), *trous), (-5.1, 28.8, -2.2), (5.1, 30.3, 1.6), "DIR_CAME", 2700, pas=.042)
    # bandes sombres du bord avant, la ou les bras viennent se poser sur les toles de recentrage, train rentre [C]
    b = Piece()
    for s, L in ((1, g), (-1, d)):
        q = np.array(sorted([p for p in L if 2.8 < s * p[0]], key=lambda p: s * p[0])); q[-1, 1] = min(q[-1, 1], q[-1, 1]); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); n *= np.sign(n[:, 1:])
        b = b + extrusion([tuple(p) for p in vers_zx(q + n * .012)] + [tuple(p) for p in vers_zx(q - n * .03)][::-1], y0 + .022, y1 - .022, fin="gris_boitier").T(PXZ)
    return fusionne("DIR_CAME", o, b.T(K.T2H))


def butee():
    """Boulon de butee de l'oreille gauche, tete ronde a six pans vers l'arriere, contre-ecrou ; bague vide dans l'oreille droite [C]."""
    z, dx = K.DIR_CAME["z_ar"], K.DIR_CAME["x_oreille"] - 4.90; f = "acier_nu"; (_, xg, yg, za, zb), (_, xd, yd, zc, ze) = OREILLES
    M = repere((xg + dx, yg, z + za), (0, 0, -1), UX); p = six_pans(.40, .13, fin=f, deux_faces=True).T(tra(0, 0, .006) @ rot("Z", 10)) + filetage(.12, .50, .235, 10, f, .076) + tige(za - zb - .05, .14, .117, 10, f, .03)
    p = p + revolution([(.48, 0), (.48, .15), (.53, .16), (.53, 0)], 10, f) + six_pans(.375, .25, fin=f).T(tra(0, 0, .525) @ rot("Z", 10)) + revolution([(.76, 0), (.76, .180), (.83, .165), (.885, .115), (.905, 0)], 10, f, seuil=60)
    q = revolution([(zc - ze + .02, .105), (zc - ze + .02, .15), (-.055, .15), (-.055, .185), (.0, .185), (.012, .175), (.012, .125), (-.01, .105)], 14, "visserie", ferme=True)
    return (p.T(M) + q.T(repere((-xd - dx, yd, z + zc), (0, 0, -1), UX))).T(K.T2H)


TRAITS = [((.66, -1.56), -26.0), ((2.03, .345), 4.0)]                                          # traits rouges de freinage sur la came : centre (X, Z), direction depuis X vers -Z [C]


def visserie_came():
    """Quatre vis de la came : deux au fer a cheval, deux a travers la plaque a doigt ; traits de peinture rouge."""
    y = K.DIR_CAME["y"][1]; p = Piece()
    for i, (x, z) in enumerate(TROUS_CAME):
        yh = y + (EP_DOIGT if i < 2 else 0.0); p = p + (six_pans(.4375 if i > 1 else .375, .15 if i > 1 else .11, fin="visserie").T(tra(0, 0, .046) @ rot("Z", 17 * i)) + rondelle(.002, .26 if i > 1 else .20, .05) + tige(-.60 - (EP_DOIGT if i < 2 else 0), .03, .12, 10, "visserie", .03)).T(vert(x, z, yh))
    for (x, z), a in TRAITS:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); p = p + boite((-.125, .125), (-.024, .024), (-.02, .008), fin="rouge_vif").T(vert(x, z, y, a))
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
    """Embase triangulaire vissee sur la bride du corps, axe etage a gorge et tete."""
    x, ya, z = K.AMORT["fixe"]; y = Y_BRIDE + .012; C = enveloppe([(b, a, .275) for a, b in TROUS_BRIDE], 18)
    o = objet((bloc(C, y, y + .28, .03, "acier_nu", bas=.02).T(tra(x, 0, z) @ PXZ)).T(K.T2H), "s"); T = [objet(tige(y - .1, y + .4, .10, 10, "acier_nu", 0).T(K.T2H @ vert(x + a, z + b)), "t") for a, b in TROUS_BRIDE]
    T += [objet(tige(y + .20, y + .4, .20, 14, "acier_usine", 0).T(K.T2H @ vert(x + a, z + b)), "t") for a, b in TROUS_BRIDE[1:2]]; booleen(o, T); jette(*T); nettoie(o)
    h = y + .28; P = [(h - .02, 0), (h - .02, .50), (h + .025, .49), (h + .05, .31), (h + .09, .265), (ya - .60, .265), (ya - .60 + .02, .262), (ya - .24, .215), (ya - .235, .210), (ya + .235, .210), (ya + .25, .20), (ya + .25, .145), (ya + .335, .145), (ya + .335, .20), (ya + .35, .215), (ya + .425, .215), (ya + .44, .195), (ya + .44, 0)]
    F = ["acier_nu"] * 6 + ["mastic_creme"] * 2 + ["acier_poli"] * 2 + ["acier_nu"] + ["cadmium_jaune"] * 2 + ["acier_usine"] * 4
    a = revolution(P, 20, "acier_nu", seuil=30, fins=F[:len(P) - 1]).T(K.T2H @ vert(x, z)); return fusionne("DIR_SHIMMY_SOCLE", o, a)


def shimmy_doigt():
    """Plaque d'acier a deux bagues emmanchees dans le pied droit de la came, doigt court vers le haut."""
    y = K.DIR_CAME["y"][1] + .012; ym = K.AMORT["mobile"][1]; m = (K.AMORT["mobile"][0], K.AMORT["mobile"][2]); C = enveloppe([(z, x, .33) for x, z in (TROUS_CAME[0], TROUS_CAME[1], m)], 24); e = EP_DOIGT - .012
    p = bloc(C, y, y + e, .025, "acier_chaud", bas=.02).T(PXZ); h = y + e
    p = p + revolution([(h - .02, 0), (h - .02, .30), (h + .06, .30), (h + .075, .285), (h + .13, .262), (h + .175, .215), (h + .20, .172), (ym + .33, .172), (ym + .36, .14), (ym + .36, 0)], 20, "acier_chaud", seuil=40, fins=["acier_chaud"] * 6 + ["acier_poli"] * 3).T(vert(*m))
    for x, z in TROUS_CAME[:2]:
        p = p + revolution([(y - .19, 0), (y - .19, .160), (y + .03, .160), (y + .03, 0)], 14, "acier_usine").T(vert(x, z)) + revolution([(h - .02, 0), (h - .02, .195), (h + .012, .19), (h + .012, 0)], 14, "acier_usine").T(vert(x, z))
    return p.T(K.T2H)


def _axe_shimmy(k):
    """Repere pose sur l'axe fixe ou le doigt, z local vers l'autre bout, x local vers le haut."""
    a, m = (np.array(K.AMORT[i], float) for i in ("fixe", "mobile")); return repere(a, m - a, UY) if k == "fixe" else repere(m, a - m, UY)


def shimmy_corps():
    """Corps de l'amortisseur : oeil a rotule sur l'axe fixe, cylindre anodise, bouts visses [E]."""
    L0, L1, L = _longueurs(); f = L0 - .42; p = _oeil(.215) + revolution([(.24, 0), (.24, .135), (.36, .150), (.44, .235), (.47, .245), (.52, .245), (.53, .30), (.56, .318), (f - .32, .318), (f - .30, .29), (f - .27, .29), (f - .25, .318), (f - .05, .318), (f - .02, .30), (f - .02, .17), (f, .16), (f, 0)], 24, "anodise_gris", seuil=30, fins=["acier_usine"] * 5 + ["alu_brut"] * 1 + ["anodise_gris"] * 2 + ["alu_brut"] * 5 + ["alu_brut"] * 1 + ["acier_usine"] * 2)
    return p.T(K.T2H @ _axe_shimmy("fixe"))


def _oeil(ra):
    """Oeil a rotule : anneau et bille traversee par l'axe (axe de l'oeil = x local)."""
    M = repere(O, UX, UZ); return (revolution([(-.13, ra + .035), (-.13, .285), (-.11, .305), (.11, .305), (.13, .285), (.13, ra + .035)], 20, "acier_usine", ferme=True) + revolution([(-.17, ra + .008), (-.17, ra + .03), (-.08, ra + .058), (.08, ra + .058), (.17, ra + .03), (.17, ra + .008)], 20, "bronze", ferme=True, seuil=50)).T(M)


def shimmy_tige():
    """Tige de l'amortisseur et son oeil, monte sur le doigt ; reste engagee dans le corps en extension [E]."""
    L0, L1, L = _longueurs(); lt = L1 - (L0 - .42) + .34; p = _oeil(.18) + revolution([(.25, 0), (.25, .13), (.30, .145), (.42, .145), (.43, .115), (.44, .112), (lt - .02, .112), (lt, .09), (lt, 0)], 16, "chrome", seuil=30, fins=["acier_usine"] * 4 + ["chrome"] * 4) + six_pans(.31, .10, fin="acier_usine", deux_faces=True).T(tra(0, 0, .33))
    return p.T(K.T2H @ _axe_shimmy("mobile"))


# ================================================================== 3. arbres canneles
def arbre(s):
    """Arbre 5100 : quatre trains de cannelures, deux gorges pour les boulons de serrage, deux portees rectifiees, corps mat."""
    p = revolution([(0, 0), (0, .21), (.025, .235), (1.27, .235), (1.30, RA), (1.91, RA), (1.92, RA - .014), (2.05, RA - .014), (2.06, RA - .007), (4.50, RA - .007), (4.515, RA - .02), (4.54, RA), (5.17, RA), (5.20, .235), (6.375, .235), (6.40, .21), (6.40, 0)], 16, "acier_usine",
                   fins=["acier_usine"] * 4 + ["acier_poli"] + ["acier_phosphate"] * 3 + ["acier_nu"] + ["acier_phosphate"] * 2 + ["acier_poli"] + ["acier_usine"] * 4)
    n = 28; C = []
    for k in range(n):
        C += [polaire(RA - .004, 360 / n * k), polaire(.277, 360 / n * (k + .5))]
    for a, b in ((.018, .46), (.65, 1.262), (5.21, 5.80), (6.01, 6.382)):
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
    bras = prisme(v(BRAS_GALET), M, T0 - .625, T0 - .175, .14); bos = cylindre(L(gx, gz, 30.447), L(gx, gz, T0 - .026), .375, .025); f = union(moy, bras, r=.15); f = union(f, bos, r=.17)
    f = moins(f, cylindre(L(gx, gz, T0 - .026), L(gx, gz, T0 + 1), .60, 0))                    # rien ne depasse le plan de joint du manchon
    d = repere(L(0, 0, (y0 + y1) / 2), UY, axe_w); f = moins(f, cylindre(L(0, 0, 30), L(0, 0, 32), .317, 0), place(pave(tra(.6, 0, 0), 1.2, .060, 1.4, 0), d), cylindre(B(-1, yb), B(1, yb), .128, 0)); f = moins(f, cylindre(B(T_ECROU, yb), B(1.1, yb), .30, .02), r=.02)
    if s < 0:
        f = miroir(f)
    lo, hi = (3.0, 30.2, -2.0), (8.2, 31.5, .6); o = moule(f, lo if s > 0 else (-8.2, 30.2, -2.0), hi if s > 0 else (-3.0, 31.5, .6), "g", 1500, pas=.042, vif=.03)
    return fusionne("DIR_LEVIER_GALET_G" if s > 0 else "DIR_LEVIER_GALET_D", o, relief(s))


def texte(t, h, ep=.05, res=1):
    """Texte en volume ferme, centre, hauteur de capitale h, epaisseur ep, dans le plan XY (police de Blender)."""
    c = bpy.data.curves.new("t", "FONT"); c.body = t; c.size = h / .70; c.resolution_u = res; c.extrude = ep / 2; c.align_x = "CENTER"; c.align_y = "CENTER"; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_limit(bm, angle_limit=.02, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update(); V = [v.co[:] for v in bm.verts]; F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); bpy.data.meshes.remove(me); V = np.array(V); p = Piece()
    return p.ajoute(V, F, [[(float(V[i][0]) + 5, float(V[i][1] + V[i][2])) for i in f] for f in F], "train_blanc")


def relief(s):
    """Marques de forge en relief : reference et indice sur la premiere ligne, date sur la seconde."""
    M = _repere_galet(); y = T0 - .175; q = Piece(); N = np.eye(4) if s > 0 else np.diag([-1.0, 1, 1, 1])      # a droite : meme texte lisible, place en miroir
    for t, u, v, h, l in (("A3250009", 1.486, -.435, .135, .90), ("109" if s > 0 else "108", 2.63, -.445, .135, .265), ("2024 B", 1.40, -.08, .135, .64)):
        p = texte(t, h); x = [k[0] for k in p.v]; q = q + p.T(N @ M @ tra(u, -v, y - .009) @ np.diag([l / (max(x) - min(x)) * s, 1.0, 1, 1]))
    return q.T(K.T2H)


def galet(s):
    """Manchon blanc creux au-dessus du bossage, axe, galet brun a levre, rondelle, ecrou a creneaux et sa goupille."""
    G = K.DIR_GALET; y0, y1 = G["y"]; r = G["r"]; yj = T0 - .026; h = 33.18; f = "acier_chaud"
    p = revolution([(yj + .008, 0), (yj + .008, .365), (yj + .018, .375), (h - .02, .375), (h, .36), (h, .345), (h - .02, .333), (h - .60, .333), (h - .60, 0)], 24, "train_blanc", fins=["train_blanc"] * 7 + ["alu_brut"])
    p = p + revolution([(y1 + .022, 0), (y1 + .022, .23), (y1 - .004, .23), (y1 - .004, 0)], 14, "acier_phosphate") + revolution([(y0, 0), (y0, r - .03), (y0 + .015, r + .012), (y0 + .05, r + .012), (y0 + .062, r - .01), (y0 + .075, r - .028), (y0 + .09, r - .012), (y0 + .11, r), (y1 - .025, r), (y1, r - .02), (y1, 0)], 28, f, seuil=30, fins=["acier_nu"] * 4 + ["acier_phosphate"] * 2 + [f] * 4)
    e = rondelle(.004, .25, .04, 14, "acier_nu") + six_pans(.40, .13, fin="acier_nu").T(tra(0, 0, .04) @ rot("Z", 11)) + creneaux(.158, .235, .10, "acier_nu").T(rot("Z", 11)) + tige(.1, .30, .095, 10, "acier_usine", .02) + tige(-.20, .20, .024, 6, "inox", .01).T(repere((0, 0, .215), (math.cos(math.radians(41)), math.sin(math.radians(41)), 0)))
    return (p.T(vert(s * G["x"], G["z"])) + e.T(repere((s * G["x"], y0, G["z"]), (0, -1, 0), UX))).T(K.T2H)


def boulon_galet(s):
    M = _repere_galet(); cb, sb = math.cos(AXE_BOULON), math.sin(AXE_BOULON); d = M[:3, :3] @ np.array([cb, -sb, 0]); p = (M @ (-.36 * sb + T_TETE * cb, -(.36 * cb + T_TETE * sb), T0 - .37, 1))[:3]; q = boulon(T_ECROU - T_TETE, .25, .4375, .16, "frein", "cadmium_jaune", "acier_phosphate", tourne_=12).T(repere(p, d, UY))
    return q.T(K.T2H) if s > 0 else q.T(K.T2H @ np.diag([-1.0, 1, 1, 1]))


# ================================================================== 5. leviers du bas (15000 a gauche, 12000 en V a droite)
YB0, YB1, YL = YA0, YA0 + 1.28, K.DIR_LIAISON["y"]                                              # moyeux : cannelures du bas de l'arbre
Y_REBORD = K.PIVOT_T[1] - K.PALIER["r"] - .05     # dessous de l'anneau de tourillon, moins le jeu : les rebords passent dessous
YBOUL = YA0 + .555                                # axe des boulons de serrage, dans la gorge de l'arbre [C]


def _rampe(p, a, d, y0, pente):
    """Demi-espace sous un plan incline : passe a la hauteur y0 au point (x, z) = a et monte de `pente` par pouce dans la direction d."""
    d = np.array([d[0], 0, d[1]], float); d /= np.linalg.norm(d); return plan((a[0], y0, a[1]), np.array([0, 1.0, 0]) - pente * d) if p > 0 else plan((a[0], y0, a[1]), -(np.array([0, 1.0, 0]) - pente * d))


def levier_bas_g():
    """Levier 15000 : moyeu carre fendu, bras en sifflet evide par le dessus, bout plat a rotule sertie."""
    x, z, b = XA, ZA, K.DIR_LIAISON["bras"]; M = tra(x, 0, z) @ PXZ; P = lambda u, w, y: (x + w, y, z + u); y0, y1 = YL - .19, YL + .19; u1 = 3.75; h = 2.24
    moy = prisme(rect(1.48, 1.50, .05, .02, 0), M, YB0, YB1, .035)
    plan_ = enveloppe([(b, 0, .70), (.3, -.73, .01), (.3, .73, .01)], 48); haut = union(_rampe(1, (x, z + .76), (0, 1), YB1, (Y_REBORD - YB1) / (h - .76)), plan(P(0, 0, Y_REBORD), UY), r=.10); bas = union(_rampe(-1, (x, z + .80), (0, 1), YB0, (y0 - YB0) / (u1 - .80)), plan(P(0, 0, y0), (0, -1, 0)))
    bras = inter(prisme(plan_, M, YB0, YB1, .03), haut, bas, r=.03); bras = moins(bras, prisme(enveloppe([(b, 0, .80), (6, 0, .8)], 40), M, y1, 27, 0))
    fond = (y0 - YB0) / (u1 - .80); poche = inter(prisme(rect(2.47, 1.06, .25, 2.275, 0), M, YB0, 27, .02), _rampe(-1, (x, z + .80), (0, 1), YB0 + .17, fond), r=.16)
    f = moins(union(moy, bras, r=.0), poche, r=.025); f = moins(f, cylindre(P(0, 0, 24), P(0, 0, 27), .317, 0), pave(tra(x, 25.7, z - .6) , .10, 2.0, 1.0, 0), cylindre(P(-.36, -1, YBOUL), P(-.36, 1, YBOUL), .128, 0), cylindre(P(b, 0, 25), P(b, 0, 26.2), .455, 0))
    o = moule(f, (x - .85, YB0 - .05, z - .85), (x + .85, YB1 + .05, z + b + .8), "g", 1500, pas=.042, vif=.03); R = tra(x, YL, z + b) @ AXEY
    return fusionne("DIR_LEVIER_BAS_G", o, (roulement(R, .19) + sertissage(R, .19, .465, 6, 15) + sertissage(R @ rot("X", 180), .19, .465, 6, 15)).T(K.T2H))


# contour du levier en V vu de dessus, (X, Z) autour de l'arbre droit [C]
_MOY_V = [(.64, -.383), (.975, -.21), (.96, .045), (.826, .24), (.70, .505), (.505, .66), (.49, .80), (.53, .95), (-.885, .95), (-.86, .60), (-.90, -.10), (-.62, -.92)]
_BRAS_AV = [(.35, .30), (.49, .80), (.53, .95), (.17, 2.27), (.08, 2.82), (-.09, 3.36), (-.03, 3.57), (.10, 3.78), (-1.40, 3.95), (-1.55, 3.50), (-1.54, 3.36), (-1.48, 3.17), (-1.33, 2.73), (-1.08, 1.77), (-.885, .82), (-.84, .50), (-.50, .20)]
_BOUT_AV = [(-.06, 3.50), (-.03, 3.57), (.16, 3.77), (.45, 3.97)]
_POCHE_AV = [(.28, 1.10), (-.19, 2.93), (-.39, 3.16), (-.63, 3.15), (-1.18, 2.76), (-1.03, 2.02), (-.69, .87), (-.505, .63), (-.20, .62), (.27, .90)]


FENTE_V = (.82, .5724)                            # direction de la fente du moyeu en V, (X, Z) [C]


def levier_v():
    """Levier 12000 : moyeu fendu commun, bras arriere-exterieur plat dessus et evide dessous, bras avant evide dessus, au bout decroche par deux rampes obliques."""
    x, z = -XA, ZA; M = tra(x, 0, z) @ PXZ; b, b2, y2 = K.DIR_LIAISON["bras"], K.DIR_V2["bras"], K.DIR_V2["y"]; a2 = math.radians(90 + K.DIR_V2["angle"]); d2 = np.array([math.cos(a2), math.sin(a2)]); n2 = np.array([-d2[1], d2[0]]); P = lambda p, y: (x + p[0], y, z + p[1]); C = lambda L: [(q[1], q[0]) for q in L]
    e2, e1 = .14, .165; t = lambda u, w: d2 * u + n2 * w
    moy = prisme(adouci(C(_MOY_V), .05, 30), M, YB0, YB1, .035)
    # bras vers la bielle : dessus a fleur du moyeu, biseau, bout plat ; dessous en sifflet
    c2 = d2 * b2; p2 = enveloppe([(c2[1], c2[0], .645)] + [(q[1], q[0], .01) for q in (t(.2, .655), t(.2, -.655))], 48); bi = (y2 + e2 - YB1) / .30; bas = (y2 - e2 - YB0) / (3.45 - .75)
    v2 = inter(prisme(p2, M, YB0, YB1, .035), union(_rampe(1, P(t(3.10, 0), 0)[::2], d2, YB1, bi), plan(P((0, 0), y2 + e2), UY)), union(_rampe(-1, P(t(.75, 0), 0)[::2], d2, YB0, bas), plan(P((0, 0), y2 - e2), (0, -1, 0))), r=.03)
    v2 = moins(v2, prisme([(q[1], q[0]) for q in (t(3.42, -1), t(6, -1), t(6, 1), t(3.42, 1))], M, 24, y2 - e2, 0)); A2 = np.eye(4); A2[:3, 0], A2[:3, 1], A2[:3, 2], A2[:3, 3] = (d2[0], 0, d2[1]), np.cross(UY, (d2[0], 0, d2[1])), UY, (x, 0, z)
    po2 = inter(prisme(rect(2.24, 1.00, .24, 2.10, 0), A2, 24, YB1, .02), plan(P((0, 0), YB1 - .17), UY), r=.15)
    # bras avant : rebords sous l'anneau de tourillon, dessous releve, bout decroche vers le bas
    dv = np.array([-.26, 1.0]) / math.hypot(.26, 1); haut = union(_rampe(1, (x + .1, z + .86), dv, YB1, (Y_REBORD - YB1) / 1.42), plan(P((0, 0), Y_REBORD), UY), r=.08); yd = YL - e1 + .115; des = union(_rampe(-1, (x + .1, z + .80), dv, YB0, (yd - YB0) / 1.55), plan(P((0, 0), yd), (0, -1, 0)), r=.08)
    lob = arc(0, b, .70, -49, 122, 10); av = inter(prisme(adouci(C(_BRAS_AV), .06, 30), M, YB0, YB1, .035), haut, des, r=.03)
    no = np.array([-.587, .81]); q0 = np.array([-.25, 3.50]); fin_ = q0 + no * .34                                                # le decrochement part du bord interieur et recule vers le bord exterieur
    bout = prisme(C(_BOUT_AV + lob + [(-.91, 4.716), (-1.55, 3.50), (-1.54, 3.10), (fin_[0] - .81 * .95, fin_[1] - .587 * .95), tuple(fin_), (-.25, 3.60)]), M, YL - e1, YL + e1, .03)
    haut_bout = prisme(C([(-.25, 3.60), (-.846, 3.168), (-1.11, 3.219), (-1.36, 3.525), (-1.7, 4.2), (-1.2, 5.6), (1.2, 5.6), (1.0, 3.6)]), M, 24, 28, 0)
    av = moins(av, inter(_rampe(-1, P(q0, 0)[::2], no, Y_REBORD, (YL + e1 - Y_REBORD) / .55), plan(P((0, 0), YL + e1), (0, -1, 0)), haut_bout))
    cale = inter(prisme(adouci(C(_BRAS_AV), .06, 30), M, YB0, YB1, .035), plan(P((0, 0), YL), UY), _rampe(-1, P(q0 - no * .10, 0)[::2], no, yd, (YL - e1 - yd) / .42), plan(P((0, 0), YL - e1), (0, -1, 0)), r=.02)
    po = inter(prisme(adouci(C(_POCHE_AV), [.25, .30, .16, .16, .25, .3, .25, .16, .16, .25], 18), M, YB0, 27, .02), union(_rampe(-1, (x + .1, z + .80), dv, YB0 + .15, (yd - YB0) / 1.55), plan(P((0, 0), yd + .13), (0, -1, 0)), r=.08), r=.11)
    f = union(moy, v2, av, bout, cale, r=.03); f = moins(f, po, po2, r=.025); fe = np.array(FENTE_V); fx = np.cross(UY, (fe[0], 0, fe[1])); Mf = np.eye(4); Mf[:3, 0], Mf[:3, 1], Mf[:3, 2], Mf[:3, 3] = (fe[0], 0, fe[1]), fx, UY, (x + .60 * fe[0], 25.7, z + .60 * fe[1])
    ba = np.array([-fe[1], fe[0]]); bc = fe * .36; f = moins(f, cylindre(P((0, 0), 24), P((0, 0), 27), .317, 0), pave(Mf, 1.05, .10, 2.0, 0), cylindre(P(bc - ba * 1.4, YBOUL), P(bc + ba * 1.0, YBOUL), .128, 0), cylindre(P(bc - ba * .67, YBOUL), P(bc - ba * 1.6, YBOUL), .30, .02), cylindre(P(bc + ba * .84, YBOUL), P(bc + ba * 1.30, YBOUL), .29, .02), cylindre(P((0, b), 24), P((0, b), 27), .455, 0), cylindre(P(c2, 24), P(c2, 27), .425, 0))
    o = moule(f, (x - 4.6, YB0 - .05, z - 3.0), (x + 1.15, YB1 + .05, z + b + .8), "g", 2400, pas=.045, vif=.03); R1 = tra(x, YL, z + b) @ AXEY; R2 = tra(x + c2[0], y2, z + c2[1]) @ AXEY
    return fusionne("DIR_LEVIER_V", o, (roulement(R1, e1) + sertissage(R1, e1, .465, 6, 15) + sertissage(R1 @ rot("X", 180), e1, .465, 6, 15) + cage(R2, e2, .43) + sertissage(R2, e2, .435, 6, 10) + sertissage(R2 @ rot("X", 180), e2, .435, 6, 10)).T(K.T2H))


def cage(M, e, re):
    """Bague exterieure d'une rotule dont la bille suit la bielle."""
    a = e + .014; return revolution([(-a, .335), (-a, re), (a, re), (a, .335), (e * .45, .312), (-e * .45, .312)], 20, "acier_phosphate", ferme=True, seuil=25).T(M)


def bille(M, l=.25, r=.300, ri=.115):
    """Bille et manchon de rotule."""
    z = .20; k = math.sqrt(r * r - z * z); return revolution([(-l, ri), (-l, .175), (-z, .185), (-z, k), (-.10, math.sqrt(r * r - .01)), (0, r), (.10, math.sqrt(r * r - .01)), (z, k), (z, .185), (l, .175), (l, ri)], 20, "acier_usine", ferme=True, seuil=40).T(M)


def boulons_bas(s):
    """Boulon de serrage du levier du bas : tete claire, rondelles, ecrou frein sombre."""
    if s > 0:
        return boulon(1.50, .25, .4375, .155, "frein", "visserie", "acier_phosphate", tourne_=9).T(K.T2H @ repere((XA + .75, YBOUL, ZA - .36), (-1, 0, 0), UY))
    fe = np.array(FENTE_V); ba = np.array([-fe[1], fe[0]]); c = fe * .36 - ba * .67; return boulon(1.51, .25, .4375, .155, "frein", "acier_phosphate", "acier_phosphate", tourne_=9).T(K.T2H @ repere((-XA + c[0], YBOUL, ZA + c[1]), (ba[0], 0, ba[1]), UY))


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


def chape_liaison(M, fin="acier_chaud"):
    """Chape longue de la bielle 11002 : joues a section octogonale, corps rond, col en cloche [C]."""
    h, e, g, f = .365, .42, .26, 1.27; oct_ = [(e, -h + .17), (e, h - .17), (e - .16, h), (-e + .16, h), (-e, h - .17), (-e, -h + .17), (-e + .16, -h), (e - .16, -h)]
    corps = revolution([(1.08, 0), (1.08, .40), (1.22, .44), (1.38, .50), (1.50, .495), (1.58, .455), (1.68, .36), (1.80, .265), (1.90, .215), (1.98, .185), (1.98, 0)], 24, fin, seuil=40)
    fente = extrusion(adouci([(-1, -g), (f, -g), (f, g), (-1, g)], [0, .13, .13, 0], 30), -.8, .8, fin=fin).T(ZX); trou = tige(-1, 1, .125, 14, fin, 0).T(repere(O, UX, UY)); bout = extrusion(enveloppe([(0, 0, .40), (0, 3, .40)], 32), -.6, .6, fin=fin).T(ZY)
    return _usine(extrusion(oct_, -.5, 1.30, fin=fin).T(M), [fente.T(M), trou.T(M)], [corps.T(M)], [bout.T(M)])


def chape_u(M, fin="acier_phosphate"):
    """Etrier en U de la bielle 17000 : joues fines effilees, fond rond, base conique [C] ; hauteur des joues [E]."""
    g = .28; f = 1.0; ex = [(-.42, .345), (-.42, .285)]; ex = [(-.45, .355), (.10, .385), (.72, .415), (.95, .40), (1.12, .33), (1.25, .20), (1.36, .155)]
    dehors = ex + [(z, -x) for z, x in ex[::-1]]; dedans = [(-1, -g)] + arc(f - g, 0, g, -90, 90, 15) + [(-1, g)]
    u = extrusion(dehors, -.31, .31, fin=fin).T(ZX); base = revolution([(-.6, 0), (-.6, .56), (.90, .56), (1.05, .44), (1.25, .21), (1.37, .155), (1.37, 0)], 24, fin); bout = extrusion(enveloppe([(0, 0, .335), (0, 3, .335)], 28), -.6, .6, fin=fin).T(ZY)
    return _usine(u.T(M), [extrusion(dedans, -.8, .8, fin=fin).T(ZX).T(M), tige(-1, 1, .125, 14, fin, 0).T(repere(O, UX, UY)).T(M)], [], [base.T(M), bout.T(M)])


def chape_ressort(M, fin="acier_usine"):
    """Chape avant du tube a ressort : deux joues longues qui s'effilent vers l'axe, corps rond et embout filete [C]."""
    g, f, R = .265, 1.62, .50; pr = [(-.40, .0), (-.42, .16), (-.36, .27), (-.20, .335), (.30, .36), (1.30, .46), (1.75, .50), (2.05, .50), (2.28, .40), (2.42, .30)]
    c = revolution([(-.6, 0), (-.6, .43), (.3, .43), (1.4, R), (1.95, R), (2.15, .455), (2.42, .30), (2.66, .30), (2.66, 0)], 24, fin, seuil=30); jo = extrusion([(x, z) for z, x in pr] + [(.30, 2.8), (-.30, 2.8)] + [(-x, z) for z, x in pr[::-1]][:-1], -.6, .6, fin=fin).T(ZY)
    return _usine(c.T(M), [extrusion(adouci([(-1, -g), (f, -g), (f, g), (-1, g)], [0, .24, .24, 0], 22), -.8, .8, fin=fin).T(ZX).T(M), tige(-1, 1, .125, 14, fin, 0).T(repere(O, UX, UY)).T(M)], [], [jo.T(M)])


def chape_arriere(M, fin="train_blanc"):
    """Fourche arriere blanche du tube a ressort : joues chanfreinees, col, epaulement conique emmanche dans le tube [C]."""
    h, e, g = .50, .47, .27; oc = [(e, -h + .16), (e, h - .16), (e - .14, h), (-e + .14, h), (-e, h - .16), (-e, -h + .16), (-e + .14, -h), (e - .14, -h)]
    c = revolution([(1.12, 0), (1.12, .44), (1.24, .52), (1.32, .50), (1.46, .385), (1.52, .365), (1.96, .365), (2.02, .385), (2.56, .655), (2.60, .675), (2.72, .675), (2.72, 0)], 28, fin, seuil=30)
    return _usine(extrusion(oc, -.7, 1.27, fin=fin).T(M), [extrusion(adouci([(-1, -g), (1.05, -g), (1.05, g), (-1, g)], [0, .2, .2, 0], 22), -.8, .8, fin=fin).T(ZX).T(M), tige(-1, 1, .15, 14, fin, 0).T(repere(O, UX, UY)).T(M)], [c.T(M)], [extrusion(adouci([(-.52, -.50), (.52, -.50), (.52, 3), (-.52, 3)], [.24, .24, 0, 0], 22), -.6, .6, fin=fin).T(ZY).T(M)])


def axe_chape(e, d=.25, tete=.155):
    """Boulon d'articulation d'une chape de demi-largeur e : tete dessus (+x local), ecrou a creneaux goupille dessous."""
    return boulon(2 * e, d, .4375, tete, "creneaux", "visserie", "cadmium_jaune", tourne_=8).T(repere((e, 0, 0), (-1, 0, 0), UY))


def contre_ecrou(z, plat, h, rf, rt, fin="cadmium_jaune", a=0.0):
    """Contre-ecrou serre contre le bout d'un tube, avec son frein a languettes ; le tube commence en z + h."""
    p = six_pans(plat, h, fin=fin, deux_faces=True).T(tra(0, 0, z) @ rot("Z", a)); p = p + rondelle(z + h - .004, rf, .038, 14, fin)
    p = p + boite((-.10, .10), (rt - .004, rt + .034), (0, .30), fin=fin, chanfrein=.0).T(tra(0, 0, z + h + .01) @ rot("Z", a)) + boite((-.10, .10), (plat / 2 - .004, plat / 2 + .032), (-.16, .012), fin=fin).T(tra(0, 0, z + h + .012) @ rot("Z", a + 180))
    return p


def bielle_liaison():
    """Bielle 11002, longueur fixe : tube blanc a bouts retreints, chapes brunes reglables, contre-ecrous freines."""
    A, B = (np.array(K.bout_liaison(c), float) for c in (1, -1)); ax = np.array(K.dt(0, 1, 0), float); L = float(np.linalg.norm(B - A)); O_ = []; p = Piece(); m = L / 2
    for a, b, s in ((A, B, 1), (B, A, -1)):
        M = repere(a, b - a, ax); O_.append(chape_liaison(M)); q = filetage(1.94, 2.56, .30, 10, "acier_nu", .075) + contre_ecrou(2.49, .50, .17, .27, .25, "acier_nu", 30 if s > 0 else 12) + axe_chape(.42)
        for t in (0, 90, 180, 270):
            q = q + tige(-.02, .012, .035, 6, "acier_phosphate", 0).T(repere((.240 * math.cos(math.radians(t + 20)), .240 * math.sin(math.radians(t + 20)), 3.05), (math.cos(math.radians(t + 20)), math.sin(math.radians(t + 20)), 0)))
        p = p + q.T(M)
    M = repere(A, B - A, ax); z = 2.665; r1, r2 = .25, .32; pr = [(z, 0), (z, r1 - .02), (z + .02, r1), (z + .92, r1), (z + 1.0, r1 + .025), (z + 1.13, r2), (m, r2)]; pr = pr + [(L - a, b) for a, b in pr[::-1][1:]]
    return fusionne("DIR_BIELLE_LIAISON", *O_, (p + revolution(pr, 24, "train_blanc", seuil=30).T(M)))


def bielle():
    """Bielle 17000 : du bras exterieur du levier en V au levier-relais ; la rotule avant suit la bielle."""
    A, B = np.array(K.BIELLE_DIR_AV, float), np.array(K.RELAIS_B, float); u = (B - A) / np.linalg.norm(B - A); L = float(np.linalg.norm(B - A)); ya = np.array(K.dt(0, 1, 0), float); ya -= (ya @ u) * u; yb = np.array(UY) - u[1] * u; O_ = []; p = Piece()
    for a, d, ax in ((A, u, ya), (B, -u, yb)):
        M = repere(a, d, ax); O_.append(chape_u(M)); p = p + (filetage(1.33, 1.74, .28, 10, "acier_nu", .075) + contre_ecrou(1.66, .5625, .18, .31, .30, "cadmium_jaune", 20) + axe_chape(.385)).T(M)
    M = repere(A, B - A, ya); z = 1.845; pr = [(z, 0), (z, .300), (z + .02, .325), (z + .20, .325), (z + .22, .30), (L / 2, .30)]; pr = pr + [(L - a, b) for a, b in pr[::-1][1:]]
    b = bille(repere(A, ya, u)); return fusionne("DIR_BIELLE", *O_, p + revolution(pr, 24, "train_blanc", seuil=30).T(M) + b)


# ================================================================== 8. levier-relais et son support (repere H)
def relais():
    """Levier-relais 7000 : trois rotules, dessus evide, dessous lisse."""
    P, A, B = (np.array(q, float) for q in (K.RELAIS_P, K.RELAIS_A, K.RELAIS_B)); a, b = A - P, B - P; a, b = (a[0], a[2]), (b[0], b[2]); y0, y1 = P[1] - .21, P[1] + .21
    C = [(.055, -.766), (1.541, -.526), (4.201, -.212), (4.30, -.215), (4.385, -.262), (4.475, -.352), (4.60, -.50)] + arc(a[0], a[1], .733, -132, 70, 11) + [(5.03, .69), (4.93, .72), (4.82, .80), (4.74, .92), (4.69, 1.05)] + arc(b[0], b[1], .717, 24, 128, 11) + [(3.51, 1.27), (3.43, 1.20), (3.32, 1.165), (2.324, 1.038), (.759, .852)] + arc(0, 0, .766, 92, 266, 11)
    PO = [(3.33, .755), (3.08, 1.0), (1.15, .769), (.837, .618), (.759, .382), (.821, -.165), (.915, -.359), (1.15, -.475), (3.106, -.167), (3.302, -.142), (3.45, -.023), (3.49, .29)]
    M = tra(P[0], 0, P[2]) @ PXZ; f = moins(prisme(vers_zx(C), M, y0, y1, .045), prisme(vers_zx(courbe(PO, 2)), M, y0 + .13, y1 + .5, .12), r=.035); f = moins(f, *[cylindre(q - (0, 1, 0), q + (0, 1, 0), r, 0) for q, r in ((P, .515), (A, .445), (B, .445))])
    o = moule(f, (P[0] - .85, y0 - .02, P[2] - 1), (A[0] + .85, y1 + .02, P[2] + 1.65), "r", 1300, pas=.042, vif=.03, M=np.eye(4)); q = Piece()
    for c, r in ((P, .52), (A, .45), (B, .45)):
        R = tra(*c) @ AXEY; q = q + roulement(R, .21, r) + sertissage(R, .21, r + .005, 6, 20) + sertissage(R @ rot("X", 180), .21, r + .005, 6, 20)
    return fusionne("DIR_RELAIS", o, q)


A_CLOISON = -74.1                                 # face avant de la cloison qui porte le relais


def support_relais():
    """Ferrure du pivot du relais, vissee sur la cloison : semelle en equerre, deux oreilles, voile exterieur [E]."""
    P = np.array(K.RELAIS_P, float); x, y, z = P; a0, a1 = A_CLOISON + .012, A_CLOISON + .17; M = repere(O, UZ, UX); H = tra(0, 0, 0) @ PXZ
    sem = prisme(adouci([(x - 1.85, y - .80), (x - .92, y - .80), (x - .92, y + .30), (x + .90, y + .30), (x + .90, y + 1.62), (x - 1.85, y + 1.62)], [.2, .12, .15, .2, .2, .2], 22), M, a0, a1, .03)
    ore = [prisme(vers_zx(q), H, u, v, .03) for q, u, v in ((adouci([(x - 1.05, a0 + .03), (x + .78, a0 + .03), (x + .56, z), (x + .40, z + .50), (x - .40, z + .50), (x - 1.05, z + .10)], [0, 0, .5, .40, .40, .4], 15), y + .262, y + .442), (adouci([(x - 1.12, a0 + .03), (x - .92, a0 + .03), (x - .70, a0 + .32), (x + .10, z - .52), (x + .52, z - .20), (x + .42, z + .50), (x - .40, z + .50), (x - 1.12, z + .10)], [0, .05, .2, .3, .45, .40, .40, .4], 15), y - .442, y - .262))]
    voi = prisme(vers_zx([(x - 1.12, a0 + .03), (x - .94, a0 + .03), (x - .94, z + .02), (x - 1.12, z + .02)]), H, y - .43, y + .43, .03); ner = prisme([(a0 + .03, y + .40), (z - .52, y + .40), (a0 + .22, y + 1.30), (a0 + .03, y + 1.36)], repere(O, (-1.0, 0, 0), UZ), -x - .08, -x + .08, .03)
    f = union(sem, union(*ore, voi, r=.08), ner, r=.11); f = moins(f, cylindre(P - (0, 2, 0), P + (0, 2, 0), .16, 0), cylindre(P + (0, .43, 0), P + (0, 2, 0), .30, .02), *[cylindre((u, v, -75), (u, v, -73), .10, 0) for u, v in _vis_support()])
    return moule(f, (x - 1.9, y - .9, a0 - .03), (x + 1.0, y + 1.7, z + .7), "DIR_SUPPORT_RELAIS", 1300, "soute_blanc", pas=.042, vif=.03, M=np.eye(4))


def _vis_support():
    x, y, _ = K.RELAIS_P; return [(x - 1.55, y + 1.32), (x - .55, y + 1.32), (x + .60, y + 1.32), (x - 1.55, y + .30), (x - 1.42, y - .52), (x + .60, y + .62)]


def visserie_support():
    P = np.array(K.RELAIS_P, float); p = boulon(.885, .31, .50, .17, "creneaux", "visserie", "cadmium_jaune", tourne_=5).T(repere(P + (0, .432, 0), (0, -1, 0), UX))
    for i, (u, v) in enumerate(_vis_support()):
        p = p + (six_pans(.375, .13, fin="visserie").T(tra(0, 0, .045) @ rot("Z", 13 * i)) + rondelle(.002, .20, .046) + tige(-.30, .03, .094, 8, "visserie", .02)).T(repere((u, v, A_CLOISON + .17), UZ, UX))
    return p


# ================================================================== 9. tube a ressort
def tube_ressort():
    """Tube a ressort 19000 : chape avant et contre-ecrou, tige chromee, collier a joint, tube blanc rivete, graisseur, fourche arriere ; tube raccourci pour tenir dans le volume modelise."""
    A, B = np.array(K.RELAIS_A, float), np.array(K.PEDALES_LOIN, float); d = (B - A) / np.linalg.norm(B - A); up = np.array(UY) - d[1] * d; M = repere(A, d, up); S = K.RESSORT; zc = (S["collier"] - A[2]) / d[2]; zf = (-97.55 - A[2]) / d[2]; zt = zf - 2.60; r, rc, rt = S["r"], S["r_collier"], S["r_tige"]
    p = contre_ecrou(2.62, .9375, .27, .50, rt - .02, "or_verin", 12) + axe_chape(.43)
    p = p + revolution([(2.55, 0), (2.55, .335), (2.93, .335), (2.95, .345), (4.24, .345), (4.27, rt), (zc - .55, rt), (zc - .55, 0)], 24, "chrome", seuil=20, fins=["acier_chaud"] * 5 + ["chrome"] * 2)
    p = p + revolution([(zc - .67, .41), (zc - .67, rc - .10), (zc - .63, rc - .03), (zc - .58, rc), (zc + .50, rc), (zc + .58, rc - .05), (zc + .64, r + .012), (zc + .64, r - .06), (zc - .40, r - .06), (zc - .40, .41)], 32, "train_blanc", ferme=True, seuil=30)
    p = p + revolution([(zc - .655, rt + .006), (zc - .70, rt + .012), (zc - .70, .418), (zc - .655, .425), (zc - .55, .425), (zc - .55, rt + .006)], 24, "joint_brun", ferme=True, seuil=50)
    p = p + revolution([(zc + .30, 0), (zc + .30, r), (zt - .02, r), (zt, r - .015), (zt, 0)], 32, "train_blanc")
    for k in range(3):                                                                           # rivets de la fourche arriere, en quinconce
        for z, a in ((zt - .52, 120 * k + 40), (zt - 1.20, 120 * k + 100)):
            p = p + revolution([(-.05, 0), (-.05, .10), (.035, .10), (.055, .08), (.055, 0)], 10, "train_blanc").T(repere((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z), (math.cos(math.radians(a)), math.sin(math.radians(a)), 0)))
    zg = zt - .28 * (zt - zc); p = p + (revolution([(-.05, 0), (-.05, .16), (.05, .16), (.07, .14), (.07, 0)], 14, "train_blanc") + six_pans(.25, .10, fin="visserie").T(tra(0, 0, .06)) + revolution([(.15, 0), (.15, .075), (.24, .075), (.28, .045), (.31, .055), (.35, .04), (.35, 0)], 10, "visserie", seuil=50)).T(repere((r * math.cos(math.radians(200)), r * math.sin(math.radians(200)), zg), (math.cos(math.radians(200)), math.sin(math.radians(200)), 0)))
    N = repere(A + d * zf, -d, up); return fusionne("DIR_TUBE_RESSORT", chape_ressort(M), chape_arriere(N), p.T(M))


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
    d(bague_tete, "DIR_BAGUE_TETE", "TOURNANT", "Bague de tête de la jambe", "[C] T700A3250022600, [P]", (0, 7.5, 0))
    d(bouchon_tete, "DIR_BOUCHON_TETE", "TOURNANT", "Bouchon et écrou du tube tournant", "[C], niveau [E]", (0, 9.0, 0))
    d(came, "DIR_CAME", "TOURNANT", "Came de direction en fer à cheval", "[C] T700A3250013900, place [P]", (0, 11.0, 0))
    d(butee, "DIR_BUTEE", "TOURNANT", "Boulon de butée réglable de la came", "[C]", (0, 11.0, -2.5))
    d(visserie_came, "DIR_VISSERIE_CAME", "TOURNANT", "Vis de la came et traits de peinture rouge", "[C]", (0, 13.5, 0), 1)
    for s, c, l in ((1, "G", "gauche"), (-1, "D", "droit")):
        g = "LEVIER_GALET_" + c; x = s * 6.0
        d(lambda s=s: arbre(s), "DIR_ARBRE_" + c, g, "Arbre cannelé " + l, "[C] T700A3250005100", (x, 0, -2.0))
        d(lambda s=s: levier_galet(s), "DIR_LEVIER_GALET_" + c, g, "Levier à galet " + l, "[C] T700A32500091" + ("09" if s > 0 else "08"), (x, 4.0, -2.0))
        d(lambda s=s: galet(s), "DIR_GALET_" + c, g, "Manchon et galet du levier " + l, "[C]", (x, 6.5, -2.0))
        d(lambda s=s: boulon_galet(s), "DIR_VISSERIE_GALET_" + c, g, "Boulon de serrage du levier à galet " + l, "[C]", (x, 4.0, -4.5), 1)
        d(levier_bas_g if s > 0 else levier_v, "DIR_LEVIER_BAS_G" if s > 0 else "DIR_LEVIER_V", g, "Levier bas gauche" if s > 0 else "Levier en V, à droite", "[C] T700A3250015000" if s > 0 else "[C] T700A3250012000, bras avant aplati [E]", (x, -4.0, 0))
        d(lambda s=s: boulons_bas(s).T(np.eye(4)), "DIR_VISSERIE_BAS_" + c, g, "Boulon de serrage du levier bas " + l, "[C]", (x, -4.0, -2.5), 1)
    d(bielle_liaison, "DIR_BIELLE_LIAISON", "BIELLE_LIAISON", "Bielle de liaison des deux leviers", "[C] T700A3250011002", (0, -5.0, 5.0))
    d(bielle, "DIR_BIELLE", "BIELLE_DIRECTION", "Bielle de direction", "[C] T700A3250017000, hauteur des joues [E]", (-6.0, -4.0, 0))
    d(relais, "DIR_RELAIS", "LEVIER_RELAIS", "Levier-relais", "[C] T700A3250007000", (0, -6.0, 0))
    d(support_relais, "DIR_SUPPORT_RELAIS", "FIXE", "Support du levier-relais", "[E]", (-5.0, 0, -3.0))
    d(visserie_support, "DIR_VISSERIE_SUPPORT", "FIXE", "Axe et vis du support de relais", "[E]", (-5.0, 3.0, -1.0), 1)
    d(tube_ressort, "DIR_TUBE_RESSORT", "BIELLE_RESSORT", "Tube à ressort vers les palonniers", "[C] T700A3250019000, longueur [E]", (0, -5.0, -6.0))
    d(shimmy_socle, "DIR_SHIMMY_SOCLE", "JAMBE", "Socle fixe de l'amortisseur de shimmy", "[C]", (0, 13.0, 4.0))
    d(shimmy_doigt, "DIR_SHIMMY_DOIGT", "TOURNANT", "Plaque à doigt de l'amortisseur de shimmy", "[C]", (0, 15.0, 0))
    d(shimmy_corps, "DIR_SHIMMY_CORPS", "AMORT_CORPS", "Corps de l'amortisseur de shimmy", "[E]", (0, 17.0, 2.0))
    d(shimmy_tige, "DIR_SHIMMY_TIGE", "AMORT_TIGE", "Tige de l'amortisseur de shimmy", "[E]", (0, 17.0, -2.0))
    return T
