# -*- coding: utf-8 -*-
"""Moyeu 295, cylindre 40, tige de pas, systeme beta, cloison arriere, degivrage. Le mecanisme enferme dans le moyeu (piston, fourche, ressort, roulements) a ete retire : rien ne le montrait.
Repere helice : x droite vu de face, y haut, z vers le nez (pouces). Pieces mobiles au calage milieu."""
import math
import numpy as np
import cotes as C
from geo import *
from pieces_pale import mat_pale
from formes import balaye, souple, bloc, rect, repere, ecrou, bombee


def au(R, deg, z=0.0, spin=None):
    """Pose une piece d'axe Z a (R, theta), tournee de `spin` (theta par defaut)."""
    x, y = polaire(R, deg)
    return tra(x, y, z) @ rot("Z", deg if spin is None else spin)


# ------------------------------------------------------------------ moyeu
def contour_plats(n_arc=5, n_creux=14, n_face=1):
    """Section du moyeu dans le plan des pales : faces de douille, bossages, creux."""
    pts = []; rb = C.R_BOSSAGE; Rb = C.R_BOULON_MOYEU; al = C.A_BOULON_MOYEU
    cb = np.array([Rb * math.cos(al * RAD), Rb * math.sin(al * RAD)])                 # centre du bossage, repere du plat
    lo, hi = Rb, 60.0                                                               # cercle du creux tangent aux deux bossages
    for _ in range(80):
        D = (lo + hi) / 2; e = math.hypot(D - cb[0], cb[1]) - (D - C.R_CREUX_PLAT + rb)
        lo, hi = (D, hi) if e > 0 else (lo, D)
    rs = D - C.R_CREUX_PLAT; ct = np.array([D, 0.0])
    for th in C.THETA_PLATS:
        c, s = math.cos(th * RAD), math.sin(th * RAD)
        P = lambda q: (q[0] * c - q[1] * s, q[0] * s + q[1] * c)
        v = ct - cb; a_c = math.degrees(math.atan2(v[1], v[0]))                       # vers le creux, bossage du haut
        a_f = 36.0                                                                    # normale a la face de douille voisine (+36)
        loc = []
        a_b0, a_b1 = -a_f, -a_c                                                       # bossage du bas (symetrique)
        loc += [(cb[0] + rb * math.cos(t * RAD), -cb[1] + rb * math.sin(t * RAD)) for t in np.linspace(a_b0, a_b1, n_arc + 1)]
        t0 = math.degrees(math.atan2(-cb[1] - ct[1], cb[0] - ct[0])) % 360; t1 = math.degrees(math.atan2(cb[1] - ct[1], cb[0] - ct[0])) % 360
        loc += [(ct[0] + rs * math.cos(t * RAD), ct[1] + rs * math.sin(t * RAD)) for t in np.linspace(t0, t1, n_creux + 1)[1:-1]]
        loc += [(cb[0] + rb * math.cos(t * RAD), cb[1] + rb * math.sin(t * RAD)) for t in np.linspace(a_c, a_f, n_arc + 1)]
        pts += [P(q) for q in loc]
    return pts


def moyeu(n=64):
    """Rend deux objets Blender : demi-moyeu avant et arriere."""
    fin = "alu_moyeu"; K = dict(souder=0)
    noyau = [(-3.66, 0), (-3.66, C.R_FLASQUE - .05), (-3.61, C.R_FLASQUE), (-3.26, C.R_FLASQUE), (-3.10, 2.95), (-3.06, 3.20), (-3.06, 3.62),
             (-2.96, 3.73), (-2.80, 3.86), (-1.50, 5.02), (1.50, 5.02), (2.80, 3.86), (2.96, 3.73), (C.A_FACE_AV, C.R_FACE_AV), (C.A_FACE_AV, 0)]
    corps = objet(revolution(noyau, 90, fin), "corps", **K); ajouts = []
    ajouts.append(objet(extrusion(contour_plats(), -C.E_PLAT, C.E_PLAT, fin=fin), "plats", **K))
    for th in C.THETA_PLATS:
        for s in (-1, 1):
            ajouts.append(objet(tige(-C.E_PLAT - .05, C.E_PLAT + .05, C.R_BOSSAGE - .02, 24, fin, .02).T(au(C.R_BOULON_MOYEU, th + s * C.A_BOULON_MOYEU)), "bos", **K))
    for k in range(5):
        ajouts.append(objet(revolution(C.FUT[:1] + C.FUT if False else [(C.FUT[0][0], 0)] + C.FUT + [(0, 0)], n, fin).T(mat_pale(k, 0)), "fut", **K))
    booleen(corps, ajouts, "UNION"); jette(*ajouts)
    # face de chaque douille arasee, alesages, cavite centrale
    coupes = []
    for k in range(5):
        coupes.append(objet(revolution([(C.R_FACE_DOUILLE, 0), (C.R_FACE_DOUILLE, 2.44)] + [(C.R_FACE_DOUILLE + .0, 2.44), (6.6, 2.44), (6.6, 0)][1:], n, fin).T(mat_pale(k, 0)), "arase", **K))
        prof = [(6.40, 0), (6.40, 1.98), (5.99, 1.98 - .10), (5.91, 1.80)] + C.ALESAGE[1:] + [(2.60, 0)]
        coupes.append(objet(revolution(prof, n, "alu_interne").T(mat_pale(k, 0)), "alesage", **K))
    cav = [(-2.59, 0), (-2.59, 3.05), (-2.30, 3.45), (-1.90, 3.62), (1.95, 3.62), (2.45, 3.20), (2.45, C.R_OUVERTURE_AV), (3.02, C.R_OUVERTURE_AV), (3.20, C.R_OUVERTURE_AV + .10), (3.20, 0)]
    coupes.append(objet(revolution(cav, 72, "alu_interne"), "cavite", **K))
    booleen(corps, coupes); jette(*coupes)
    # godets de ressort beta, a l'arriere
    god = [objet(tige(-3.02, -1.95, .56, 28, fin, .06).T(au(C.R_TIGE, t)), "godet", **K) for t in C.THETA_BETA]
    god += [objet(tige(-2.70, -2.10, .34, 20, fin, .05).T(au(C.R_TIGE, t)), "guide", **K) for t in C.THETA_GUIDE]
    booleen(corps, god, "UNION"); jette(*god)
    per = []
    P_ = lambda p, nom: per.append(objet(p, nom, **K))
    for t in C.THETA_BETA:
        P_(tige(1.85, 3.4, .345, 24, fin, 0).T(au(C.R_TIGE, t)), "tb"); P_(tige(-4.2, -2.07, .455, 24, fin, 0).T(au(C.R_TIGE, t)), "tbr"); P_(tige(-2.4, -1.5, .17, 16, fin, 0).T(au(C.R_TIGE, t)), "tbp")
    for t in C.THETA_GUIDE:
        P_(tige(2.3, 2.80, .205, 16, fin, 0).T(au(C.R_TIGE, t)), "tg"); P_(tige(-2.50, -2.0, .205, 16, fin, 0).T(au(C.R_TIGE, t)), "tg")
    for t in C.TROUS_AV:
        P_(tige(2.62, 3.4, .125, 12, fin, 0).T(au(C.R_TROUS_AV, t)), "ta")
    for th in C.THETA_PLATS:
        for s in (-1, 1):
            P_(tige(-2.2, 2.2, .20, 16, fin, 0).T(au(C.R_BOULON_MOYEU, th + s * C.A_BOULON_MOYEU)), "tbo")
        for z in (-.80, .80):                                  # graisseurs 470 et bouchons 471
            P_(tige(0, .5, .25, 16, fin, 0).T(au(C.R_CREUX_PLAT - .06, th, z) @ rot("Y", 90)), "lam"); P_(tige(-.6, .3, .12, 12, fin, 0).T(au(C.R_CREUX_PLAT, th, z) @ rot("Y", 90)), "tgr")
    for k in range(5):                                         # trous d'equilibrage
        for sx in (-1, 1):
            for sz in (-1, 1):
                P_(tige(5.6, 6.3, .095, 10, fin, 0).T(mat_pale(k, 0) @ tra(sx * 1.73, sz * 1.26)), "eq")
    for i in range(8):
        P_(tige(-4.0, -2.2, .285, 20, fin, 0).T(au(C.R_CERCLE_FLASQUE, 22.5 + 45 * i)), "tf")
    P_(tige(-4.0, -2.2, .78, 32, fin, 0), "centre")
    P_(tige(-4.0, -3.44, 1.12, 40, fin, 0), "lamage")
    booleen(corps, per); jette(*per)
    moities = []
    for nom, s in (("MOYEU_AV_295", 1), ("MOYEU_AR_295", -1)):
        o = corps.copy(); o.data = corps.data.copy(); o.name = nom; bpy.context.scene.collection.objects.link(o)
        g = 0.004; demi = objet(boite((-12, 12), (-12, 12), (g, 12) if s > 0 else (-12, -g), fin), "demi", **K)
        booleen(o, [demi], "INTERSECT"); jette(demi); ouv = nettoie(o); o["ouvert"] = ouv; moities.append(o)
    jette(corps)
    return moities


def visserie_moyeu():
    p = Piece(); g = Piece(); e = C.E_PLAT + .05
    for i, th in enumerate(C.THETA_PLATS):
        for s in (-1, 1):
            M = au(C.R_BOULON_MOYEU, th + s * C.A_BOULON_MOYEU)
            b = tube(e, e + .06, .19, .33, 18, "cadmium", .01) + six_pans(.56, .25, fin="cadmium", z0=e + .06) + tige(-e - .50, e + .06, .1875, 10, "cadmium")
            b = b + tube(-e - .06, -e, .19, .33, 18, "cadmium", .01) + six_pans(.56, .32, .19, fin="cadmium", z0=0).T(tra(0, 0, -e - .06) @ rot("X", 180))
            p = p + b.T(M)
        M = au(C.R_CREUX_PLAT - .06, th, -.80) @ rot("Y", 90)                          # graisseur et capuchon, cote moteur
        g = g + (six_pans(.30, .16, fin="cadmium") + revolution([(.16, 0), (.16, .10), (.26, .10), (.30, .075), (.36, .10), (.42, .085), (.44, 0)], 12, "caoutchouc")).T(M)
        M = au(C.R_CREUX_PLAT - .06, th, .80) @ rot("Y", 90)                           # bouchon, cote cylindre
        g = g + (six_pans(.30, .12, fin="cadmium") + revolution([(.12, 0), (.12, .10), (.16, .08), (.16, 0)], 12, "cadmium")).T(M)
    return p, g


def boulons_flasque():
    """8 boulons 412 a tete douze pans ; les filets depassent vers l'arbre moteur."""
    p = Piece()
    for i in range(8):
        b = douze_pans(.62, .40, "acier").T(tra(0, 0, -2.59)) + tige(-4.42, -2.55, .275, 14, "acier")
        p = p + b.T(au(C.R_CERCLE_FLASQUE, 22.5 + 45 * i))
    p = p + tube(-3.60, -2.40, C.TIGE[2] + .02, .775, 28, "bronze") + tube(-3.62, -3.46, .80, 1.10, 32, "acier_poli")
    return p


# ------------------------------------------------------------------ cylindre
def cylindre():
    c = C.CYL; rt = c["tube"][2]; ri = c["r_int_tube"]
    prof = [(2.62, ri), (2.62, 2.66), (3.06, 2.66), (3.06, 3.28), (3.09, 3.31), (3.26, 3.31), (3.29, 3.28), (3.29, 2.64), (3.34, 2.54), (3.46, rt), (6.02, rt),
            (6.12, rt + .02), (7.92, 3.03), (8.05, 3.055), (11.06, 3.055), (11.13, 3.09), (11.20, 3.17), (11.26, 3.20), (13.29, 3.20), (13.34, 3.15), (13.34, 3.03),
            (13.31, 3.00), (12.72, 3.00), (12.72, 2.88), (8.40, 2.88), (8.30, 2.78), (8.30, 1.02), (7.75, 1.02), (7.75, ri - .10), (7.65, ri)]
    fin = "peinture_noire"; dedans = "alu_brut"
    fins = [dedans] * 2 + [fin] * 18 + [dedans] * (len(prof) - 20)
    o = objet(revolution(prof, 72, ferme=True, fins=fins), "CYLINDRE_40", souder=0)
    t = [objet(tige(2.9, 3.5, .14, 12, fin, 0).T(au(C.R_TROUS_AV, a)), "t", souder=0) for a in C.TROUS_AV]
    for a in C.THETA_BETA:
        ob = [(-.40, 0)] + [(.40 * math.cos(x * RAD), .40 * math.sin(x * RAD)) for x in ()]
        cont = cercle(0, 0, .40, 14, 90, 270) + [(.8, -.40), (.8, .40)]
        t.append(objet(extrusion(cont, 2.9, 3.6, fin=fin).T(au(C.R_TIGE, a)), "e", souder=0))
    for a in (90, 270):
        t.append(objet(boite((2.6, 3.5), (-.31, .31), (12.62, 13.6), fin).T(rot("Z", a)), "enc", souder=0))
    booleen(o, t); jette(*t); o["ouvert"] = nettoie(o)
    return o


def accessoires_cylindre():
    """Vis 90/95, plaque de butee 60, plaque anti-rotation 50, vis 70/80."""
    vis = Piece()
    for a in C.TROUS_AV:
        vis = vis + (tube(0, .04, .13, .24, 14, "cadmium", .01) + six_pans(.40, .17, fin="cadmium", z0=.04) + tige(-.55, .04, .12, 10, "cadmium")).T(au(C.R_TROUS_AV, a, 3.29))
    z1 = C.A_PLAQUE_BUTEE; z0 = 12.72
    prof = [(z1, .56), (z1, 2.93), (z1 - .05, 2.985), (z0, 2.985), (z0, 2.86), (12.34, 2.86), (12.30, 2.82), (12.30, 1.02), (12.57, 1.02), (12.57, .56)]
    butee = objet(revolution(prof, 64, "alu_brut", ferme=True), "PLAQUE_BUTEE_60", souder=0); tr = []
    for i in range(4):
        for R, a in ((1.28, 12), (1.62, 33), (2.02, 58)):
            tr.append(objet(tige(12.95, 13.4, .085, 10, "alu_brut", 0).T(au(R, a + 90 * i)), "t", souder=0))
    booleen(butee, tr); jette(*tr); butee["ouvert"] = nettoie(butee)
    ext = []                                                       # plaque 50 : anneau a huit lumieres, languette pliee vers l'encoche du bas
    for t in np.linspace(-78, 258, 49):
        ext.append(polaire(2.33, t))
    ext += [(-.30, -2.62), (-.28, -3.06), (.10, -3.06), (.14, -2.55)]
    lum = [cercle(0, 0, 1.65, 40)]
    for i in range(8):
        a = 13 + 45 * i
        lum.append(cercle(0, 0, 2.105, 5, a - 5.5, a + 5.5) + cercle(0, 0, 1.915, 5, a + 5.5, a - 5.5))
    e = z1 + .09
    p50 = extrusion(ext, z1, e, lum, "acier") + boite((-.28, .10), (-3.13, -3.04), (12.72, e), "acier")
    v50 = Piece()
    for i in range(4):
        v50 = v50 + (tube(0, .035, .13, .22, 14, "cadmium", .01) + douze_pans(.30, .20, "cadmium", 1.2, .05).T(tra(0, 0, .035))).T(au(2.01, 13 + 90 * i, e))
    return vis, butee, p50, v50


# ------------------------------------------------------------------ ensemble mobile
def tige_270():
    z0, z1, r = C.TIGE; g = C.A_COUPELLE - .42
    prof = [(z0, .22), (z0, r - .03), (z0 + .03, r), (g - .13, r), (g - .13, r - .07), (g + .13, r - .07), (g + .13, r), (C.PISTON[0] - .01, r), (C.PISTON[0] - .01, r - .02),
            (z1 - 1.75, r - .02), (z1 - 1.70, r - .05), (z1 - .06, r - .05), (z1, r - .11), (z1, .16), (z1 - .5, .16), (z1 - .5, .22)]
    return revolution(prof, 32, "acier_poli", ferme=True)


def ecrous_avant():
    a = C.A_ECROUS_AV
    p = Piece()
    for i, s in ((0, 8), (1, 23)):
        n = six_pans(1.50, .27, C.TIGE[2] - .05, "cadmium", deux_faces=True, n_trou=24).T(tra(0, 0, a + .29 * i) @ rot("Z", s))
        p = p + n
    return p


# ------------------------------------------------------------------ systeme beta
def beta_mobile():
    """Tiges 550, manchons 540, ecrous 530/610, guides 605."""
    m0, L = C.A_MANCHON, C.L_MANCHON; m1 = m0 + L; ea = .16; ep = C.ANNEAU_630[2]; av = C.ANNEAU_620["avant"]
    tiges, manchons, ecrous = Piece(), Piece(), Piece()
    for t in C.THETA_BETA:
        M = au(C.R_TIGE, t)
        tiges = tiges + tige(av - .42, m1 + 2 * ea + ep + .16, .156, 14, "acier_poli", .025).T(M)
        manchons = manchons + (tube(m0, m1 - .30, .165, .33, 24, "acier", .03) + six_pans(.60, .32, .165, "acier", z0=m1 - .32, deux_faces=False)).T(M)
        n = six_pans(.50, ea, .150, "cadmium", deux_faces=True)
        ecrous = ecrous + (n.T(tra(0, 0, m1)) + n.T(tra(0, 0, m1 + ea + ep) @ rot("Z", 14)) + n.T(tra(0, 0, av) @ rot("Z", 30))).T(M)
        ecrous = ecrous + revolution([(av + .16, .16), (av + .16, .42), (av + .50, .42), (av + .54, .38), (av + .54, .29), (av + .70, .27), (av + .70, .16)], 24, "bronze", ferme=True).T(M)
    return tiges, manchons, ecrous


def anneau_630():
    ri, re, e = C.ANNEAU_630; z = C.A_MANCHON + C.L_MANCHON + .16
    int_ = []
    th = sorted(t % 360 for t in C.THETA_BETA)
    for i, t in enumerate(th):                                     # contour interieur avec trois pattes
        t2 = th[(i + 1) % 3] + (360 if i == 2 else 0)
        patte = [polaire(ri, t - 9), polaire(ri - .06, t - 7.2)] + cercle(*polaire(C.R_TIGE, t), .30, 8, t + 270, t + 90)[::1] + [polaire(ri - .06, t + 7.2), polaire(ri, t + 9)]
        int_ += patte + [polaire(ri, a) for a in np.linspace(t + 9, t2 - 9, int((t2 - t) / 6))[1:-1]]
    return extrusion(cercle(0, 0, re, 72), z, z + e, [int_] + [cercle(*polaire(C.R_TIGE, t), .165, 12) for t in th], "alu_brut")


def anneau_620():
    q = C.ANNEAU_620; a, L, R, ri = q["avant"], q["long"], q["r"], q["r_int"]; fin = "acier_usine"
    prof = [(a, ri), (a, R - .02), (a - .02, R), (a - L + .02, R), (a - L, R - .02), (a - L, R - .20), (a - .16, R - .20), (a - .16, ri)]
    p = revolution(prof, 96, fin, ferme=True)
    for t in C.THETA_BETA:                                         # pattes percees
        c = [(ri + .30, -.62), (ri + .05, -.58)] + cercle(C.R_TIGE - .06, 0, .36, 10, 270, 90) + [(ri + .05, .58), (ri + .30, .62)]
        p = p + extrusion(c, a - .34, a - .001, [cercle(C.R_TIGE, 0, .165, 12)], fin).T(rot("Z", t))
    e = q["e_dent"]; rd = q["dents"]
    for i in range(8):                                             # huit dents axiales et huit obliques
        for t0, dv in ((115.9 - 45 * i, 0.0), (115.9 - 22.5 - 45 * i, 16.5)):
            m = 1 if dv == 0 else 5; de = math.degrees(e / R) / 2; V, F, U = [], [], []
            for s in range(m + 1):
                z = a - L * s / m; t = t0 + dv * s / m
                V += [(*polaire(r, t + d), z) for r, d in ((R - .02, -de), (R - .02, de), (rd, de * .92), (rd, -de * .92))]
            for s in range(m):
                o = 4 * s; l = L / m
                for k in range(4):
                    k2 = (k + 1) % 4; w = (e, .3, e, .3)[k]; x = (0, .4, .9, 1.3)[k]
                    F.append((o + k, o + k2, o + 4 + k2, o + 4 + k)); U.append([(x + 300, s * l), (x + w + 300, s * l), (x + w + 300, (s + 1) * l), (x + 300, (s + 1) * l)])
            F.append((3, 2, 1, 0)); U.append([(310, 0), (310 + e, 0), (310 + e, .3), (310, .3)])
            o = 4 * m; F.append((o, o + 1, o + 2, o + 3)); U.append([(312, 0), (312 + e, 0), (312 + e, .3), (312, .3)])
            p = p + Piece().ajoute(V, F, U, fin)
    return p


def ressorts_beta():
    """Un ressort 590 par tige : avant fixe au fond du godet, arriere sur le guide 605."""
    p = Piece(); a = C.ANNEAU_620["avant"] + .54
    for t in C.THETA_BETA:
        p = p + ressort(a, -2.08, .345, .045, 9, n_fil=6, n_tour=12, mortes=1.0).T(au(C.R_TIGE, t))
    return p


# ------------------------------------------------------------------ cloison arriere, bague de degivrage
def cloison_arriere():
    """Cloison 'aft bulkhead' : jante sous le bord du cone, voile embouti, entretoises, bague collectrice."""
    e = .08; j = C.E_CONE + .012; rc = lambda a: float(C.rayon_cone(a)) - j
    ext = [(-3.08, rc(-3.08) - .02), (-3.12, rc(-3.12)), (-3.45, rc(-3.45)), (-3.85, rc(-3.85)), (-4.22, rc(-4.22)), (-4.32, rc(-4.32) - .10), (-4.34, rc(-4.34) - .24)]
    voile = [(-4.30, 9.22), (-4.08, 8.80), (-3.06, 8.10), (-2.94, 7.75), (-2.92, 6.74), (-2.86, 6.58), (-2.74, 6.46), (-2.70, 6.32), (-2.70, 5.74), (-2.74, 5.63), (-2.86, 5.57)]
    L = ext + voile; P = np.array(L); d = np.gradient(P, axis=0); nrm = np.stack([d[:, 1], -d[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    # face interne (vers l'avant et vers l'axe)
    dedans = P + nrm * -e if (P[0] + nrm[0] * -e)[1] < P[0][1] else P + nrm * e
    prof = L + [tuple(q) for q in dedans[::-1]]
    fins = ["alu_poli"] * (len(ext) - 1) + ["alu_brut"] * len(L) + ["alu_brut"] * (len(voile) - 1) + ["alu_poli"] * len(ext)
    fins = (fins + ["alu_brut"] * 99)[:len(prof)]
    p = revolution(prof, 80, ferme=True, fins=fins, seuil=40, repet=5)
    ent = Piece()
    for th in C.THETA_PLATS:                                        # entretoises sur les boulons 430
        for s in (-1, 1):
            M = au(C.R_BOULON_MOYEU, th + s * C.A_BOULON_MOYEU)
            ent = ent + (tube(-2.70 + .08, -C.E_PLAT - .43, .20, .30, 14, "acier", .02) + six_pans(.50, .26, fin="cadmium").T(tra(0, 0, -2.70) @ rot("X", 180))).T(M)
    bague = revolution([(-3.24, 6.78), (-3.24, 7.70), (-3.22, 7.72), (-2.93, 7.72), (-2.93, 6.76), (-3.22, 6.76)], 70, "isolant", ferme=True, repet=5)      # bague collectrice du degivrage [E]
    for r0, r1 in C.PISTES:
        bague = bague + revolution([(-3.235, r0), (-3.27, r0 + .01), (-3.27, r1 - .01), (-3.235, r1)], 70, "cuivre", repet=5)
    return p, ent, bague


def faisceaux_degivrage():
    """Par pale : collier a vis tangente sur coussinet de caoutchouc autour du pied, gaine tressee avec du mou, manchon thermoretractable, trois fils a cosse, barrette a bornes et bride de gaine sur la face avant de la cloison [E].
    Pose de repos ; dans le repere local, x = tangente, y = vers le nez, z = rayon. La gaine suit la pale par un bout et la cloison par l'autre."""
    b = C.BETA_MILIEU * RAD; R = C.R_BARRETTE; noir = "caoutchouc"; dec = tra(.058 * math.cos(b), .058 * math.sin(b))                # le pied de pale est rond a cet endroit, decale de .058 in
    p = revolution([(7.45, 1.46), (7.45, 1.52), (7.47, 1.535), (7.79, 1.535), (7.81, 1.52), (7.81, 1.46)], 32, noir).T(dec)              # coussinet qui deborde du feuillard
    p = p + revolution([(7.53, 1.53), (7.535, 1.560), (7.725, 1.560), (7.73, 1.53)], 32, "acier_poli", seuil=20).T(dec)                  # feuillard
    a = -140 * RAD; er = np.array([math.cos(a), math.sin(a), 0]); V = dec @ repere(er * 1.55 + np.array([0, 0, 7.63]), er, (-er[1], er[0], 0))      # boitier de la vis tangente : vers l'arriere quand la pale est en drapeau, donc au parking, dans la grande ouverture de la decoupe
    p = p + bloc(rect(.34, .27, .05, pas=45), 0, .20, .035, "acier_poli").T(V) + bloc(rect(.62, .20, .03, pas=45), 0, .045, .015, "acier_poli").T(V)
    vis = revolution([(-.30, 0), (-.30, .062), (-.18, .075), (.17, .075)], 10, "acier") + six_pans(.21, .12, fin="acier", z0=.17) + extrusion(rect(.026, .16), .285, .2945, fin=noir)
    p = p + vis.T(V @ tra(0, 0, .115) @ rot("Y", 90))
    p = p + bloc(rect(.34, .30, .05, pas=45), 1.50, 1.74, .04, noir).T(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 7.62], [0, 0, 0, 1.0]]))                                # depart moule de la gaine
    g = souple([(0, -1.60, 7.62), (.04, -1.88, 7.64), (.34, -2.10, 7.58), (.70, -2.28, 7.34), (.76, -2.42, 7.02), (.52, -2.51, 6.79), (.22, -2.57, 6.73), (.03, -2.61, 6.82), (0, -2.63, 6.92)], .21); n = len(g)
    p = p + balaye(g[:n - 2], .105, 10, "gaine") + balaye(g[n - 4:], np.array([.108, .125, .125, .100])[-len(g[n - 4:]):], 10, noir)                                      # gaine tressee, puis manchon thermoretractable
    k = int(np.argmin(np.linalg.norm(g - np.array([.52, -2.51, 6.79]), axis=1))); t = g[k + 1] - g[k - 1]; M = repere(g[k] - np.array([0, .15, 0]), (0, 1, 0), t)      # bride coussinee : boucle autour de la gaine, patte a plat, entretoise et vis dans la cloison
    p = p + revolution([(-.09, .100), (-.09, .150), (.09, .150), (.09, .100)], 12, noir).T(repere(g[k], t)) + extrusion(rect(.17, .46, .06, 0, .21, 45), -.045, 0, fin="alu_brut").T(M) + tige(-.19, -.04, .085, 10, "alu_brut", 0).T(M @ tra(0, .34, 0)) + ecrou(.13, tige_=.05, fin="cadmium", n=10).T(M @ tra(0, .34, 0))
    for t, coul in ((-.34, "fil_blanc"), (0, "fil_rouge"), (.34, "fil_bleu")):
        f = souple([(t * .12, -2.63, 6.90), (t * .7, -2.585, 7.00), (t, -2.60, 7.10), (t, -2.66, 7.18)], .12); p = p + balaye(f, .043, 8, "fil_blanc", bouts=False)
        p = p + balaye(np.array([(t, -2.638, 7.13), (t, -2.668, 7.185), (t, -2.672, 7.24)]), np.array([.058, .062, .045]), 8, coul)            # fut isole de la cosse
        B = np.array([[1, 0, 0, t], [0, 0, 1, -2.68], [0, -1, 0, R + .02], [0, 0, 0, 1.0]])
        p = p + revolution([(0, .115), (.022, .115), (.022, .05)], 12, "cuivre_etame").T(B) + ecrou(.135, tige_=.06, fin="cadmium", n=10).T(B @ tra(0, 0, .022))
    dos = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, R], [0, 0, 0, 1.0]])
    p = p + bloc(rect(1.34, .42, .05, pas=45), -2.862, -2.68, .025, "isolant").T(dos)
    for t in (-.51, -.17, .17, .51):
        p = p + bloc(rect(.045, .34), -2.70, -2.585, .012, "isolant").T(dos)
    for t in (-.60, .60):                                                                                                          # vis de la barrette
        p = p + bombee(.105, "cadmium", 10).T(dos @ tra(t, 0, -2.68))
    return somme([p.T(mat_pale(k, 0)) for k in range(5)])


def masses_equilibrage():
    """Petites masses d'equilibrage sur la face avant de la cloison, comme sur toutes les helices Hartzell : rondelles empilees sous une vis a six pans, a trois endroits [E]."""
    p = Piece(); a = -2.92 + .08
    for th, n in ((C.THETA_PALES[0] + 14.5, 3), (C.THETA_PALES[1] - 14.0, 1), (C.THETA_PALES[3] + 14.5, 2)):
        M = au(R_MASSES, th, a)
        for i in range(n):
            p = p + revolution([(0, .235), (.052, .235), (.056, .225), (.056, 0)], 18, "acier", ang0=0).T(M @ tra(.006 * i, -.004 * i, .058 * i))
        p = p + ecrou(.19, tige_=0, fin="cadmium", n=14).T(M @ tra(0, 0, .058 * n) @ rot("Z", 17 * n))
    return p


R_MASSES = 7.22                                                    # plat de la cloison, entre 6,74 et 7,75
