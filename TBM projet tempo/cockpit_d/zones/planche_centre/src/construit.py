# -*- coding: utf-8 -*-
"""construit.py : assemble la zone planche_centre dans Blender (formes basses et hautes, noeuds, mouvements).
Dans Blender : blender -b --factory-startup --python construit.py -- [bas|tout] [image...]"""
import json, math, os, sys, time
sys.dont_write_bytecode = True
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/"; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"
for q in (S, Z + "src"):
    if q not in sys.path: sys.path.insert(0, q)
import bpy, numpy as np
import atelier as A, pieces as P, matieres as MA, repere as R
from geo import Piece
import ecrans as EC, bandeau as BA
A.COMMUNES = A.COMMUNES + (("TBM960_IMMAT_POSTE",) if "TBM960_IMMAT_POSTE" not in A.COMMUNES else ())      # page ecrite par le jeu, comme les ecrans
from outils2d import *

MA.ajoute("touche_gdu", (48, 49, 52), .60, 0, .06, .05, ((86, 87, 89), .10), .20, ("grain", .32, .010), "touche grise des ecrans Garmin")
MA.ajoute("platine_gmc", (52, 53, 57), .60, 0, .06, .05, ((92, 92, 95), .10), .18, ("grain", .26, .010), "platine du GMC 711")
MA.ajoute("touche_gmc", (50, 51, 54), .55, 0, .05, .05, ((88, 88, 90), .10), .18, ("grain", .30, .008), "touche du GMC 711")
MA.ajoute("bouton_gmc", (46, 47, 50), .50, 0, .06, .05, ((92, 92, 95), .10), .18, ("grain", .30, .006), "bouton du GMC 711")
MA.ajoute("molette", (40, 41, 43), .62, 0, .06, .05, ((78, 78, 80), .10), .25, ("grain", .30, .010), "molette DN / UP")
MA.ajoute("etiquette_grise", (43, 44, 47), .4, 0, .03, .04, ((84, 84, 86), .15), .1, None, "etiquette gravee, meme gris que la tole, plus satinee (photos 01a, 01b, 01c, 04a)"); MA.ajoute("alu_noir_md", (55, 54, 60), .42, 0, .05, .05, ((112, 112, 116), .10), .16, ("grain", .22, .004), "cadre noir satine du MD302")
MA.ajoute("md_face", (60, 61, 64), .46, 0, .04, .05, ((104, 104, 106), .15), .10, None, "bout de la molette du MD302")
MA.ajoute("vis_acier", (128, 128, 131), .36, 1, .05, .05, ((150, 150, 152), .2), .30, None, "vis en acier a six pans creux")
MA.ajoute("vis_noire", (52, 52, 54), .42, .8, .05, .05, ((90, 90, 92), .2), .30, None, "vis noire a six pans creux")
MA.ajoute("collerette", (40, 41, 44), .17, 0, .03, .04, ((70, 70, 72), .05), .06, None, "bourrelet brillant au pied des boutons du GMC")
MA.ajoute("bague_lvl", (124, 125, 128), .40, .3, .04, .05, ((140, 140, 142), .1), .12, None, "liseret clair du bouton LVL")
MA.ajoute("touche_lvl", (40, 41, 44), .38, 0, .04, .05, ((70, 70, 72), .05), .10, None, "face grise du bouton LVL")
MA.ajoute("alarme_rouge", (142, 6, 26), .24, 0, .02, .03, ((150, 20, 40), 0), .06, None, "verre rouge eteint")
MA.ajoute("alarme_rouge_bord", (88, 3, 16), .20, 0, .02, .03, ((110, 20, 34), 0), .06, None, "bord du verre rouge")
MA.ajoute("alarme_ambre", (170, 64, 20), .24, 0, .02, .03, ((180, 84, 34), 0), .06, None, "verre ambre eteint")
MA.ajoute("alarme_ambre_bord", (112, 36, 10), .20, 0, .02, .03, ((130, 54, 20), 0), .06, None, "bord du verre ambre")
MA.ajoute("cellule", (150, 152, 156), .30, 0, .02, .03, ((150, 150, 150), 0), .05, None, "cellule photoelectrique")
MA.ajoute("cellule_coeur", (112, 110, 112), .34, 0, .02, .03, ((112, 110, 112), 0), .05, None, "milieu de la cellule photoelectrique")
MA.ajoute("cellule_rouge", (30, 22, 25), .16, 0, .02, .03, ((30, 22, 25), 0), .05, None, "cellule du MD302")
MA.ajoute("bague_master", (112, 113, 117), .40, .3, .03, .05, ((140, 140, 142), .1), .15, None, "bague grise des alarmes")
MA.ajoute("plexi_fond", (46, 47, 51), .10, 0, .02, .03, ((60, 60, 63), .1), .05, None, "plexiglas sur fond gris, de la teinte de la tole (photos 04a, 04b)")
MA.ajoute("plexi_tranche", (96, 98, 103), .14, 0, .02, .03, ((130, 130, 132), .1), .05, None, "tranche du plexiglas, a gauche et a droite")
MA.ajoute("plexi_flanc", (58, 59, 63), .14, 0, .02, .03, ((90, 90, 92), .1), .05, None, "tranche du plexiglas, en haut, en bas et sur les flancs")
MA.ajoute("plexi_filet", (206, 208, 212), .14, 0, .02, .03, ((210, 210, 212), .1), .05, None, "filet de lumiere vertical au bord du plexiglas")
MA.ajoute("plexi_filet_b", (118, 120, 125), .14, 0, .02, .03, ((130, 130, 132), .1), .05, None, "filet de lumiere horizontal au bord du plexiglas")
MA.ajoute("bague_hs", (152, 146, 144), .30, .3, .02, .03, ((190, 190, 190), .1), .05, None, "anneau clair autour du trou du bouton HOMESAFE (photos 01a, 04c)")
MA.ajoute("etiquette_noire", (23, 23, 25), .38, 0, .03, .04, ((60, 60, 60), .1), .08, None, "etiquette noire")
MA.ajoute("orange_homesafe", (196, 58, 34), .32, 0, .03, .04, ((214, 110, 84), .1), .12, None, "bouton HOMESAFE")
MA.ajoute("lettre_garmin", (186, 188, 192), .34, .6, .03, .05, ((210, 210, 212), .1), .12, None, "lettres GARMIN en relief")
MA.ajoute("bourrelet", (58, 59, 62), .56, 0, .10, .07, ((100, 100, 103), .24), .22, ("grain", .85, .035), "tour du logement, plastique a gros grain")
MA.ajoute("casier", (27, 28, 29), .70, 0, .04, .04, ((44, 45, 46), .08), .12, ("grain", .75, .008), "interieur du casier, plastique noir satine ; grain a l'echelle de sa densite de texture (.40)")
MA.ajoute("carte_sd", (98, 102, 110), .42, 0, .03, .04, ((140, 142, 146), .1), .12, None, "tranche d'une carte de donnees")
MA.LISSE |= {"plexi_fond", "plexi_tranche", "plexi_flanc", "plexi_filet", "plexi_filet_b", "bague_hs", "cellule", "cellule_coeur", "cellule_rouge", "lettre_garmin", "alarme_rouge", "alarme_rouge_bord", "alarme_ambre", "alarme_ambre_bord", "collerette", "touche_lvl"}

E, B = R.PLANS["ecran"], R.PLANS["bandeau"]; HS = R.Plan("homesafe", (0, 22.66, -119.30), (0, 1, 0), (0, 0, -1))
POUSS = {"relâché": 0, "pressé": -1.0}; TOUCH = {"relâchée": 0, "pressée": -.8}; TOURNE = {"rotation continue": 0, "tour complet": 360}
ECRANS = (("GAU_009", -EC.CX, "GAU_010"), ("CEN_029", 0.0, "CEN_030"), ("DRO_001", EC.CX, "DRO_002"))
HAUTES = True


CACHES = {"fond_joint", "dalle_eteinte"}               # finitions au fond des joints et derriere les vitres : peu de pixels


def separe(p, S):
    """Deux pieces : les faces dont la finition est dans S, et les autres."""
    O = []
    for g in (False, True):
        k = [i for i, m in enumerate(p.m) if (m in S) == g]; u = sorted({v for i in k for v in p.f[i]}); r = {v: j for j, v in enumerate(u)}; O.append(Piece().ajoute(p.v[u], [tuple(r[v] for v in p.f[i]) for i in k], [p.uv[i] for i in k], [p.m[i] for i in k]) if k else None)
    return O


def fixe(nom, f, M, densite=1.0, angle=50, joints=.3):
    """Une piece fixe : forme basse (normales ponderees) et forme haute. Les fonds de joints partent dans <nom>_JOINTS, avec moins de pixels."""
    p, q = separe(f(0), CACHES); o = A.objet(p, nom, M, "BAS", angle=angle); A.ponderees(o)
    if q is not None: j = A.objet(q, nom + "_JOINTS", M, "BAS", angle=angle); j["densite"] = joints
    if densite != 1: o["densite"] = densite
    if HAUTES: A.ponderees(A.objet(f(1), nom + "__H", M, "HAUT", angle=40))      # normales ponderees aussi en haut : les plans restent plans a la cuisson
    return o


def pousse(n, plan, u, v, pos):
    """Deuxieme mouvement d'un bouton rotatif : l'enfoncement."""
    P.note_mouvement(n, "translation", plan.n, plan.p(u, v), pos, True)


def famille(cle, f, genre="MOBILE", mouv=None, lum=None):
    m = {genre: mouv} if mouv else {}
    return P.Famille(cle, {genre: f(0)}, {genre: f(1)} if HAUTES else {}, lum, m)


def construit():
    t0 = time.time(); T = lambda pos, axe=(0, 0, 1): ("translation", axe, (0, 0, 0), pos, True); RO = lambda pos, axe=(0, 0, -1): ("rotation", axe, (0, 0, 0), pos, False)
    # ecrans
    g = [None, None]
    for i, (n, cx, t) in enumerate(ECRANS):
        if i == 0: o = fixe(n, EC.gdu, E.M(cx)); h = bpy.data.objects.get(n + "__H"); j = bpy.data.objects.get(n + "_JOINTS")
        else:
            A.instance(o, n, E.M(cx), "BAS")["copie"] = 1; A.instance(j, n + "_JOINTS", E.M(cx), "BAS")["copie"] = 1
            if h: A.instance(h, n + "__H", E.M(cx), "HAUT")["copie"] = 1
    to = famille("touche_gdu", touche_gdu, "MOBILE", T(TOUCH)); DT = 1.35
    for (n, cx, t), s in zip(ECRANS, "GCD"):            # une matiere par ecran : la page du G3000 s'y affiche
        A.objet(EC.vitre(fin="TBM960_ECRAN_" + s), n + "_VERRE", E.M(cx, EC.IMG[2], EC.Z_VITRE), "BAS")
        for i, x in enumerate(EC.XT): to.pose("%s_%02d" % (t, i + 1), E.M(cx + x, EC.YT), densite=DT)
    x, s, t = EC.SD[0]; fixe("CEN_029_CARTE", lambda H: P.coussin(2.1, 24.0, .45, [(0, -2.5), (0, .95), (.25, 1.2)] if not H else [(0, -2.5), (0, .85)] + conge(0, .85, .35, 1.2, 4)[1:], 6 if H else 2, "carte_sd"), E.M(x, (s + t) / 2))      # carte de donnees dans la fente du haut (photos 01a et 01c)
    # structure et bandeau
    fixe("PLANCHE_STRUCTURE", EC.structure, E.M(), .8); _, tl = BA.bourrelet(0)
    ca = lambda u, v, l, h, d=1.5: cadre(u - l / 2 + d, u + l / 2 - d, v - h / 2 + d, v + h / 2 - d, .5, 1)
    def tole(H):
        k = 10 if H else 4; tr = [BA.bourrelet(H)[1], ca(BA.LV[0], BA.LV[1], 18, 18, .55)] + [ca(u, v, BA.LM, BA.HM) for _, u, v in BA.MW]; m = BA.micro_trous() if H else []; p = EC.bandeau(H, tr + m, [lambda d: BA.cont_gmc(d, k), lambda d: BA.cont_md(d / 1.5, H)])
        for c in m: p.trou(c, 0.0, -2.5, "fond_joint", bord=.2, seg=3)
        return p
    fixe("PLANCHE_BANDEAU", tole, B.M()); fixe("PLANCHE_DESSOUS", EC.dessous, B.M(), .35)
    fixe("CEN_GMC711", BA.gmc, B.M(), 1.15); fixe("CEN_006", BA.plaquettes, B.M(), 1.3); A.objet(BA.immat(), "CEN_006_IMMAT", B.M(BA.IMMAT[0], BA.IMMAT[1], BA.HI + BA.IMMAT_N), "BAS"); lum = P.Famille("anneaux", {}, {}, {"BLANC": BA.anneaux_lum()}); lum.pose("CEN_GMC711", B.M(), noms={"LUM_BLANC": "CEN_GMC711_LUM"})
    fixe("DRO_012", lambda H: BA.bourrelet(H)[0], B.M()); fixe("DRO_012_FIXE", BA.logement, B.M(), .40, joints=.18)
    # GMC 711
    barre = P.coussin(1.8, 4.2, .85, [(0, .04), (0, .22), (.2, .36)], 4, "CKP_VOYANTS", cx=7.75, cy=.1); fle = lambda s: Piece().ajoute([(s * 7.55, 1.4, .1), (s * 7.55, -1.4, .1), (s * 10.5, 0, .1)][::int(s)], [(0, 1, 2)], [[(0, 1), (0, 0), (1, .5)][::int(s)]], "CKP_VOYANTS"); fl2 = [P._disque_uv(fle(-1)), P._disque_uv(fle(1))]
    tg, t0_, tx = [famille("touche_gmc" + c, BA.touche_gmc, "MOBILE", T(TOUCH), l) for c, l in (("", {"BLANC": P._disque_uv(barre)}), ("_fd", None), ("_xfr", {"GAUCHE": fl2[0], "DROITE": fl2[1]}))]; base = None
    for n, (s, x, y) in BA.TOUCHES.items():
        o = (tx if s == "XFR" else t0_ if s == "FD" else tg).pose(n, B.M(BA.X_(x), BA.V_(y), BA.ZG), cellule={"GAUCHE": "BLANC", "DROITE": "BLANC"}, noms={"LUM_BLANC": n + "_LUM"}, densite=1.4)["MOBILE"]; h = bpy.data.objects.get(n + "__H")
        if base is None: base = (o, h)
        elif o.data != base[0].data:                   # une seule maille pour les quatorze touches
            o.data = base[0].data; o["copie"] = 1
            if h: h.data = base[1].data; h["copie"] = 1
    for n in ("CEN_022", "CEN_023", "CEN_024", "CEN_026"):
        x, y, d, h = BA.BOUTONS[n]; famille(n if n not in ("CEN_023", "CEN_026") else "crs", lambda H, n=n: BA.bouton_gmc(n, H), "MOBILE", RO(TOURNE)).pose(n, B.M(BA.X_(x), BA.V_(y), BA.ZG), densite=1.25); pousse(n, B, BA.X_(x), BA.V_(y), {"relâché": 0, "poussé": -.9})
    x, y, *_ = BA.BOUTONS["CEN_025"]; M = B.M(BA.X_(x), BA.V_(y), BA.ZG); famille("spd", BA.spd_bouton, "MOBILE", RO(TOURNE)).pose("CEN_025", M, densite=1.25); pousse("CEN_025", B, BA.X_(x), BA.V_(y), {"relâché": 0, "poussé": -.9}); famille("spd_c", BA.spd_couronne, "MOBILE", RO({"FMS (gauche)": 0, "MAN (droite)": 2 * BA.ANGLE_SPD})).pose("CEN_027", M, densite=1.25)
    u, v_, *_, za = BA.ROUE; famille("roue", BA.roue, "MOBILE", RO({"DN (haut)": 30, "repos": 0, "UP (bas)": -30}, (-1, 0, 0))).pose("CEN_028", B.M(u, v_, za), densite=1.2)
    # MD302, alarmes, LVL
    u, v_, *_ = BA.MD; fixe("GAU_007", BA.md302, B.M(u, v_, BA.ZMD), 1.25); [A.objet(vitre_md(k), "GAU_007_0%d_VERRE" % (k + 1), B.M(u + (2 * k - 1) * BA.MDX, v_, 5.2 + BA.ZMD), "BAS") for k in (0, 1)]; famille("md_bouton", BA.md_bouton, "MOBILE", RO({"rotation crantée": 0, "tour complet (16 crans)": 360})).pose("GAU_008", B.M(u, v_ - 20.9, BA.MD[4] + BA.ZMD), densite=1.3); pousse("GAU_008", B, u, v_ - 20.9, {"relâché": 0, "appui bref": -.6, "appui long": -.6})
    fixe("GAU_005_FIXE", BA.master_boitier, B.M(BA.MW[0][1], BA.MW[0][2]), 1.25)
    for (n, u, v_), f, c in zip(BA.MW, ("alarme_rouge", "alarme_ambre"), ("ROUGE", "AMBRE")): famille("cab_" + n, lambda H, f=f: BA.master_cabochon(H, f), "MOBILE", T(POUSS), {c: face_lum(BA.LM - 4.2, BA.HM - 4.2, BA.SM + .05)}).pose(n, B.M(u, v_), noms={"LUM_" + c: n + "_LUM"}, densite=1.25); P.attache(n + "_LUM", n)
    u, v_, _ = BA.LV; fixe("CEN_002_FIXE", BA.lvl_cadre, B.M(u, v_), 1.3); famille("lvl", BA.lvl_touche, "MOBILE", T({"relâché": 0, "pressé": -.8}), {"CYAN": BA.lvl_lettres()}).pose("CEN_002", B.M(u, v_), noms={"LUM_CYAN": "CEN_002_LUM"}, densite=1.4); P.attache("CEN_002_LUM", "CEN_002")
    # HOMESAFE
    fixe("CEN_001_FIXE", BA.plaque_hs, HS.M(), 1.15); dome = P.tour([(5.75, -2.48), (5.16, -1.93), (3.0, -1.19), (1.74, -.87)], 28, "CKP_VOYANTS", dessus=False); famille("hs", BA.bouton_hs, "MOBILE", T({"relâché": 0, "pressé": -1.2}), {"ORANGE": P._disque_uv(dome)}).pose("CEN_001", HS.M(), noms={"LUM_ORANGE": "CEN_001_LUM"}, densite=1.3); P.attache("CEN_001_LUM", "CEN_001")
    print("construit en %.0f s : %d noeuds, %d triangles ; forme haute %d triangles" % (time.time() - t0, len(A.coll("BAS").objects), sum(A.tris(o) for o in A.coll("BAS").objects), sum(A.tris(o) for o in A.coll("HAUT").objects)), flush=True)


def vitre_md(k):
    """Vitre du MD302 : une seule page de 1280 x 480 pour les deux, moitie gauche (k = 0) ou droite (k = 1)."""
    q = EC.vitre(*BA.MD_IMG, fin="TBM960_ECRAN_SEC"); q.uv = [[(a * .5 + .5 * k, b) for a, b in f] for f in q.uv]; return q


def face_lum(l, h, z, x=0.0, y=0.0):
    """Face lumineuse plate : la cellule entiere de l'atlas CKP_VOYANTS."""
    return Piece().ajoute([(x - l / 2, y - h / 2, z), (x + l / 2, y - h / 2, z), (x + l / 2, y + h / 2, z), (x - l / 2, y + h / 2, z)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], "CKP_VOYANTS")


def graves():
    import textes as TX
    g = TX.lot(E, B, HS); g.ecrit(); g.pose(); return g


def touche_gdu(H):
    """Touche d'ecran (photos 01a, 01b, 01c) : face plate de 6,4 mm, puis pan incline de 3 mm vers le bas, cotes adoucis sur 1 mm. Lignes de points symetriques : rien que des quadrangles, et un triangle par pan de coin en bas."""
    a, y0, y1, yc, zh, dz = 6.6, -4.85, 4.5, -1.9, 3.2, 1.4; pente = dz / (yc - y0); r, bu, bv, hb = 1.0, 1.0, .5, .5; rd, k = (.25, 8) if H else (0, 2); ri = .3 if H else 0
    dessus = lambda y: zh - pente * (max(yc - y, 0) if not H else 0 if yc - y < -rd else yc - y if yc - y > rd else (yc - y + rd) ** 2 / (4 * rd)); q = [math.radians(90 * i / k) for i in range(k + 1)]
    S = [yc] if not H else sorted([yc + d for d in (-.25, -.15, -.05, .05, .15, .25)] + [-3.4, -2.7, -.8, .6, 2.0]); Ro = [(a - r + r * math.sin(t), y0 + r - r * math.cos(t)) for t in q] + [(a, y) for y in S] + [(a - r + r * math.cos(t), y1 - r + r * math.sin(t)) for t in q]
    Ri = [(a - bu - ri + ri * math.sin(t), y0 + bv + ri - ri * math.cos(t)) for t in q] + [(a - bu, y) for y in S] + [(a - bu - ri + ri * math.cos(t), y1 - bv - ri + ri * math.sin(t)) for t in q]; tour_ = lambda R: R + [(-x, y) for x, y in reversed(R)]; O, I = tour_(Ro), tour_(Ri); n, m = len(O), len(Ro)
    F = [[(x, y, -1.8 if H else -1.6) for x, y in O], [(x, y, dessus(y) - hb) for x, y in O]]
    for f in np.linspace(0, math.pi / 2, 9 if H else 2)[1:]: c = [(p[0] + (s[0] - p[0]) * (1 - math.cos(f)), p[1] + (s[1] - p[1]) * (1 - math.cos(f))) for p, s in zip(O, I)]; F.append([(x, y, dessus(y) - hb * (1 - math.sin(f))) for x, y in c])
    V, ix, FA, UV = [], {}, [], []; L = np.r_[0, np.cumsum([math.dist(O[i], O[(i + 1) % n]) for i in range(n)])]
    def som(p):
        c = tuple(round(v, 4) for v in p)
        if c not in ix: ix[c] = len(V); V.append(p)
        return ix[c]
    def face(P, U):
        g, u = [], []
        for p, w in zip(P, U):
            s = som(p)
            if s not in g: g.append(s); u.append(w)
        if len(g) > 2: FA.append(tuple(g)); UV.append(u)
    for i in range(n): t = (i + 1) % n; face([F[0][i], F[0][t], F[1][t], F[1][i]], [(400 + L[i], F[0][i][2]), (400 + L[i + 1], F[0][t][2]), (400 + L[i + 1], F[1][t][2]), (400 + L[i], F[1][i][2])])
    for A_, B_ in zip(F[1:], F[2:]):
        for i in range(n): t = (i + 1) % n; Q = [A_[i], A_[t], B_[t], B_[i]]; face(Q, [p[:2] for p in Q])
    D = F[-1]
    for i in range(m - 1): Q = [D[n - 1 - i], D[i], D[i + 1], D[n - 2 - i]]; face(Q, [p[:2] for p in Q])
    return Piece().ajoute(V, FA, UV, "touche_gdu")


ALLUME = {"GAU_005_LUM": "alarme rouge non acquittée au CAS ; clignote, un appui l'éteint", "GAU_006_LUM": "alarme ambre non acquittée au CAS ; un appui l'éteint", "CEN_001_LUM": "HOMESAFE demandé ou engagé", "CEN_002_LUM": "lettres LVL : allumées dès que le poste est sous tension, de jour aussi (photos 04a, 04b), pleines quand le mode Level est engagé", "CEN_GMC711_LUM": "anneaux au pied des boutons du GMC et de la molette : même éclairage que les gravures, environ 750 nits (0,15 fois la matière)",
          "CEN_020_LUM_GAUCHE": "le PFD gauche a la main (XFR)", "CEN_020_LUM_DROITE": "le PFD droit a la main (XFR)"}
MODES = dict(CEN_008="mode cap", CEN_009="mode approche", CEN_010="mode navigation", CEN_012="pilote automatique engagé", CEN_013="amortisseur de lacet engagé", CEN_014="tenue d'altitude", CEN_015="vitesse verticale", CEN_016="tenue de vitesse FLC", CEN_017="automanette engagée", CEN_018="approche en route inverse (BC)", CEN_019="inclinaison limitée", CEN_021="descente VNV")
ALLUME.update({k + "_LUM": "barre : " + v for k, v in MODES.items()}); VOL = {"CEN_010_LUM", "CEN_012_LUM", "CEN_013_LUM", "CEN_014_LUM", "CEN_017_LUM", "CEN_020_LUM_GAUCHE", "CEN_002_LUM"}      # etat montre sur les images : croisiere


def montre(haut):
    """Forme haute ou basse, voyants d'un vol en croisiere."""
    import rendu as RE
    RE.montre(haut)
    for o in A.coll("BAS").objects:
        if "_LUM" in o.name: o.hide_render = o.name not in VOL
        if haut and o.name.endswith("_JOINTS"): o.hide_render = True        # la forme haute porte deja ces fonds


def visibles():
    """Avant d'enregistrer : plus aucun objet cache."""
    for o in bpy.data.objects: o.hide_render = False


def images(L, haut, suf=""):
    import rendu as RE
    d = Z + "travail/images/"; montre(haut); f = lambda n: d + n + suf + ".png"
    for q in L:
        if q == "oeil": RE.oeil(f("oeil"), cap=13, site=-15, champ=74)
        elif q == "face": RE.face(E, 0, 45, 1010, f("face"))
        elif q == "faceB": RE.face(B, 0, 14, 1000, f("faceB"))
        elif q == "photoA": RE.oeil(f("photoA"), cap=0, site=-10, champ=62, place=(-.9, 25.6, -153.0))
        elif q == "photoN": RE.oeil(f("photoN"), cap=-27, site=-11, champ=72, place=(-2.1, 19.2, -129.0))
        elif q == "gmc": RE.vise(B.p(14, 2), f("gmc"), 420, 0, 12, 38, B)
        elif q == "md": RE.vise(B.p(-262, 0), f("md"), 330, 14, 24, 38, B)
        elif q == "log": RE.vise(B.p(285, 4), f("log"), 330, -18, 14, 42, B)
        elif q == "hs": RE.vise(HS.p(0, 0), f("hs"), 230, 0, 8, 36, HS)
        elif q == "levre": RE.vise(E.p(-425, -76), f("levre"), 62, 14, 24, 30, E)
        elif q == "vismd": RE.vise(B.p(BA.MD[0] - 62, BA.MD[1] - 22), f("vismd"), 75, 14, 20, 30, B)
        elif q == "alarmes": RE.vise(B.p(BA.MW[0][1] + 15, BA.MW[0][2]), f("alarmes"), 130, 10, 16, 34, B)
        elif q == "fentes": RE.vise(E.p(147, 40), f("fentes"), 190, -14, 12, 36, E)
        elif q == "lvl": RE.vise(B.p(BA.LV[0] - 6, BA.LV[1] + 12), f("lvl"), 120, 8, 14, 34, B)
        elif q == "touches": RE.vise(E.p(-430, -88), f("touches"), 190, 18, 24, 36, E)
        elif q == "languette": RE.vise(E.p(-325, 100), f("languette"), 170, 10, 6, 36, E)
        elif q == "centre": RE.vise(B.p(40, -12), f("centre"), 560, -6, 24, 44, B)


def ecrits():
    """gravures.json, voyants.json (avec ce qui les allume), mouvements.json et les mailles des gravures."""
    graves(); P.ecrit_mouvements("planche_centre"); f = Z + "sortie/voyants.json"; V = json.load(open(f, encoding="utf-8"))
    for v in V: v["allume"] = ALLUME.get(v["noeud"], "?")
    A.ecrit_json(f, sorted(V, key=lambda v: v["noeud"])); sans = [v["noeud"] for v in V if v["allume"] == "?"]; print(len(V), "voyants ; sans explication :", sans, flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["bas"]; HAUTES = "bas" not in a; import controle as CO, rendu as RE; T0 = time.time(); A.vide(); construit(); pret = False
    for q in a:
        t1 = time.time()
        if q == "topo":
            for o in A.coll("BAS").objects:
                if not o.get("copie"): print("%-20s %s" % (o.name, {k: x for k, x in CO.topologie(o).items() if x}))
        elif q == "range": A.range_textures(marge=8, taille=4096)
        elif q == "grav": ecrits()
        elif q == "controle": CO.tout("planche_centre")
        elif q.startswith("cuire"):                    # les voyants sont mis de cote : poses a 0,05 mm devant leur bouton, ils le mettraient a l'ombre
            import cuire; lu = [o for o in A.coll("BAS").objects if "_LUM" in o.name]; [A.coll("BAS").objects.unlink(o) for o in lu]; cuire.zone("planche_centre", taille=int(q[5:] or 4096)); [A.coll("BAS").objects.link(o) for o in lu]; A.finalise("planche_centre"); MA.texturee("CKP_PLANCHE_A", A.dossier("planche_centre", "sortie", "texture")); pret = False
        elif q == "sauve_haut": visibles(); A.sauve(Z + "sortie/planche_centre_haut.blend")
        elif q == "sauve_bas":
            visibles()
            for o in list(bpy.data.objects):
                if o.name not in A.coll("BAS").objects: bpy.data.objects.remove(o)
            A.finalise("planche_centre"); bpy.data.orphans_purge(do_recursive=True); A.sauve(Z + "sortie/planche_centre_bas.blend")
        elif q.startswith("im:"):                      # im:oeil,gmc:h  ou  im:oeil:b
            _, L, s = q.split(":")
            if not pret: MA.habille(); RE.prepare("studio", 48, (1280, 720)); pret = True
            images(L.split(","), s[0] == "h", "_" + s)
        else: continue
        print("== %s : %.0f s (total %.0f s)" % (q, time.time() - t1, time.time() - T0), flush=True)
