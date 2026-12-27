# -*- coding: utf-8 -*-
"""Module verin du train avant : verin de rentree Hydro Leduc (corps, contacts de fin de course, tuyaux, tige, oeil), son support arriere et ses flexibles ;
les deux attaches de la jambe (trepieds de tubes d'acier soudes), leurs rotules, la platine du palier de l'arbre des trappes, leurs ferrures.

Sources. Verin : image du fabricant [O], camera calee (0,8 px d'ecart), unite D = diametre des grosses parties ; rendu officiel de Daher [O] pour les contacts, les raccords et les
tuyaux ; puits d'un TBM 900 [V]. Attaches : pieces reelles T700A3220002 de TBM 700 photographiees sous huit angles, cameras calees ensemble [C].
Reperes :
  MV  verin : origine a l'oeil arriere, Z vers l'oeil de tige, X vers le haut, Y vers la paroi droite du puits (l'exterieur)
  ME, MO  oeil arriere et oeil de tige : comme MV, mais axe Y exactement parallele a l'axe x de l'avion
  attaches : decrites pour le cote GAUCHE (x > 0) dans T (noeud) ou dans un repere local (chape, fourches, platine) ; le cote droit est le symetrique"""
import math
import numpy as np
import bpy
from geo import *
from formes import *
import fonte as fd
from fonte import boule, capsule, cylindre, pave, prisme, tourne, plan, boudin, union, moins, inter, gonfle, place, miroir, coule
import atlas as AT
import cotes_train as K

OR, BLANC, GRIS, ALU, ACIER, NOIR = "or_verin", "peinture_blanche", "fonte_grise", "alu_brut", "acier_nu", "acier_phosphate"
I4 = np.eye(4); S4 = np.diag([-1.0, 1, 1, 1]); HAUT = (0, 1, 0)


def v_(p): return np.asarray(p, float)
def pt(M, *p): return v_((np.asarray(M) @ np.r_[v_(p), 1.0])[:3])
def di(M, *d): return np.asarray(M)[:3, :3] @ v_(d)


# ================================================================== outils du module
def loft(niv, fin):
    """Coque fermee tendue sur des contours (x, y) de meme nombre de points, poses a des hauteurs z croissantes."""
    niv = [(float(z), [tuple(q) for q in C]) for z, C in niv]
    if aire(niv[0][1]) < 0: niv = [(z, C[::-1]) for z, C in niv]
    m = len(niv[0][1]); V = [(x, y, z) for z, C in niv for x, y in C]; F, UV = [], []; R = max((C for _, C in niv), key=lambda C: abs(aire(C))); per = np.r_[0, np.cumsum([math.dist(R[i], R[(i + 1) % m]) for i in range(m)])]; h = 0.0
    for k in range(len(niv) - 1):
        (z0, A), (z1, B) = niv[k], niv[k + 1]; dh = math.hypot(z1 - z0, float(np.mean([math.dist(a, b) for a, b in zip(A, B)])))
        for i in range(m):
            j = (i + 1) % m; F.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); UV.append([(3000 + per[i], h), (3000 + per[i + 1], h), (3000 + per[i + 1], h + dh), (3000 + per[i], h + dh)])
        h += dh
    p = Piece().ajoute(V, F, UV, fin)
    for (z, C), haut in ((niv[0], False), (niv[-1], True)):
        e = extrusion(C, 0, 1, fin=fin); g = [i for i, f in enumerate(e.f) if all((a < m) == haut for a in f)]; q = Piece(); w = e.v.copy(); w[:, 2] = z; q.v = w; q.f = [e.f[i] for i in g]; q.uv = [e.uv[i] for i in g]; q.m = [fin] * len(g); p = p + propre(q)
    return p


def anneau(z0, z1, r0, r1, n=14, fin=ALU, c=.02):
    """Bague fermee a aretes exterieures cassees."""
    return revolution([(z0, r0), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0)], n, fin, ferme=True)


def six6(plat, h, fin=ALU, r0=None, c=.03):
    """Ecrou ou manchon a six pans, z de 0 a h, coque fermee ; r0 : rayon du trou (plein si None)."""
    R = plat / math.sqrt(3); P = [(0, R - c), (c, R), (h - c, R), (h, R - c)]
    return revolution([(0, 0)] + P + [(h, 0)], 6, fin, seuil=20) if r0 is None else revolution([(0, r0)] + P + [(h, r0)], 6, fin, ferme=True, seuil=20)


def chc_(d, h, fin="visserie", n=10):
    """Vis a tete cylindrique et six pans creux, coque fermee, posee en z = 0."""
    return revolution([(-.03, 0), (-.03, d), (h - .03, d), (h, d - .03), (h, .56 * d), (h * .45, .52 * d), (h * .45, 0)], n, fin, seuil=25)


def vis6(d, h, fin="visserie", rondelle=.05, n=12):
    """Vis a tete six pans sur sa rondelle, posee en z = 0 ; d : cote sur plats."""
    return tige(-.02, rondelle, .68 * d, n, fin, .012) + six_pans(d, h, fin=fin, z0=rondelle - .012)


def ecrou_goupille(d, h, r, fin="cadmium_jaune", saillie=.16):
    """Ecrou a creneaux, bout de vis et goupille fendue, pose en z = 0 ; d : cote sur plats, r : rayon de la vis."""
    p = tige(-.02, .06, .70 * d, 14, fin, .015) + six_pans(d, h, fin=fin, z0=.045) + tige(h - .02, h + saillie + .05, r, 12, fin, .03); z = h + saillie * .45
    for k in range(6):                                                          # creneaux
        a = 60 * k + 30; p = p + boite((.30 * d, .47 * d), (-.09 * d, .09 * d), (h + .02, h + .11), fin=fin, chanfrein=.012).T(rot("Z", a))
    g = tuyau([(-.42 * d, .04, z), (0, .0, z + .01), (.40 * d, 0, z + .01), (.62 * d, .10, z - .10)], .028, .08, 6, "inox"); return p + g


def cordon(p, d, r, w=.12, h=.045, n=20, g=0, fin=BLANC):
    """Cordon de soudure : bourrelet un peu irregulier autour d'un tube, coque fermee."""
    M = repere(p, d); V, F, UV = [], [], []; Q = [(-w, -.035), (-.45 * w, h * .85), (.40 * w, h), (w, -.035)]; per = 2 * math.pi * r / n
    for j in range(n):
        t = 2 * math.pi * j / n; e = .016 * math.sin(5 * t + g) + .012 * math.sin(8 * t + 2 * g); b = .010 * (j % 2)
        V += [((r + k + (b if k > 0 else 0)) * math.cos(t), (r + k + (b if k > 0 else 0)) * math.sin(t), z + e) for z, k in Q]
    for j in range(n):
        k = (j + 1) % n
        for i in range(4):
            l = (i + 1) % 4; F.append((j * 4 + i, k * 4 + i, k * 4 + l, j * 4 + l)); UV.append([(j * per, i * .1), ((j + 1) * per, i * .1), ((j + 1) * per, i * .1 + .1), (j * per, i * .1 + .1)])
    return Piece().ajoute(V, F, UV, fin).T(M)


def _vives(f, V, F, pas, tours=3):
    """Ramene les sommets voisins d'une arete vive sur cette arete : point le plus proche des plans tangents des faces voisines."""
    n = len(V); k = np.maximum(np.bincount(F.ravel(), minlength=n).astype(float), 1); l = .02 * k
    for _ in range(tours):
        C = fd._projette(f, V[F].mean(1), 2, pas); N = fd.gradient(f, C, .003); d = (N * C).sum(1); A = np.zeros((n, 3, 3)); b = np.zeros((n, 3))
        for i in range(3):
            for p in range(3):
                b[:, p] += np.bincount(F[:, i], N[:, p] * d, n)
                for q in range(3): A[:, p, q] += np.bincount(F[:, i], N[:, p] * N[:, q], n)
        A[:, [0, 1, 2], [0, 1, 2]] += l[:, None]; W = np.linalg.solve(A, (b + l[:, None] * V)[..., None])[..., 0]; D = W - V; m = np.linalg.norm(D, axis=1, keepdims=True); V = V + D * np.minimum(1, .7 * pas / np.maximum(m, 1e-9))
    return V


def usine(f, lo, hi, nom, triangles, fin, M=None, pas=.05, zones=(), vif=.03, cote=1):
    """Piece usinee ou forgee dans la masse, decrite par un champ : comme fonte.coule, avec des aretes nettes. cote = -1 : la piece symetrique (cote droit de l'avion)."""
    if cote < 0: f, lo, hi, M, zones = miroir(f), (-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]), S4 @ (I4 if M is None else M) @ S4, [(miroir(z), n) for z, n in zones]
    m0 = fd.maille

    def m1(f_, lo_, hi_, pas_=.05): V, F = m0(f_, lo_, hi_, pas_); return _vives(f_, V, F, pas_), F
    fd.maille = m1
    try: return coule(f, lo, hi, nom, triangles, fin, M, pas, zones=zones, vif=vif)
    finally: fd.maille = m0


def reunit(nom, *L):
    """Un seul objet a partir de fonderies et de pieces : coques fermees qui se recouvrent ; chacune garde ses normales."""
    O = []
    for i, p in enumerate(L):
        o = p if hasattr(p, "data") else objet(p, "%s_%02d" % (nom, i))
        if o.get("normales") != "champ": AT.normales_ponderees(o)
        O.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in O: o.select_set(True)
    bpy.context.view_layer.objects.active = O[0]
    if len(O) > 1: bpy.ops.object.join()
    O[0]["normales"] = "champ"; O[0].name = nom; return O[0]


# ================================================================== VERIN
V0, V1, LS = v_(K.VERIN_AR), v_(K.AXE_VERIN), K.L_SORTI; AXV = (V1 - V0) / LS; D = 2 * K.R_VERIN
MV = repere(V0, AXV, HAUT); ME = repere(V0, (0, AXV[1], AXV[2]), HAUT); MO = repere(V1, (0, AXV[1], AXV[2]), HAUT)
RT, RTIGE, LEVRE = .375 * D, .225 * D, 19.18                                    # tube intermediaire, tige chromee [O] ; levre du nez, a 6,5 D
INCL_B = 27.0                                       # les bossages sont tournes de 27 deg autour de l'axe du verin, du sommet vers l'exterieur [O]
MB = MV @ rot("Z", INCL_B)                          # repere des bossages : X = direction radiale des faces d'appui
INCL_C = -30.0                                      # contact arriere : pose a cote du cylindre en D, vers l'interieur [E]
R_BORE = .70                                        # alesage du corps : la tige y rentre de 8,1 in
RAC1, RAC2 = (.861 * D * math.cos(math.radians(INCL_B)), .861 * D * math.sin(math.radians(INCL_B))), (2.02, .02)        # (X, Y) des deux tuyaux au droit de l'oeil arriere : ils coulissent dans les raccords des flexibles
Z_RAC = .34                                         # bouche de ces raccords, z dans MV


def corps_fut():
    r1, rg = K.R_VERIN, 1.49; P = [(1.09, 0), (1.09, 1.40), (1.16, r1), (4.97, r1), (4.985, r1 - .035), (5.045, r1 - .035), (5.06, 1.50), (6.38, .516 * D), (6.46, 1.46),
         (6.46, 1.26), (6.53, 1.22), (6.60, 1.15), (6.72, RT), (10.00, RT), (10.015, RT - .02), (10.06, RT - .02), (10.075, RT), (13.12, RT), (13.23, 1.16), (13.28, 1.26), (13.28, 1.46), (13.34, .517 * D), (13.66, .517 * D),
         (13.69, 1.455), (13.77, 1.455), (13.79, rg), (14.62, rg), (14.635, rg - .025), (14.68, rg - .025), (14.695, rg), (18.16, rg), (18.25, 1.455), (18.29, 1.37),
         (18.29, 1.10), (18.35, 1.03), (18.62, 1.03), (18.655, .324 * D), (19.09, .324 * D), (19.16, .915), (LEVRE, .865), (19.10, .84), (18.88, .84), (18.88, R_BORE), (9.0, R_BORE), (9.0, 0)]
    p = revolution(P, 44, OR, seuil=32).T(MV)
    # langue de l'oeil arriere : taillee entre deux plats, bout rond, coins rejoints par un cone au diametre du fut
    My = repere((0, 0, 0), (0, 1, 0), (0, 0, 1)); f = inter(prisme(enveloppe([(0, 0, .52 * D), (1.55, 0, 1.44)], 48), My, -.3685 * D, .3685 * D, .03), tourne([(-3, 0), (-3, 1.95), (.10, 1.95), (1.62, 1.44), (1.95, 1.44), (1.95, 0)], I4, 0), r=.02)
    f = moins(f, cylindre((0, -2, 0), (0, 2, 0), .985, 0), r=.02); lang = usine(f, (-1.62, -1.15, -1.62), (1.62, 1.15, 2.0), "langue", 620, OR, ME, .05)
    # socle rectangulaire et cylindre horizontal a section en D, relies par une ame a conges
    Mu = lambda z: repere(pt(MB, 0, 0, z), di(MB, 1, 0, 0), di(MB, 0, 0, 1)); z0, z1 = .875 * D, 1.346 * D
    p = p + bloc(adouci([(z0, -.281 * D), (z1, -.281 * D), (z1, .281 * D), (z0, .281 * D)], [.02, .11, .11, .02], 30), .95, .546 * D, .03, OR).T(Mu(0))

    def cd(plat):
        r, c = .26 * D, .861 * D; a = math.degrees(math.acos(plat / r)); h = [(c + r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in np.linspace(a, 143, 12)] + [(1.86, .435), (1.77, .415), (1.69, .44), (1.63, .53), (1.30, .56)]
        return h + [(x, -y) for x, y in h[::-1]]
    h, b, m = cd(.229 * D), cd(.209 * D), cd(.219 * D); p = p + loft([(.949 * D, rentre(h, .03)), (.949 * D + .03, h), (1.90 * D, h), (1.95 * D, b), (2.149 * D - .03, b), (2.149 * D, rentre(b, .03))], OR).T(MB)
    # plateau avant, son bouchon conique
    z0, z1 = 16.18, 17.60; p = p + bloc(rect(z1 - z0, .48 * D, .15, (z0 + z1) / 2, 0, 30), 1.05, .568 * D, .03, OR).T(Mu(0)) + revolution([(-.2, 0), (-.2, .20), (.05, .20), (.42, .15), (.46, .12), (.46, 0)], 12, OR).T(repere(pt(MB, 1.46, -.56, 17.60), di(MB, 0, 0, 1)))
    # platine carree sous le nez : vue d'en bas dans le puits d'un TBM 900, quatre vis a six pans creux
    p = p + bloc(rect(1.46, 1.40, .22, 17.10, 0, 30), 1.05, 1.66, .04, OR).T(MCAR)
    # nez : joint racleur noir et son liseré
    p = p + (revolution([(18.86, .695), (18.86, .86), (19.08, .86), (19.13, .81), (19.13, .74), (19.09, .695)], 30, "mastic_noir", ferme=True, seuil=50) + revolution([(18.98, .677), (18.98, .71), (19.155, .71), (19.165, .695), (19.155, .677)], 30, "bronze", ferme=True)).T(MV)
    return reunit("VERIN_CORPS_FUT", lang, p)


MCAR = MV @ rot("Z", 180 + 35) @ repere((0, 0, 0), (1, 0, 0), (0, 0, 1))         # platine carree : dessous, tournee de 35 deg vers l'interieur [V]


def palier_ar():
    """Rotule de l'oeil arriere : bague noire, bille dont l'anneau depasse de la langue."""
    p = revolution([(-1.055, .80), (-1.055, .96), (-1.03, 1.005), (1.03, 1.005), (1.055, .96), (1.055, .80), (.55, .84), (0, .93), (-.55, .84)], 28, NOIR, ferme=True, seuil=50)
    p = p + revolution([(-.413 * D, .185 * D), (-.413 * D, .66), (-.72, .69), (-.60, .74), (0, .915), (.60, .74), (.72, .69), (.413 * D, .66), (.413 * D, .185 * D)], 28, NOIR, ferme=True, seuil=50); return p.T(ME @ repere((0, 0, 0), (0, 1, 0), (0, 0, 1)))


def _contact(plan_, x_sol, z_sol, x1, x2):
    """Contact de fin de course. Repere local : origine au pied du capuchon, sur le dessus de l'embase ; X vers le raccord, Z vers l'exterieur."""
    p = bloc(adouci(plan_, .07, 45), -z_sol, 0, .035, OR); M = repere((0, 0, .30), (1, 0, 0), (0, 0, 1))
    p = p + revolution([(-.06, 0), (-.06, .37), (.04, .37), (.07, .305), (.92, .215), (1.0, .15), (1.0, 0)], 16, OR, seuil=40)
    p = p + revolution([(0, 0), (0, .25), (x1 - .16, .25), (x1 - .14, .355), (x1 - .03, .355), (x1, .33), (x1, 0)], 16, OR).T(M)
    xa = x1 + .58 * (x2 - x1); p = p + revolution([(x1 - .03, 0), (x1 - .03, .29), (x1 + .05, .325), (xa, .325), (xa + .012, .305), (xa + .055, .305), (xa + .067, .325), (x2 - .08, .325), (x2, .25), (x2, 0)], 18, ALU).T(M)
    return p + revolution([(x2 - .03, 0), (x2 - .03, .20), (x2 + .12, .20), (x2 + .17, .15), (x2 + .17, 0)], 12, "gris_boitier").T(M)


PLAN_AR = [(-1.90, -.31), (-1.36, -.31), (-.96, -.55), (.84, -.55), (.84, .55), (-.96, .55), (-1.36, .31), (-1.90, .31)]            # embase arriere : talon etroit, flancs a pans [O]
PLAN_AV = [(-1.06, -.36), (-.66, -.60), (.62, -.60), (.80, -.42), (.80, .42), (.62, .60), (-.66, .60), (-1.06, .36)]
MC_AR = MV @ rot("Z", INCL_C) @ repere((1.72, 0, 1.43 * D), (1, 0, 0), (0, 0, 1)); MC_AV = MB @ repere((.568 * D + .24, 0, 16.98), (1, 0, 0), (0, 0, -1))
VIS_AR, VIS_AV = [(-1.68, 0), (-.74, .36), (-.74, -.36), (.62, .40), (.62, -.40)][1:] + [], [(-.80, 0), (.58, .40), (.58, -.40)]


def contacts(): return _contact(PLAN_AR, 0, .42, 1.04, .92 * D).T(MC_AR) + _contact(PLAN_AV, 0, .27, 1.0, 2.86).T(MC_AV)


def visserie():
    p = somme([chc_(.10, .12, "visserie", 8).T(MC_AR @ tra(x, y, 0)) for x, y in [(-1.68, .15), (-1.68, -.15), (.62, .39), (.62, -.39)]] + [chc_(.10, .12, "visserie", 8).T(MC_AV @ tra(x, y, 0)) for x, y in [(-.62, .43), (-.62, -.43), (.56, .43), (.56, -.43)]])
    return p + somme([chc_(.135, .15, "visserie", 10).T(MCAR @ tra(17.10 + x, y, 1.66)) for x in (-.50, .50) for y in (-.47, .47)])


def tuyaux():
    r = .11; q = lambda *a: pt(MV, *a); c, s_ = math.cos(math.radians(-10)), math.sin(math.radians(-10)); e = lambda R, z: (R * c, R * s_, z)
    # chambre avant : raccord coude pres du nez, tuyau rigide en S jusqu'a l'oeil arriere
    p = tuyau([q(*e(2.02, 15.28)), q(*e(2.02, 14.6)), q(1.78, -.18, 13.7), q(1.31, .02, 12.5), q(1.31, .04, 8.3), q(1.66, .02, 7.0), q(RAC2[0], RAC2[1], 5.7), q(RAC2[0], RAC2[1], -.40)], r, .9, 10, "inox")
    p = p + (tige(1.40, 1.60, .27, 14, ALU) + six6(.46, .24, ALU).T(tra(0, 0, 1.58)) + tige(1.80, 2.20, .165, 12, ALU)).T(repere(q(0, 0, 15.30), di(MV, c, s_, 0), AXV)) + (six6(.36, .24, ALU) + tige(-.40, .02, .155, 10, ALU, .02)).T(repere(q(*e(2.02, 14.98)), -AXV))
    # chambre arriere : raccord au bout arriere du cylindre en D
    p = p + (tige(-.04, .10, .30, 14, ALU) + six6(.46, .26, ALU).T(tra(0, 0, .08)) + tige(.30, .52, .165, 12, ALU)).T(repere(pt(MB, .861 * D, 0, .949 * D), -AXV, di(MV, 1, 0, 0))) + balaye([q(*RAC1, 2.5), q(*RAC1, 1.0), q(*RAC1, -.40)], r, 10, "inox")
    # bride du tuyau sur le tube intermediaire, sur le dessus
    for z in (9.2, 11.6): p = p + boite((RT - .03, 1.25), (-.10, .18), (z - .16, z + .16), fin=ALU, chanfrein=.03).T(MV) + anneau(z - .13, z + .13, r - .01, r + .035, 10, ALU, .01).T(MV @ tra(1.31, .035, 0))
    return p


def tige_chrome(): return revolution([(17.30, 0), (17.30, RTIGE - .06), (17.36, RTIGE), (LS - 2.78, RTIGE), (LS - 2.70, RTIGE - .05), (LS - 2.70, 0)], 36, "chrome").T(MV)


def contre_ecrou(): return (tige(-2.72, -2.25, .62, 28, OR, .04) + six_pans(1.46, .41, fin=OR, z0=-2.275, deux_faces=True)).T(MO)


def oeil():
    """Oeil de la tige : flancs plats evases vers un collet rond ; bille et bague."""
    O = K.OEIL_TIGE; r = O["r"]; e = (O["x"][1] - O["x"][0]) / 2; h = [(-1.40, .53), (-1.26, .575), (-1.13, .66), (-1.01, .79), (-.85, .965)]; c = [(r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in np.linspace(123, -123, 33)]
    p = bloc((h + c + [(x, -y) for x, y in h[::-1]])[::-1], -e + .02, e - .02, .04, OR, bas=.04, trous=[cercle(0, 0, .99, 32)])
    b = O["alesage"]; p = p + revolution([(-.44, .74), (-.44, .97), (-.42, 1.012), (.42, 1.012), (.44, .97), (.44, .74), (.2, .835), (-.2, .835)], 28, ACIER, ferme=True, seuil=50, fins=[NOIR, ACIER, ACIER, ACIER, NOIR, ACIER, ACIER, ACIER])
    p = p + revolution([(-e + .01, b), (-e + .01, .64), (-.42, .70), (-.22, .785), (0, .82), (.22, .785), (.42, .70), (e - .01, .64), (e - .01, b)], 28, ACIER, ferme=True, seuil=50)
    Mx = MO @ repere((0, 0, 0), (0, 1, 0), (0, 0, 1)); return p.T(Mx) + revolution([(-1.93, 0), (-1.93, .50), (-1.40, .50), (-1.30, .46), (-1.0, .46), (-1.0, 0)], 24, OR).T(MO)


# ------------------------------------------------------------------ support arriere et flexibles : fixes
PAROI = -K.DEMI_SOUTE - K.VERIN_AR[0]               # position de la paroi droite, comptee depuis l'oeil ; Y de ME = son oppose


def support_ar():
    """Ferrure en chape : deux joues paralleles a la paroi, reliees derriere la langue, semelle sur la paroi par une plaque grise."""
    yp = -PAROI; j0, j1 = 1.235, 1.60; Mx = repere((0, 0, 0), (0, 1, 0), (0, 0, 1)); cj = enveloppe([(0, 0, .98), (-1.95, 1.06, .28), (-1.95, -1.06, .28)], 28)
    f = union(prisme(cj, Mx, j0, j1, .04), prisme(cj, Mx, -j1, -j0, .04), pave(tra(0, .60, -1.98), 2.30, 4.40, .50, .05), r=.12)
    sem = prisme(rect(4.7, 3.9, .45, -.55, 0), Mx, yp - .36, yp - .10, .04); f = union(f, pave(tra(.94, 2.10, -.95), .28, 1.5, 2.3, .05), pave(tra(-.94, 2.10, -.95), .28, 1.5, 2.3, .05), sem, r=.14)
    f = moins(f, cylindre((0, -3, 0), (0, 2.4, 0), .545, 0), r=.03); o = usine(f, (-2.1, -1.7, -3.0), (2.1, yp, 2.0), "support", 1500, GRIS, ME, .05)
    p = bloc(rect(5.1, 4.3, .5, -.55, 0), yp - .125, yp - .012, .025, "plaque_grise").T(Mx)
    p = p + somme([vis6(.50, .24, "cadmium_jaune").T(repere((x, yp - .36, z), (0, -1, 0), (1, 0, 0))) for x in (-1.48, 1.48) for z in (-2.40, 1.30)])
    # axe : tete plate cote interieur avec sa patte d'arret, ecrou a creneaux et goupille cote paroi
    p = p + revolution([(-1.78, 0), (-1.78, .68), (-1.74, .73), (-1.612, .73), (-1.612, .53), (1.66, .53), (1.66, 0)], 28, ACIER).T(Mx) + ecrou_goupille(1.06, .30, .40).T(repere((0, 1.612, 0), (0, 1, 0), (1, 0, 0)))
    p = p + bloc(adouci([(-.62, .60), (.62, .60), (.62, .86), (.25, 1.0), (.25, 1.26), (-.25, 1.26), (-.25, 1.0), (-.62, .86)], .06, 45), 1.612, 1.70, .02, ACIER).T(repere((0, 0, 0), (0, -1, 0), (0, 0, -1))) + vis6(.30, .15).T(repere((0, -1.70, -1.12), (0, -1, 0)))
    return reunit("VERIN_SUPPORT_AR", o, p.T(ME))


def _bout(p, d, r=.27, l=.80, n=12):
    """Embout serti argent et son ecrou, a partir de p dans le sens d (du flexible vers le raccord)."""
    return (revolution([(-.10, 0), (-.10, r - .03), (0, r), (l * .30, r), (l * .34, r - .025), (l * .44, r - .025), (l * .48, r), (l - .06, r), (l, r - .04), (l, 0)], n, ALU) + six6(.60, .36, ALU).T(tra(0, 0, l - .02))).T(repere(p, d))


def _coude(p, vers, h=.46, l=.42):
    """Raccord coude visse sur la paroi droite en p (y, a) ; il repart suivant 'vers'. Rend la piece et le point ou se visse l'ecrou du flexible."""
    x0 = -K.DEMI_SOUTE + .012; a = v_((x0 - .0, *p)); b = a + (h, 0, 0); c = b + norme(vers) * l
    return tuyau([a + (.02, 0, 0), b, c], .185, .22, 12, ALU) + six6(.66, .20, ALU).T(repere(a, (1, 0, 0))) + tige(.18, .26, .27, 14, ALU, .02).T(repere(a, (1, 0, 0))), c


def flexibles():
    q = lambda *a: pt(MV, *a); p = Piece(); av = v_((0, 0, 1.0))
    # deux flexibles hydrauliques : raccord tournant sur le tuyau du verin, embout, boucle, coude sur la paroi droite
    for (X, Y), fin_, mil in ((RAC1, (-18.05, -86.35), None), (RAC2, (-16.35, -87.3), None)):
        m = q(X, Y, Z_RAC); p = p + (six6(.62, .42, ALU, .185) + revolution([(1.20, 0), (1.20, .185), (.36, .185), (.36, .25), (.50, .28), (1.02, .28), (1.06, .25), (1.90, .26), (1.95, .22), (1.95, 0)], 12, ALU, seuil=30)).T(repere(m, -AXV))
        c, b = _coude(fin_, av); e = b + av * 1.16; p = p + c + _bout(e, -av); d = q(X, Y, Z_RAC - 1.90)
        p = p + balaye(souple([d, d - AXV * .8, (d + e) / 2 + (0, .10, 0), e + av * .8, e], .75), .20, 12, "flexible_noir")
    # deux gaines anti-feu : de la paroi droite a la cloison pare-feu, au-dessus de la ferrure de l'attache
    for k, (y0, y1) in enumerate(((-14.0, -12.95), (-15.15, -11.85))):
        c, b = _coude((y0, -86.6), av); e = b + av * .80; f = v_((-6.62 + .12 * k, y1, -76.45)); p = p + c + _bout(b + av * 1.16, -av, .27, .80)
        P = souple([b + av * 1.0, b + av * 1.7, v_((-6.78, y0 + .02, -82.6)), v_((-6.72, (y0 + y1) / 2, -79.2)), f - av * .7, f], .8); L = longueur(P); r = .37 + .012 * np.sin(np.arange(len(P)) * 2.1 + k)
        p = p + balaye(P, r, 14, "manchon_rouge")
        for d in (.10, -.10): a, t = au_long(P, d if d > 0 else L[-1] + d); p = p + anneau(-.11, .11, .33, .415, 14, ALU, .015).T(repere(a, t))
        p = p + _bout(f - av * .05, av, .27, .72) + (tige(-.1, 1.6, .20, 12, ALU) + six6(.72, .24, ALU).T(tra(0, 0, .98)) + tige(1.20, 1.28, .36, 14, ALU, .015) + six6(.56, .30, ALU).T(tra(0, 0, 1.42))).T(repere(f + av * .62, av))
        if k == 0:                                                              # bande de reperage bleue, jaune, blanche
            for d, fin in ((3.10, "silicone_bleu"), (3.42, "jaune_vif"), (3.74, "cable_blanc")): a, t = au_long(P, d); p = p + anneau(-.155, .155, .34, .398, 14, fin, .008).T(repere(a, t))
        a, t = au_long(P, 5.3); x = -K.DEMI_SOUTE + .012; M = repere(a, t, (-1, 0, 0)); d = a[0] - x                                # collier coussine sur la paroi
        p = p + anneau(-.20, .20, .35, .43, 14, "caoutchouc_noir", .02).T(M) + anneau(-.15, .15, .41, .455, 14, "inox", .01).T(M) + boite((.40, d), (-.10, .10), (-.15, .15), fin="inox", chanfrein=.02).T(M) + boite((d - .07, d), (-.10, .62), (-.15, .15), fin="inox", chanfrein=.02).T(M) + vis6(.28, .13, "visserie", .03, 10).T(M @ repere((d - .07, .42, 0), (-1, 0, 0)))
    return p


# ================================================================== ATTACHES (cote gauche ; le cote droit est le symetrique)
Y0, Z0, XD, ZD = K.PIVOT_T[1], K.PIVOT_T[2], K.DIR_ARBRE["x"], K.DIR_ARBRE["z"]; RA, RB, RC = K.PATTE_A["r"], K.PATTE_B["r"], K.PATTE_C["r"]
A0, A1 = v_(K.t(XD, 28.65, ZD)), v_((K.PATTE_A["chape"][0], -15.93, K.PATTE_A["chape"][2]))          # [C] la rotule de la platine est a 1 in au-dessus de l'axe de la patte et l'angle avec la douille est de 61 deg : chape 1,13 in plus bas que dans K
B0, B1, C0, C1 = (v_(p) for p in (K.PATTE_B["depart"], K.PATTE_B["bout"], K.PATTE_C["depart"], K.PATTE_C["bout"])); DA, DB, DC = norme(A1 - A0), norme(B1 - B0), norme(C1 - C0); LA, LB, LC = (float(np.linalg.norm(b - a)) for a, b in ((A0, A1), (B0, B1), (C0, C1)))
SA, SB, SC = 2.70, 1.60, 1.67                       # longueur du moignon forge de chaque patte
MA = repere(A1, -DA, (1, 0, 0)); MFB, MFC = repere(B1, -DB, (1, 0, 0)), repere(C1, -DC, (1, 0, 0))      # chape et fourches : X = axe du boulon, Z = vers l'anneau
_wa = norme((0, A0[1] - A1[1], A0[2] - A1[2])); MP = repere((4.50, K.ARBRE[1], K.ARBRE[2]), _wa, (1, 0, 0))   # platine : origine au centre de la rotule, Z vers l'avant le long de la patte, Y vers le haut
PYZ = repere((0, 0, 0), (1, 0, 0), (0, 1, 0))       # contour (Y, Z) extrude suivant X
TOLE = dict(p=(6.70, -20.40, -50.20), d=(0, .1339, .9910), x1=K.PATTE_RECENTRAGE["x"][0], l=1.4935, e=.16)      # tole de recentrage : equerre [C] ; dessus cale sur la came rentree


def _t(p): return v_(K.h(*p))


def noeud():
    """Piece forgee (repere T) : anneau de la rotule, douille des aiguilles, departs des trois pattes, talon et tole de recentrage."""
    xa, xb = K.PALIER["x"]; R = K.PALIER["r"]; yb, yh = K.DIR_DOUILLE["y"]; a0, a1, b0, b1, c0, c1 = (_t(p) for p in (A0, A1, B0, B1, C0, C1)); da, db, dc = norme(a1 - a0), norme(b1 - b0), norme(c1 - c0)
    an = cylindre((xa, Y0, Z0), (xb, Y0, Z0), R, .05); do = cylindre((XD, yb, ZD), (XD, yh, ZD), K.DIR_DOUILLE["r"], .03)
    f = union(do, cylindre(a0 + da * .1, a0 + da * SA, RA, 0), r=.40); col = prisme(adouci([(26.62, ZD + .1), (28.72, ZD + .1), (28.66, Z0 - .30), (27.3, Z0), (26.35, Z0 - .80)], .1), PYZ, 6.60, 7.50, .06)
    f = union(f, union(an, col, r=.12), r=.36); f = union(f, cylindre(b0 + db * .2, b0 + db * SB, RB + .03, .02), r=.26); f = union(f, cylindre(c0 + dc * .3, c0 + dc * SC, RC + .09, .025), r=.16)
    # talon de l'anneau, puis equerre de recentrage : panneau et ame effilee
    H2 = lambda M: K.H2T @ M; Mt = H2(repere(TOLE["p"], TOLE["d"], (-1, 0, 0))); L = TOLE["p"][0] - TOLE["x1"]; e, l = TOLE["e"], TOLE["l"]                             # X vers l'interieur, Z vers l'avant ; Y = Z x X vers le bas
    r0 = (Mt @ np.array([0, 0, 0, 1.0]))[:3]; Mh = Mt @ repere((0, 0, 0), (0, 1, 0), (1, 0, 0))                                                                     # Mh : contour (X, -Z), epaisseur vers le bas
    pan = prisme([(x, -z) for x, z in adouci([(-.45, 0), (L, 0), (L, l), (.02, l), (-.45, l - .45)], [0, .14, .30, .05, .05], 20)], Mh, 0, e, .012)
    ame = prisme(adouci([(-.45, 0), (L - .02, 0), (L - .02, e), (.0, .83), (-.45, .83)], [0, .02, .05, .10, 0], 30), Mt, 0, e, .012); tole = union(pan, ame, r=.13)
    trou = (Mt @ np.array([.74, 0, l * .60, 1.0]))[:3]; ny = Mt[:3, 1]; tole = moins(tole, cylindre(trou - ny * .5, trou + ny * .5, .21, 0), cylindre(trou - ny * .02, trou + ny * .10, .31, 0, .21), r=.0)
    tal = prisme(adouci([(Y0 + .30, Z0 + 1.0), (r0[1] - .02, r0[2] + .03), (Y0 - .80, r0[2] + .10), (Y0 - 1.20, Z0 + .83), (Y0 - .6, Z0 + .3)], .05), PYZ, 6.56, 7.02, .03)
    f = union(union(f, tal, r=.06), tole, r=.05)
    # usinages : faces de la douille, face interieure de l'anneau, cuvette exterieure, alesages
    f = moins(f, cylindre((XD, yh, ZD), (XD, yh + 1.6, ZD), 1.12, 0), cylindre((XD, yb - 1.6, ZD), (XD, yb, ZD), 1.0, 0), cylindre((4.5, Y0, Z0), (xa, Y0, Z0), R + .055, 0))
    f = moins(f, tourne([(xb + 1.2, 0), (xb + 1.2, 1.345), (xb - .005, 1.335), (7.05, .95), (7.05, .90), (5.5, .90), (5.5, 0)], repere((0, Y0, Z0), (1, 0, 0), (0, 1, 0)), 0), r=.0)
    return moins(f, cylindre((XD, yb - .1, ZD), (XD, yh + .1, ZD), .35, 0), cylindre((XD, yh - .62, ZD), (XD, yh + .1, ZD), .60, 0), cylindre((XD, yb - .1, ZD), (XD, yb + .62, ZD), .60, 0))


def chape():
    """Bout arriere de la patte A (repere MA) : large chape a deux oreilles, plats usines sur les flancs, gorge a fond rond."""
    f = tourne([(-1.6, 0), (-1.6, 1.17), (.98, 1.17), (1.92, .82), (2.34, .80), (2.34, 0)], I4, 0); f = inter(f, prisme(adouci([(-.86, -1.12), (3, -1.12), (3, 1.12), (-.86, 1.12)], [.86, 0, 0, .86], 12), repere((0, 0, 0), (1, 0, 0), (0, 0, 1)), -1.05, 1.05, .03), r=.03)
    f = moins(f, prisme(adouci([(-2.5, -.52), (.82, -.52), (.82, .52), (-2.5, .52)], [0, .40, .40, 0], 15), repere((0, 0, 0), (0, 1, 0), (0, 0, 1)), -2, 2, 0), r=.03); return moins(f, cylindre((-2, 0, 0), (2, 0, 0), .33, 0))


def fourche(r):
    """Bout des pattes B et C (repere MFB, MFC) : embout plein, deux meplats en cuillere, fente, bout rond."""
    e = .33; h = r - .06; f = inter(cylindre((0, 0, -1), (0, 0, 2.75), r + .015, 0), prisme(adouci([(-.50, -h), (4, -h), (4, h), (-.50, h)], [h * .94, 0, 0, h * .94], 15), repere((0, 0, 0), (1, 0, 0), (0, 0, 1)), -1, 1, .03), r=.05); Mz = repere((0, 0, 0), (0, 1, 0), (0, 0, 1))
    for s in (1, -1): f = moins(f, prisme(adouci([(-2, s * e), (1.02, s * e), (1.50, s * (e + .05)), (1.95, s * (r + .25)), (-2, s * (r + .25))], [0, .3, .25, 0, 0], 15), Mz, -2, 2, 0), r=.02)
    return moins(f, prisme(adouci([(-2, -.10), (1.26, -.10), (1.26, .10), (-2, .10)], [0, .095, .095, 0], 30), Mz, -2, 2, 0), cylindre((-2, 0, 0), (2, 0, 0), .20, 0))


def _tubes():
    """Tubes, cordons de soudure, bagues d'acier des chapes, bouchons d'event."""
    p = tige(SA - .07, LA - 2.24, RA, 28, BLANC, .01).T(repere(A0, DA)) + tige(SB - .07, LB - 2.68, RB, 22, BLANC, .01).T(repere(B0, DB)) + tige(SC - .20, LC - 2.68, RC, 24, BLANC, .01).T(repere(C0, DC))
    for o, d, s, r, g in ((A0, DA, SA, RA, 0), (A0, DA, LA - 2.24, RA, 1), (B0, DB, SB, RB + .015, 2), (B0, DB, LB - 2.70, RB, 3), (C0, DC, 2.24, RC, 4), (C0, DC, LC - 2.70, RC, 5)): p = p + cordon(o + d * s, d, r, g=g)
    for x in (.785,): p = p + anneau(-x - .275, -x + .275, .29, .35, 14, ACIER, .01).T(MA @ repere((0, 0, 0), (1, 0, 0))) + anneau(x - .275, x + .275, .29, .35, 14, ACIER, .01).T(MA @ repere((0, 0, 0), (1, 0, 0)))
    for M in (MFB, MFC): p = p + sum_(anneau(s * .215 - .125, s * .215 + .125, .155, .22, 12, ACIER, .01).T(M @ repere((0, 0, 0), (1, 0, 0))) for s in (1, -1))
    for o, d, r, s in ((B0, DB, RB, 3.6), (C0, DC, RC, 3.5)): p = p + revolution([(-.05, 0), (-.05, .085), (.03, .08), (.055, .04), (.055, 0)], 8, BLANC).T(repere(o + d * s + norme(np.cross(d, (1, 0, 0))) * -r, norme(np.cross(d, (1, 0, 0))) * -1))
    return p


def sum_(g): return somme(list(g))


def attache(c):
    n = "ATTACHE_G" if c > 0 else "ATTACHE_D"; f = noeud()
    a = usine(f, (3.05, 25.70, -3.75), (8.45, 31.0, 5.05), n + "_noeud", 2100, BLANC, K.T2H, .05, cote=c); b = usine(chape(), (-1.2, -1.2, -.95), (1.2, 1.2, 2.40), n + "_chape", 460, BLANC, MA, .05, cote=c)
    d = [usine(fourche(r), (-.75, -.75, -.6), (.75, .75, 2.8), n + "_f%d" % i, 330, BLANC, M, .04, cote=c) for i, (r, M) in enumerate(((RB, MFB), (RC, MFC)))]; p = _tubes(); return reunit(n, a, b, *d, p if c > 0 else p.T(S4))


def platine():
    """Platine usinee du palier de l'arbre des trappes (repere MP, x compte vers l'exterieur) : ame, semelle percee posee sur la patte, aile exterieure, bossage de rotule, nervure."""
    Mx = repere((0, 0, 0), (1, 0, 0), (0, 0, 1)); xt = lambda w: A1[0] + (A0[0] - A1[0]) * ((MP @ np.array([0, 0, w, 1.0]))[2] - A1[2]) / (A0[2] - A1[2]) - 4.50                 # position en x de l'axe de la patte
    am = prisme([(w, -v) for w, v in adouci([(-.57, -1.24), (.20, -1.24), (.34, -1.06), (2.32, -1.03), (2.46, -1.24), (2.98, -1.24), (3.12, -1.0), (4.53, -.90), (4.86, .34), (4.80, .47), (-.57, .47)], [.28, .22, .12, .12, .24, .24, .12, .05, .10, .03, .03], 30)], Mx, -.15, .05, .02)
    xe = [xt(w) + RA + .15 for w in (-.52, 3.10)]; My = repere((0, 0, 0), (0, 1, 0), (0, 0, 1)); se = prisme(adouci([(-.52, -.15), (4.80, -.15), (4.80, .02), (3.62, .86), (3.20, 1.02), (3.10, xe[1]), (-.52, xe[0])], [.02, .02, .05, .5, .35, .05, .05], 20), My, .30, .47, .02)
    v0 = (MP[:3, 1] @ (A0 - MP[:3, 3])) ; ail = lambda P: np.maximum(prisme(adouci([(-.52, -.47), (3.10, -.47), (3.10, .92), (3.02, 1.28), (2.44, 1.28), (2.30, 1.0), (.20, 1.0), (.06, 1.28), (-.44, 1.28), (-.52, .92)], [.02, .02, .1, .28, .28, .12, .12, .28, .28, .1], 30), Mx, -3, 6, .0)(P), np.abs(P[:, 0] - (xe[0] + (xe[1] - xe[0]) * (P[:, 2] + .52) / 3.62) + .065) - .065)
    bos = prisme([(w, -v) for w, v in adouci([(-.57, -.70), (.81, -.70), (.81, .60), (-.57, .60)], [.06, .06, .03, .55], 15)], Mx, -.25, .25, .025); ner = prisme([(.05, -.35), (.25, -.78), (.25, -.40), (xe[0] - .1, -.40), (xe[0] - .1, -.35)], repere((0, 0, .725), (0, 0, 1), (1, 0, 0)), -.075, .075, .01)
    f = union(am, se, r=.10); f = union(f, ail, r=.05); f = union(f, bos, r=.05); f = union(f, ner, r=.07)
    pb = lambda w, v, r, x0, x1: cylindre((x0, v, w), (x1, v, w), r, .02); f = union(f, pb(-.12, -1.0, .27, -.2, .10), pb(4.23, -.70, .30, -.24, .05), r=.06)
    return moins(f, cylindre((.5 * (xe[0] + .05), -2, 2.07), (.5 * (xe[0] + .05), 2, 2.07), .65, 0), cylindre((-1, 0, 0), (1, 0, 0), .455, 0), cylindre((-1, -.92, 2.71), (-.06, -.92, 2.71), .265, 0)), xt, xe


def platines():
    f, xt, xe = platine(); L = [usine(f, (-.32, -1.35, -.64), (xe[1] + .1, .85, 4.95), "ATTACHE_PLATINES_%d" % c, 1000, GRIS, MP, .045, cote=c) for c in (1, -1)]; X = lambda x, v, w, s=1: repere((x, v, w), (s, 0, 0), (0, 0, 1)); p = Piece()
    # gros axe dore, petit axe a trou de goupille, vis a tete fendue, entretoises entre l'ame et la patte
    p = p + revolution([(-.05, 0), (-.05, .23), (.86, .23), (.90, .19), (.90, 0)], 16, "cadmium_jaune").T(X(-.10, -1.0, -.12, -1)) + revolution([(-.05, 0), (-.05, .29), (.12, .255), (.40, .25), (.42, .18), (.80, .18), (.84, .15), (.84, 0)], 14, GRIS).T(X(-.10, -.70, 4.23, -1)) + tige(-.004 - .20, .20, .055, 6, "mastic_noir", .005).T(repere((-.76, -.70, 4.23), (0, 1, 0)))
    p = p + revolution([(-.04, 0), (-.04, .25), (.03, .25), (.05, .23), (.05, 0)], 14, ACIER).T(X(-.075, -.92, 2.71, -1)) + boite((-.20, .20), (-.026, .026), (.045, .056), fin=NOIR).T(X(-.075, -.92, 2.71, -1) @ rot("Z", 25))
    for w, v in ((-.12, -1.0), (2.71, -.92)): d = xt(w) - RA; p = p + tige(.03, d + .20, .25, 14, GRIS, .02).T(X(0, v, w))
    for w in (-.19, 2.73): x = xe[0] + (xe[1] - xe[0]) * (w + .52) / 3.62; p = p + vis6(.38, .17, "visserie", .04).T(X(x, -.98, w))
    return reunit("ATTACHE_PLATINES", *L, p.T(MP), p.T(MP).T(S4))


def rotules():
    Mx = K.T2H @ repere((6.78, Y0, Z0), (1, 0, 0), (0, 1, 0)); P = K.PALIER; r, rb, ra = P["r_bague"], P["r_bille"], P["alesage"]
    p = revolution([(-.265, .70), (-.265, r - .02), (-.245, r), (.265, r), (.265, .70), (.13, rb + .012), (-.13, rb + .012)], 28, ACIER, ferme=True, seuil=40, fins=[ACIER, ACIER, ACIER, ACIER, NOIR, ACIER, NOIR])
    p = p + revolution([(-.37, ra), (-.37, .645), (-.35, .665), (-.19, .742), (0, rb), (.19, .742), (.35, .665), (.37, .645), (.37, ra)], 28, ACIER, ferme=True, seuil=40, fins=[ACIER] * 8 + [NOIR]); p = p.T(Mx); q = Piece()
    q = q + revolution([(-.255, .355), (-.255, .475), (.255, .475), (.255, .355), (.10, .405), (-.10, .405)], 18, ACIER, ferme=True, seuil=40, fins=[NOIR, ACIER, NOIR, ACIER, ACIER, ACIER]) + revolution([(-.33, .30), (-.33, .355), (-.18, .355), (0, .395), (.18, .355), (.33, .355), (.33, .30)], 18, ACIER, ferme=True, seuil=40)
    for k in range(6): q = q + boite((.505, .53), (-.07, .07), (-.275, -.24), fin=NOIR).T(rot("Z", 60 * k + 20))                                          # six coups de matage autour de la bague
    q = q.T(MP @ repere((0, 0, 0), (1, 0, 0), (0, 0, 1))); return p + p.T(S4) + q + q.T(S4)


def paliers():
    """Cages a aiguilles aux deux bouts de chaque douille : bord brun, aiguilles visibles."""
    d = K.DIR_DOUILLE["y"]; p = Piece()
    for y, s in ((d[1], 1), (d[0], -1)):
        M = K.T2H @ repere((XD, y, ZD), (0, s, 0), (1, 0, 0)); p = p + revolution([(-.50, .47), (-.50, .62), (.05, .62), (.075, .60), (.075, .49), (.03, .47)], 28, "acier_chaud", ferme=True, seuil=30).T(M); n = 18; V, F, UV = [], [], []
        for j in range(2 * n):                                                  # couronne d'aiguilles : dents et creux alternes
            t = math.pi * (j + .5) / n; r0 = .345 if (j // 1) % 2 else .385; V += [(r0 * math.cos(t), r0 * math.sin(t), .02), (.485 * math.cos(t), .485 * math.sin(t), .02 if j % 2 else -.02), (.485 * math.cos(t), .485 * math.sin(t), -.45), (r0 * math.cos(t), r0 * math.sin(t), -.45)]
        for j in range(2 * n):
            k = (j + 1) % (2 * n)
            for i in range(4): l = (i + 1) % 4; F.append((4 * j + i, 4 * k + i, 4 * k + l, 4 * j + l)); UV.append([(j * .08, i * .2), (j * .08 + .08, i * .2), (j * .08 + .08, i * .2 + .2), (j * .08, i * .2 + .2)])
        p = p + Piece().ajoute(V, F, UV, ACIER).T(M)
    return p + p.T(S4)


CLOISON = -74.85                                    # face avant de la cloison pare-feu
BASE_A, BASE_B = dict(x=(4.62, 6.95), y=(-16.52, -13.75)), dict(x=(15.15, 17.05), y=(-12.75, -10.70))


def ferrures():
    """Ferrures ou se boulonnent les trois bouts de chaque attache : deux sur la cloison, une oreille sous le tube bas du bati moteur [E]."""
    L = []
    for c in (1, -1):
        Mf = repere(A1, MA[:3, 0], (0, 0, 1)); z = CLOISON - A1[2]; bx, by = BASE_A["x"], BASE_A["y"]; f = prisme(enveloppe([(0, 0, .64), (z + .1, A1[1] - by[1] + .35, .15), (z + .1, A1[1] - by[0] - .30, .15)], 28), Mf, -.46, .46, .03)
        poche = prisme(rentre(enveloppe([(-.75, 0, .35), (z + .35, A1[1] - by[1] + .75, .12), (z + .35, A1[1] - by[0] - .55, .12)], 24), .0), Mf, .16, 2, .0); po2 = prisme(rentre(enveloppe([(-.75, 0, .35), (z + .35, A1[1] - by[1] + .75, .12), (z + .35, A1[1] - by[0] - .55, .12)], 24), .0), Mf, -2, -.16, .0)
        f = moins(f, poche, po2, r=.04); base = pave(tra(sum(bx) / 2, sum(by) / 2, CLOISON + .012 + .13), bx[1] - bx[0], by[1] - by[0], .26, .05); f = moins(union(f, base, r=.12), cylindre(A1 - MA[:3, 0] * 2, A1 + MA[:3, 0] * 2, .285, 0))
        L.append(usine(f, (bx[0] - .05, by[0] - .1, CLOISON - .05), (bx[1] + .05, by[1] + .1, A1[2] + .75), "ferrure_A", 520, "cadmium_jaune", None, .05, cote=c))
        Mb = repere(B1, MFB[:3, 0], (0, 0, 1)); z = CLOISON - B1[2]; bx, by = BASE_B["x"], BASE_B["y"]; f = prisme(enveloppe([(0, 0, .42), (z - .05, .75, .2), (z - .05, -.05, .2)], 24), Mb, -.078, .078, .015)
        f = union(f, pave(tra(sum(bx) / 2, sum(by) / 2, CLOISON + .012 + .09), bx[1] - bx[0], by[1] - by[0], .18, .04), r=.10); f = moins(f, cylindre(B1 - MFB[:3, 0], B1 + MFB[:3, 0], .15, 0))
        L.append(usine(f, (bx[0] - .05, by[0] - .1, CLOISON - .05), (bx[1] + .05, by[1] + .4, B1[2] + .5), "ferrure_B", 300, "cadmium_jaune", None, .045, cote=c))
        Mc = repere(C1, MFC[:3, 0], (0, 0, 1)); q = bloc(adouci([tuple(v) for v in enveloppe([(0, 0, .42), (.85, -.95, .08), (-.85, -.95, .08), (.7, -1.35, .06), (-.7, -1.35, .06)], 20)], 0), -.078, .078, .02, BLANC, bas=.02, trous=[cercle(0, 0, .152, 14)]).T(Mc)
        for s in (1, -1): a, b = pt(Mc, .88, -.86, s * .11), pt(Mc, -.88, -.86, s * .11); q = q + balaye([a, (a + b) / 2, b], .07, 6, BLANC)
        L.append(q if c > 0 else q.T(S4))
    return reunit("ATTACHE_FERRURES", *L)


def boulons():
    p = Piece(); M = MA @ repere((0, 0, 0), (1, 0, 0), (0, 0, 1)); f = "cadmium_jaune"
    p = p + (tige(-1.30, 1.14, .278, 16, f, .02) + six_pans(.84, .26, fin=f).T(repere((0, 0, -1.10), (0, 0, -1))) + tige(1.045, 1.11, .56, 16, f, .015).T(rot("X", 180))).T(M) + ecrou_goupille(.84, .28, .27, f).T(M @ tra(0, 0, 1.06))
    for Mk in (MFB, MFC): M = Mk @ repere((0, 0, 0), (1, 0, 0), (0, 0, 1)); p = p + (tige(-.42, .42, .148, 12, f, .01) + tige(.335, .385, .30, 12, f, .01).T(rot("X", 180)) + six_pans(.44, .17, fin=f).T(repere((0, 0, -.37), (0, 0, -1)))).T(M) + ecrou_goupille(.44, .18, .145, f, .14).T(M @ tra(0, 0, .345))
    for B, d, e, L in ((BASE_A, .44, .272, [(.33, .30), (.33, -.32), (-.36, .30), (-.36, -.32)]), (BASE_B, .38, .192, [(.28, .28), (.28, -.28), (-.28, .28), (-.28, -.28)])):
        for dx, dy in L: x = B["x"][0] + dx if dx > 0 else B["x"][1] + dx; y = B["y"][0] + dy if dy > 0 else B["y"][1] + dy; p = p + (vis6(d, .20, f, .04, 10) + tige(.20, .34, .30 * d, 8, f, .02)).T(tra(x, y, CLOISON + e))
    return p + p.T(S4)


def pieces():
    d = lambda p, nom, os_, libelle, ref, ecl, **k: dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, **k); C, T = "VERIN_CORPS", "VERIN_TIGE"
    return [
        d(corps_fut(), "VERIN_CORPS_FUT", C, "Corps du vérin hydraulique qui rentre et sort la jambe", "[O] [V]", (-9, 0, -2), densite=1.1, niv=5),
        d(palier_ar(), "VERIN_PALIER_AR", C, "Rotule arrière du vérin, dans la langue du corps", "[O]", (-13, 0, -2)),
        d(contacts(), "VERIN_CONTACTS", C, "Contacts électriques qui signalent le vérin sorti ou rentré et verrouillé", "[O] ; place du contact arrière [E]", (-9, 5, -2), densite=1.2),
        d(tuyaux(), "VERIN_TUYAUX", C, "Tuyaux rigides et raccords qui alimentent les deux chambres du vérin", "[O] ; trajet [E]", (-9, 7, -2)),
        d(visserie(), "VERIN_VISSERIE", C, "Vis à six pans creux des contacts et de la platine sous le nez", "[O] [V]", (-9, 3, -2), niv=1),
        d(tige_chrome(), "VERIN_TIGE_CHROME", T, "Tige chromée du vérin, elle pousse et tire la jambe", "[O]", (-9, 0, 4), niv=5),
        d(oeil(), "VERIN_OEIL", T, "Œil de la tige, à rotule, monté sur l'axe chromé de la jambe", "[O] [P]", (-9, 0, 9), densite=1.3, niv=5),
        d(contre_ecrou(), "VERIN_CONTRE_ECROU", T, "Contre-écrou qui bloque l'œil au bout de la tige", "[O]", (-9, 0, 6.5)),
        d(support_ar(), "VERIN_SUPPORT_AR", "FIXE", "Ferrure en chape de la paroi droite : elle retient l'arrière du vérin", "[E] ; place [V]", (-14, 0, -6), atlas="S"),
        d(flexibles(), "VERIN_FLEXIBLES", "FIXE", "Flexibles hydrauliques du vérin et gaines anti-feu le long de la paroi droite", "[V] ; trajet [E]", (-14, 6, -6), atlas="S"),
        d(attache(1), "ATTACHE_G", "FIXE", "Attache gauche de la jambe : trépied de tubes d'acier soudés", "[C]", (9, 3, 0), atlas="S", densite=1.2, niv=5),
        d(attache(-1), "ATTACHE_D", "FIXE", "Attache droite de la jambe : trépied de tubes d'acier soudés", "[C]", (-9, 3, 0), atlas="S", densite=1.2, niv=5),
        d(platines(), "ATTACHE_PLATINES", "FIXE", "Platines usinées qui portent les paliers de l'arbre des trappes", "[C]", (0, 8, -3), atlas="S", densite=1.2),
        d(rotules(), "ATTACHE_ROTULES", "FIXE", "Rotules en acier : paliers des tourillons de la jambe et de l'arbre des trappes", "[C]", (0, 5, 4), atlas="S", densite=1.2),
        d(paliers(), "ATTACHE_PALIERS", "FIXE", "Cages à aiguilles des arbres de direction", "[C]", (0, 6, 2), atlas="S"),
        d(ferrures(), "ATTACHE_FERRURES", "FIXE", "Ferrures des attaches sur la cloison pare-feu et sur le bâti moteur", "[E]", (0, 4, -8), atlas="S"),
        d(boulons(), "ATTACHE_BOULONS", "FIXE", "Boulons des attaches, écrous à créneaux et goupilles", "[C] ; vis de cloison [E]", (0, 6, -10), atlas="S", niv=1)]
