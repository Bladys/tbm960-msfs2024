# -*- coding: utf-8 -*-
"""gtc.py : cadre d'un controleur tactile GTC 585, repere local centre sur le cadre (mm, Z = 0 : face du cadre). Cotes [M] lues sur les photos A et D ramenees a plat."""
import math
import numpy as np
import bpy
from geo import Piece, cercle, aire, tra
from formes import rentre
from pieces import tour, nappe, coussin, arrondi, six
import plan as PL, familles as F

L, H = 187.5, 113.5
CREUX = (-83.2, 65.5, -46.6, 48.7, 7.1)                 # gauche, droite, bas des cotes, haut, fleche du bas (sourire)
DALLE = (-77.2, 62.3, -43.0, 46.5)
Z_DALLE = -1.6
IMAGE = (-9.75, 1.65, 129.5, 79.6)                         # centre et taille de l'image, rapportes au centre du cadre
TOUCHES = [(78.1, 9.7), (78.1, -3.65), (78.1, -17.0)]
GROS, PETIT, CAPTEUR = (78.3, 32.0), (78.3, -36.2), (71.7, 46.3)
VIS = [(-85.2, 49.2), (86.5, 49.0), (-87.6, -49.7), (84.1, -49.9)]


def anneau_(x0, x1, yb, yt, fl, r, kb, kc, ks, kt):
    """Contour a cotes droits et bas en sourire, sens direct, toujours le meme nombre de points."""
    P = []; bas = lambda x: yb - fl * (1 - ((2 * x - x0 - x1) / (x1 - x0)) ** 2)
    P += [(x, bas(x)) for x in np.linspace(x0 + r, x1 - r, kb + 1)]
    c = lambda cx, cy, a0: [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.radians(np.linspace(a0, a0 + 90, kc + 1))]
    q = c(x1 - r, bas(x1 - r) + r, 270)[1:]; P += q; P += [(x1, y) for y in np.linspace(q[-1][1], yt - r, ks + 1)[1:]]; P += c(x1 - r, yt - r, 0)[1:]; P += [(x, yt) for x in np.linspace(x1 - r, x0 + r, kt + 1)[1:]]; P += c(x0 + r, yt - r, 90)[1:]; q = c(x0 + r, bas(x0 + r) + r, 180); P += [(x0, y) for y in np.linspace(yt - r, q[0][1], ks + 1)[1:]]; P += q[1:-1]; return P


def mot(texte, h, x, y, z, relief, fin, police="C:/Windows/Fonts/arialbd.ttf", large=1.0):
    """Lettres en relief (forme haute) : hauteur de capitale h, centre en (x, y)."""
    c = bpy.data.curves.new("mot", "FONT"); c.body = texte; c.font = bpy.data.fonts.load(police, check_existing=True); c.size = h / .716; c.align_x = "CENTER"; c.align_y = "BOTTOM_BASELINE"; c.extrude = relief / 2; c.bevel_depth = .10; c.bevel_resolution = 2; c.resolution_u = 6; c.space_character = 1.08; o = bpy.data.objects.new("mot", c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = o.evaluated_get(dg).to_mesh(); V = np.array([v.co[:] for v in me.vertices]); Fa = [tuple(p.vertices) for p in me.polygons]; o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    V[:, 0] *= large; V[:, 0] += x; V[:, 1] += y - h / 2; V[:, 2] += z + relief / 2 - .1; p = Piece(); return p.ajoute(V, Fa, [[(V[i][0], V[i][1]) for i in f] for f in Fa], fin)


def cadre(haut=False):
    """Cadre, creux en pente, bordure noire de la dalle. L'image est un noeud a part."""
    kb, kc, ks, kt = (14, 3, 5, 8) if not haut else (60, 10, 8, 12); x0, x1, yb, yt, fl = CREUX; R = lambda d, z: [(a, b, z) for a, b in anneau_(x0 - d, x1 + d, yb - d, yt + d, fl, 3.2 + d, kb, kc, ks, kt)]
    c = PL.coupe(PL.rect(-L / 2, L / 2, -H / 2, H / 2, 4.0, 30 if not haut else 7.5), 32.0); e = 1.3; pr = [(0, -5.0), (0, -e), (e, 0)] if not haut else [(0, -5.0)] + [(e * (1 - math.cos(t)), -e * (1 - math.sin(t))) for t in np.linspace(0, math.pi / 2, 9)]
    c = [tuple(q) for q in c]; c = c if aire(c) > 0 else c[::-1]; bords = [[(a, b, z) for a, b in (rentre(c, d) if d else c)] for d, z in pr]; p = nappe(bords, "cadre_garmin", True)
    # bourrelet autour de l'ecran, en relief de 1,05 mm (photo A : flanc gauche a l'ombre, flanc droit eclaire)
    rl = [(.55, 0), (.22, .85), (-.45, 1.05)] if not haut else [(.95, 0), (.74, .04), (.58, .17), (.51, .40), (.46, .66), (.36, .87), (.14, 1.01), (-.14, 1.06), (-.50, 1.03), (-.72, .96)]; rg = [R(d, z) for d, z in rl]; q = rl[0][0]
    D = [(a, b, Z_DALLE + .12) for a, b in anneau_(*DALLE, 0.0, 1.0, kb, kc, ks, kt)]; D0 = [(a, b, Z_DALLE) for a, b in anneau_(DALLE[0] + .15, DALLE[1] - .15, DALLE[2] + .15, DALLE[3] - .15, 0.0, .85, kb, kc, ks, kt)]; D0 = D0 if haut else [(a, b, Z_DALLE) for a, b, _ in D]; p = p + nappe(rg + ([D, D0] if haut else [D0]), "cadre_garmin", True)
    tr = [[(a, b) for a, b, _ in R(q, 0)]]
    if haut: tr += [cercle(x, y, 2.3, 32) for x, y in VIS] + [F.anneau(15.2, 11.0, 2.0, 8, x, y) for x, y in TOUCHES]
    p = p + F.plan_([(a, b) for a, b, _ in bords[-1]], 0.0, "cadre_garmin", tr, 34 if not haut else 9)
    cx, cy, l, h = IMAGE; im = [(cx - l / 2, cy - h / 2), (cx + l / 2, cy - h / 2), (cx + l / 2, cy + h / 2), (cx - l / 2, cy + h / 2)]; p = p + F.plan_([(a, b) for a, b, _ in D0], Z_DALLE, "dalle_eteinte", [im])
    # bossages coniques autour des deux boutons (photo A : couronne claire du cote de la lumiere)
    for (x, y), r in ((GROS, 11.3), (PETIT, 7.6)): p = p + F.dep(tour([(r, -.02), (r - 1.5, 1.05), (r - 1.8, 1.05), (r - 1.8, .02)], 24 if r > 9 else 18, "cadre_garmin", dessus=False) if not haut else tour([(r + .25, -.05), (r - .05, .10), (r - 1.25, .92), (r - 1.45, 1.03), (r - 1.65, 1.05), (r - 1.78, .98), (r - 1.80, .80), (r - 1.80, -.05)], 96, "cadre_garmin", dessus=False), x, y)
    if haut:
        for x, y in VIS: p = p + F.dep(F.puits(cercle(0, 0, 2.3, 32), 0, -2.2, "cadre_garmin", False), x, y) + F.dep(tour([(2.25, -2.2), (2.0, -1.3), (1.6, -1.1), (1.0, -1.05)], 32, "noir_satin", dessus=False), x, y) + F.dep(tour([(1.0, -1.05), (.9, -2.0), (.2, -2.1)], 32, "noir_mat"), x, y) + F.dep(tour([(2.3, -2.25), (.1, -2.25)], 32, "fond_joint"), x, y)
        for x, y in TOUCHES: p = p + F.puits(F.anneau(15.2, 11.0, 2.0, 8, x, y), 0, -1.2, "fond_joint")
        p = p + F.dep(tour([(3.15, -.05), (3.15, .10), (2.9, .22), (1.6, .34)], 64, "capteur"), *CAPTEUR) + mot("GARMIN", 3.3, -9.2, 53.0, 0, .38, "cadre_garmin", large=1.02)
    return p


def image(ecran):
    """Le quadrilatere ou s'affiche la page : une matiere par ecran (demande de g3000), coordonnees de texture 0 a 1."""
    cx, cy, l, h = IMAGE; return F.quad(cx - l / 2, cx + l / 2, cy - h / 2, cy + h / 2, Z_DALLE, ecran, True)
