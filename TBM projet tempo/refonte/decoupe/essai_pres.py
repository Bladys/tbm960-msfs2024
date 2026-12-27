# -*- coding: utf-8 -*-
"""Contre-epreuve du niveau 0, hors de Blender : des faces declarees cachees se voient-elles de pres ? Puis passes lointaines des niveaux 2 et 3."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, essai_niveaux as EN, loin as LO
sys.path.append(os.path.join(EN.S, "fuselage")); import articulation_fus as AF
from collections import Counter
g = EN.geo(); dedans = [(x, y, a) for a in (-118, -135, -160, -185, -205, -220, -240, -262) for x in (-13, 0, 13) for y in (4, 16, 27)]
porte = [(x, y, a) for x in (15.0, 24.0, 32.0, 44.0) for y in (-12.0, 4.0, 20.0, 30.0) for a in (-201.0, -211.0, -222.0, -234.0)] + [(x, y, a) for x in (17.0, 27.0, 38.0) for y in (-6.0, 6.0, 20.0) for a in (-117.0, -127.0, -138.0)] + [(x, y, a) for x in (6.0, 16.0, 30.0) for y in (-4.0, 4.0) for a in (-79.0, -85.0, -91.0)]
p = LO.vus_de_pres(g, AF.etat, "VEIJU", [dedans, porte + dedans, porte, []], EN.D, EN.D + "/pres.npz"); m = (p > 0) & ~g.vu; print("de pres : %d triangles vus, dont %d declares caches (%.1f cm2, %d pixels sur %d)" % ((p > 0).sum(), m.sum(), g.aire[m].sum() * 1e4, p[m].sum(), p.sum())); c, a = Counter(), Counter()
for q, z in zip(g.Q[m], p[m]): c[q] += int(z); a[q] += 1
for q, z in c.most_common(20): print("%8d px %5d tri %-34s %s %s" % (z, a[q], g.pieces[q]["nom"], g.pieces[q]["atlas"], g.pieces[q]["modele"]))
print("triangles gardes au niveau 0 que rien n'a vus de pres :", int((g.vu & (p == 0)).sum()), "sur", int(g.vu.sum()))
