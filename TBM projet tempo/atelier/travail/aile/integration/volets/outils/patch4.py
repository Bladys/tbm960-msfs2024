# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_mecavolet.py", [
    # tourillons des ecrous : dans l'alesage des chariots sans le toucher
    ('(.5, 4.55), (4.2 if Z > 0 else 8.6, 4.55), (4.6 if Z > 0 else 9.0, 4.1), (4.6 if Z > 0 else 9.0, 0)]', '(.5, 4.3), (3.0 if Z > 0 else 8.6, 4.3), (3.4 if Z > 0 else 9.0, 3.9), (3.4 if Z > 0 else 9.0, 0)]'),
    # carenage externe fixe : bord et semelle un peu plus loin de la peau
    ('else: lv = _s_levre(k); h = hb - .4 - 1.9 *', 'else: lv = _s_levre(k); h = hb - (.8 if k == "E" else .4) - 1.9 *'),
    ('fin="fuselage_ext", ch=.3), .6); o = np.array([1, 0, 0]);', 'fin="fuselage_ext", ch=.3), .9); o = np.array([1, 0, 0]);'),
    # ferrures : devant, l'aile verticale de la semelle ; palier 3, le pied du mat du pitot monte de 10 mm dans l'aile
    ('- P[2]) * 25.4 + 2.9; hb = lambda X:', '- P[2]) * 25.4 + 4.5; hb = lambda X:'),
    ('.25 if X < av + 24 else .19))      # au-dessus', '.25 if X < av + 22 else .44 if j == 2 and -26 < X < -3 else .19))      # au-dessus'),
    ('    C = [(av, bas(av, -46 * f), 2), (av + 23, bas(av + 23, -46 * f), 3), (av + 27, bas(av + 27, -46 * f), 3), (ar - 4, bas(ar - 4, -26 * f), 5), (ar, bas(ar, -20 * f), 5), (ar, hb(ar), 5), (av, hb(av), 5)];',
     '    C = [(av, bas(av, -46 * f), 2)] + ([(av + 21, bas(av + 21, -46 * f), 3)] if j else []) + [(av + 25, bas(av + 25, -46 * f), 3)] + ([(-27, bas(-27, -99), 1), (-25, bas(-25, -99), 3), (-4, bas(-4, -99), 3), (-2, bas(-2, -99), 1)] if j == 2 else []) + [(ar - 4, bas(ar - 4, -26 * f), 5), (ar, bas(ar, -20 * f), 5), (ar, hb(ar), 5), (av, hb(av), 5)];'),
    ('q = max(-36 * f, bas(-30, -99) + 5.5);', 'q = max(-36 * f, bas(-20, -99) + 4.5);'),
    # cable du verin externe : passe-fil pose sur la face du longeron, a cet endroit de l'envergure
    ('.T(loc("E", S_LONG["E"], *TROU_CABLE, (1, 0, 0)))      # passe-fil', '.T(FO.repere((*G.RAIL_E.pt(*TROU_CABLE)[:2], float(G.LONGERON_AR(G.RAIL_E.pt(*TROU_CABLE)[0]))), (.03995, 0, -1.0)))      # passe-fil'),
    ('TROU_CABLE = (291.2, -101.5)                                                         # (h, t) du trou', 'TROU_CABLE = (-236.9, 291.2, -101.5)                                                 # (s, h, t) du trou'),
    # bout de la bielle 4 : manchon et soufflet plus minces, l'axe passe a 13 mm de la peau volet sorti
    ('b0 = min(12.2, r - 1.8); g = lambda x: b0 + (x - 12.2) * (r - b0) / 9.3; p = rev([(0, 0), (0, 9.8), (.8, 10.6), (23, 10.6), (23, 0)], n, CR).T(S)', 'b0 = min(12.2, r - 1.6); g = lambda x: b0 + (x - 12.2) * (r - b0) / 9.3; rm = 10.6 if r > 15 else 9.7; p = rev([(0, 0), (0, rm - .8), (.8, rm), (23, rm), (23, 0)], n, CR).T(S)'),
    ('rev([(-10.95, 0), (-10.95, 2.3), (-10.5, 2.7), (10.5, 2.7), (10.95, 2.3), (10.95, 0)], 10, "cadmium_jaune")', 'rev([(-10.0, 0), (-10.0, 2.3), (-9.6, 2.7), (9.6, 2.7), (10.0, 2.3), (10.0, 0)], 10, "cadmium_jaune")'),
    ('r=11.0 if i == 4 else 21.5) + rev([(z0 + 54, 0)', 'r=10.6 if i == 4 else 21.5) + rev([(z0 + 54, 0)'),
    # allegements : pieces cachees (moteur sous le plancher, coupelle derriere la paroi d'emplanture), boulons des chapes
    ('+ rev([(.05, 8.2), (.45, 8.0), (.92, 4.4)], 12, "cadmium_jaune")', '+ rev([(.10, 8.2), (.95, 4.4)], 12, "cadmium_jaune")'),
    ('p = p + hexa(8.0, 3.6, 1.8, "cadmium_jaune").T(M @ FO.repere(((x0 + 4.5) * K, ((y0 + y1) / 2 + e) * K', 'p = p + hexa(8.0, 3.6, 0, "cadmium_jaune").T(M @ FO.repere(((x0 + 4.5) * K, ((y0 + y1) / 2 + e) * K'),
    ('(3.4, 25.5), (3.4, 14.8), (13, 13.2), (14.6, 11.8), (14.6, 0)], 20, NOIR) + rev([(2.6, 30.4), (2.6, 33.2), (10, 33.2), (10, 30.4)], 20, "inox", ferme=True)', '(3.4, 25.5), (3.4, 14.8), (13, 13.2), (14.6, 11.8), (14.6, 0)], 14, NOIR) + rev([(2.6, 30.4), (2.6, 33.2), (10, 33.2), (10, 30.4)], 14, "inox", ferme=True)'),
    ('+ vert((-53, 54), (-59, 60), (-127, -122))\n', '+ vert((-53, 54), (-59, 60), (-127, -122), g, 0)\n'),
    ('p = p + rev([(-1, 0), (-1, 21.5), (3, 21.5), (3, 0)], 13, CR).T(F) + rev([(2.6, 0), (2.6, 9), (6, 9), (6, 0)], 10, CR).T(F) + roue(6.2, 7.4, 6, 5.4, 52 if s > 0 else 44, CR, .5).T(F)', 'p = p + rev([(-1, 0), (-1, 21.5), (3, 21.5), (3, 0)], 10, CR).T(F) + rev([(2.6, 0), (2.6, 9), (6, 9), (6, 0)], 7, CR).T(F) + rev([(5.4, 0), (5.4, 7.0), (52 if s > 0 else 44, 7.0), (52 if s > 0 else 44, 0)], 7, CR).T(F)'),
    ('for u in (32, -32)], 2.6, 13, .5, CR).T(F)', 'for u in (32, -32)], 2.6, 13, 0, CR).T(F)'),
    ('p = p + vert((-40, 12), (-52, 4), (65, 122), g, .03) + vert((-42, 16), (-54, 12), (60.6, 65.4)) + rev([(-1, 0), (-1, 20), (5, 20), (6, 19), (6, 0)], 12, g)', 'p = p + vert((-40, 12), (-52, 4), (65, 122), g, 0) + vert((-42, 16), (-54, 12), (60.6, 65.4), g, 0) + rev([(-1, 0), (-1, 20), (6, 20), (6, 0)], 10, g)'),
    ('p = p + vert((-54.4, -48.6), (-46, 62), (-118, -8)) + blo(O(53), -.4, 4.4, .5, g).T(F) + blo(O(50), 4.2, 9, .5, g).T(F)', 'p = p + vert((-54.4, -48.6), (-46, 62), (-118, -8), g, 0) + blo(O(53), -.4, 4.4, 0, g).T(F) + blo(O(50), 4.2, 9, 0, g).T(F)'),
    ('return p + rev([(8.6, 0), (8.6, 46), (13, 46), (14, 39), (66, 39), (68, 36.5), (74, 36.5), (75, 33), (81, 33), (82.5, 30), (82.5, 0)], 16, NOIR).T(F)', 'return p + rev([(8.6, 0), (8.6, 46), (13, 46), (14, 39), (66, 39), (68, 36.5), (74, 36.5), (75, 33), (82, 32), (82, 0)], 10, NOIR).T(F)'),
])
patch("pieces_aile_peau.py", [('_K = G.RAIL_E.pt(-232.8, 291.2, -101.5); TROUS_LONGERON', '_K = G.RAIL_E.pt(-236.9, 291.2, -101.5); TROUS_LONGERON')])
