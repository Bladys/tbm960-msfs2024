# -*- coding: utf-8 -*-
"""Allegement structure du 25/12/2026 : moins de cotes et de troncons la ou l'oeil ne s'approche pas a moins de 60 cm (logement, verin, commande de direction), moins d'anneaux sous le pneu et dans le phare."""
import sys
sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
from cotes_tour import change


def table(T):
    return lambda f, q, v, l: T.get((f, q), {}).get(v)


# ---------------------------------------------------------------- logement
edite("pieces_train_soute.py", [
    ("    n = 42; L = G_L; ri = G_R - .27", "    n = 30; L = G_L; ri = G_R - .27"),
    ("    for s in (-.60, 0, .60, 1.20, 1.80, 2.40, 3.00, L - .20, L - .08):", "    for s in (-.60, 0, .74, 1.48, 2.22, 2.96, L - .20, L - .08):"),
    ("def _ovale(r, n=32):", "def _ovale(r, n=24):"),
    ("(.15, .915), (.225, .895), (.235, .865), (.165, .845), (.215, .815), (.225, .775), (.19, .755), (-.02, .750)", "(.15, .915), (.235, .882), (.165, .845), (.22, .800), (.19, .755), (-.02, .750)"),
    ("def rivet(r=.085, h=.035, fin=KAKI, n=7):", "def rivet(r=.085, h=.035, fin=KAKI, n=6):"),
    ("f = lambda x, k: float(np.interp(x, R[::-1, 0], R[::-1, k])); n = 20; S = []", "f = lambda x, k: float(np.interp(x, R[::-1, 0], R[::-1, k])); n = 17; S = []"),
    ("(xd, -10.74, -75.9), (xd, -10.74, -74.96)], [1.2, .7], 24), .30, 16, GRIS)", "(xd, -10.74, -75.9), (xd, -10.74, -74.96)], [1.2, .7], 30), .30, 12, GRIS)"),
    ("(x, -12.9, a), (x, -20.6, a)], [2.0, .9], 15)", "(x, -12.9, a), (x, -20.6, a)], [2.0, .9], 20)"),
    ("(-19.80, .37), (-19.78, 0)], 18, \"mastic_creme\"", "(-19.80, .37), (-19.78, 0)], 15, \"mastic_creme\""),
    ("(-21.95, .45), (-21.80, .40), (-21.80, 0)], 16, CAOUT)", "(-21.95, .45), (-21.80, .40), (-21.80, 0)], 13, CAOUT)"),
    ("(-7.21, -25.49, A_F + .40)], .8, 24), .23, 14, FLEX)", "(-7.21, -25.49, A_F + .40)], .8, 30), .23, 10, FLEX)"),
    ("(x, -10.84, -74.96)], [.8, .5], 24), .41, 16, GRIS)", "(x, -10.84, -74.96)], [.8, .5], 30), .41, 14, GRIS)"),
    ("C = coude([(x, yh, -77.6), (x, yh, -77.25), (x, -10.66, -75.95)], .8, 24)", "C = coude([(x, yh, -77.6), (x, yh, -77.25), (x, -10.66, -75.95)], .8, 30)"),
    ("for t in np.linspace(-90, 90, 9)]; s[0] = (s[0][0], 0)", "for t in np.linspace(-90, 90, 8)]; s[0] = (s[0][0], 0)"),
])
S = {("_bride", "revolution"): {12: 10}, ("_passe_fil", "revolution"): {16: 12}, ("cable_gaine", "revolution"): {14: 11, 10: 8}, ("drains", "revolution"): {14: 12, 12: 10}, ("gaine_orange", "revolution"): {28: 24}, ("gaine_orange", "rond"): {20: 14}, ("mastic", "balaye"): {7: 5, 6: 5},
     ("purge", "revolution"): {24: 20}, ("tige_rotule", "revolution"): {16: 13}, ("tige_rotule", "tige"): {10: 8}, ("tige_rotule", "balaye"): {10: 8}, ("tuyau_droit", "balaye"): {16: 13}, ("tuyau_droit", "revolution"): {12: 10}, ("tuyau_gauche", "balaye"): {16: 14},
     ("tuyau_gauche", "rond"): {16: 14}, ("visserie", "revolution"): {10: 8}}
change("pieces_train_soute.py", table(S))

# ---------------------------------------------------------------- verin, durites, attaches
edite("pieces_train_verin.py", [
    ("P = souple([v_(q_) for q_ in P], 1.0); l = longueur(P)[-1]", "P = souple([v_(q_) for q_ in P], 1.2); l = longueur(P)[-1]"),
    ("for t in np.linspace(0, 1, 14)], .20, 10, \"flexible_noir\")", "for t in np.linspace(0, 1, 12)], .20, 8, \"flexible_noir\")"),
    ("np.linspace(a0, 2 * math.pi - a0, 23)[1:-1]]", "np.linspace(a0, 2 * math.pi - a0, 19)[1:-1]]"),
    ("return loft(N, CORPS, [cercle(0, 0, .985, 28)])", "return loft(N, CORPS, [cercle(0, 0, .985, 22)])"),
    ("for t in np.linspace(a, 146, 10)] + [(1.77, .395), (1.63, .41), (1.52, .47), (1.44, .57), (1.30, .62)]", "for t in np.linspace(a, 146, 8)] + [(1.77, .395), (1.63, .41), (1.48, .515), (1.30, .62)]"),
    ("P = souple([m] + [v_(q) for q in GAINE_AV], .45)", "P = souple([m] + [v_(q) for q in GAINE_AV], .60)"),
    ("for t in np.linspace(123, -123, 27)]", "for t in np.linspace(123, -123, 23)]"),
    ("n + \"_noeud\", 850, BLANC", "n + \"_noeud\", 660, BLANC"),
    ("n + \"_f%d\" % i, 152, BLANC", "n + \"_f%d\" % i, 124, BLANC"),
    ("p = balaye(souple([v_(q) for q in BRAS], .55), .185, 10, NOIR_P)", "p = balaye(souple([v_(q) for q in BRAS], .85), .185, 8, NOIR_P)"),
    ("\"ATTACHE_PLATINES_%d\" % c, 640 if c > 0 else 300, NOIR_P", "\"ATTACHE_PLATINES_%d\" % c, 480 if c > 0 else 220, NOIR_P"),
    ("\"VERIN_SUPPORT_AR_f\", 620, CORPS", "\"VERIN_SUPPORT_AR_f\", 460, CORPS"),
    ("((C0, DC, SC - .20, LC - 2.68, RC, 22),)", "((C0, DC, SC - .20, LC - 2.68, RC, 18),)"),
    ("def _tube_b(z1, n=20):", "def _tube_b(z1, n=18):"),
    ("d = K.DIR_DOUILLE[\"y\"]; p = Piece(); n = 18; b = \"acier_chaud\"", "d = K.DIR_DOUILLE[\"y\"]; p = Piece(); n = 14; b = \"acier_chaud\""),
])
V = {("corps_fut", "revolution"): {36: 28, 22: 18, 10: 8}, ("_contact", "revolution"): {12: 10, 10: 8}, ("contacts", "balaye"): {8: 6}, ("contacts", "rond"): {10: 8, 8: 6}, ("cuvette", "revolution"): {32: 26}, ("flexibles", "balaye"): {12: 10}, ("flexibles", "revolution"): {14: 11, 10: 9},
     ("flexibles", "rond"): {14: 11, 12: 9}, ("_bout", "revolution"): {10: 9}, ("_coude", "balaye"): {9: 8}, ("_coude_tole", "balaye"): {9: 8}, ("_embout_durite", "rond"): {14: 11, 10: 8}, ("oeil", "revolution"): {24: 20}, ("oeil", "cercle"): {26: 22}, ("palier_ar", "revolution"): {22: 18, 18: 14},
     ("platines", "rond"): {12: 9, 14: 10}, ("rotules", "revolution"): {24: 18, 16: 13}, ("support_ar", "revolution"): {22: 16, 24: 18}, ("support_ar", "rond"): {18: 14}, ("tuyaux", "balaye"): {9: 8}, ("tuyaux", "rond"): {12: 10, 10: 8}, ("attache", "revolution"): {14: 10}, ("bras", "revolution"): {12: 9},
     ("contre_ecrou", "tige"): {24: 20}, ("boulons", "rond"): {9: 8}, ("tige_chrome", "rond"): {36: 32}}
change("pieces_train_verin.py", table(V))

# ---------------------------------------------------------------- commande de direction
edite("pieces_train_direction.py", [
    ("\"DIR_CAME\", 1880, pas=.042)", "\"DIR_CAME\", 1560, pas=.042)"),
    ("\"g\", 980, pas=.042, vif=.03)", "\"g\", 860, pas=.042, vif=.03)"),
    ("\"g\", 920, pas=.042, vif=.03)", "\"g\", 800, pas=.042, vif=.03)"),
    ("\"g\", 1330, pas=.042, vif=.03)", "\"g\", 1130, pas=.042, vif=.03)"),
])
D = {("tube_ressort", "revolution"): {28: 24, 18: 15, 14: 11, 10: 8}, ("tube_ressort", "rond"): {14: 11}, ("bielle", "revolution"): {16: 14}, ("bielle_liaison", "revolution"): {18: 15}, ("chape_arriere", "revolution"): {20: 17}, ("chape_ressort", "revolution"): {20: 17}, ("chape_liaison", "revolution"): {18: 15},
     ("chape_u", "revolution"): {16: 14}, ("_oeil", "revolution"): {16: 14}, ("bille", "revolution"): {14: 12}, ("_bille_oeil", "revolution"): {14: 12}, ("cage", "revolution"): {14: 12}, ("shimmy_corps", "revolution"): {16: 14}, ("shimmy_socle", "revolution"): {17: 14, 12: 10}, ("shimmy_doigt", "revolution"): {16: 13, 12: 10},
     ("shimmy_tige", "revolution"): {14: 12}, ("arbre", "revolution"): {16: 13}, ("bouchon_tete", "revolution"): {26: 20, 22: 16}, ("bouchon_tete", "rondelle"): {14: 12}, ("boulon", "revolution"): {14: 12, 8: 7}, ("butee", "revolution"): {12: 10}, ("relais", "cercle"): {12: 11}}
change("pieces_train_direction.py", table(D))

# ---------------------------------------------------------------- phare
edite("pieces_train_phare.py", [
    ("TOUR = 60                                          # segments des grands cercles", "TOUR = 52                                          # segments des grands cercles"),
    ("else [entre(a, b, 3)]", "else [entre(a, b, 2)]"),
    ("for y in entre(c0, c1, min(m, 3))]", "for y in entre(c0, c1, min(m, 2))]"),
    ("filets(.216, .362, .088, .040, sombre, 8)", "filets(.216, .362, .088, .050, sombre, 8)"),
    ("filets(-xd + .040, -xg - .040, .069, .036, \"acier_chaud\", 7, .015) + filets(.368, .553, .069, .040, \"acier_chaud\", 7, .015)", "filets(-xd + .040, -xg - .040, .069, .055, \"acier_chaud\", 6, .015) + filets(.368, .553, .069, .055, \"acier_chaud\", 6, .015)"),
])

change("pieces_train_phare.py", table({("boulons", "revolution"): {14: 12, 20: 16, 18: 15, 10: 8}}))

# ---------------------------------------------------------------- pneu et levre de la jante
edite("pieces_train_roue.py", [
    ("D = [(q, 96, 0) for q in e[:-1]]", "D = [(q, NP, 0) for q in e[:-1]]"),
    ("\"pneu_use\" if N[i] == N[(i + 1) % k] == 96 and rm > 6.44", "\"pneu_use\" if N[i] == N[(i + 1) % k] == NP and rm > 6.44"),
    ("NC = 32 ", "NP = 80                                                     # segments du pneu : 0,14 mm de fleche au rayon de 176 mm\nNC = 32 "),
    ("LEVRE = [((2.131, 2.93), 96), ((2.176, 2.985), 96), ((K.JANTE[\"demi_largeur\"] + .004, 3.03), 96), ((K.JANTE[\"demi_largeur\"], 3.14), 96), ((2.15, 3.217), 96), ((2.085, K.JANTE[\"r_rebord\"]), 96)]",
     "LEVRE = [((2.131, 2.93), 72), ((2.176, 2.985), 72), ((K.JANTE[\"demi_largeur\"] + .004, 3.03), 72), ((K.JANTE[\"demi_largeur\"], 3.14), 72), ((2.15, 3.217), 72), ((2.085, K.JANTE[\"r_rebord\"]), 72)]"),
])

# ---------------------------------------------------------------- charnieres fixes des trappes
edite("pieces_train_trappes.py", [
    ("n = [(e0 + .005, vt)] + cercle(0, 0, r, 11, t0, t1) + [(e1 - .008, vt)]", "n = [(e0 + .005, vt)] + cercle(0, 0, r, 9, t0, t1) + [(e1 - .008, vt)]"),
    ("if k == 2: A(mastic(.27, .10, 12) + boulon(", "if k == 2: A(mastic(.27, .10, 10) + boulon("),
    # vu de dehors, porte fermee : le chant de la lame encastree qui regarde les noeuds est sombre, les tetes fraisees sont vraiment a fleur
    (".012, .15, fin=BLANC), lambda x, y, z: z < .14 and x > .33, NOIR), a)", ".012, .15, fin=BLANC), lambda x, y, z: z < .14, NOIR), a)"),
    ("A(revolution([(.03, 0), (.03, .16 - p / 3), (-.002, .15 - p / 3), (.010, 0)], 9, NOIR)", "A(revolution([(.03, 0), (.03, .158 - p / 3), (.0095, .154 - p / 3), (.0095, 0)], 12, NOIR)"),
    # latte : le dos de l'aile, le dessous et les bouts, qu'on verrait de dehors par les crans des charnieres, sont sombres
    ("P.append(couche(voile([S_(u, v, a0 - e, d) for u, v, e, d in av] + [S_(.90, .505, a0 + (a1 - a0) * t / n) for t in range(1, n)] + [S_(u, v, a1 + e) for u, v, e in ar], BLANC), c))",
     "P.append(couche(noircit(voile([S_(u, v, a0 - e, d) for u, v, e, d in av] + [S_(.90, .505, a0 + (a1 - a0) * t / n) for t in range(1, n)] + [S_(u, v, a1 + e) for u, v, e in ar], BLANC), 9), c))"),
])
edite("pieces_train_soute.py", [
    ("for x in np.linspace(-5.0, 5.0, 6): p = p + vis_croix(.14, .03, VISS)",
     "# levre souple du joint, couchee vers l'arriere au-dessus du bord des trappes fermees : de dehors, la fente de devant reste sombre [E] ; elle se retire devant les charnieres\n"
     "    k = np.interp(np.abs(X2 := np.array([-5.75, -5.2, -4.85, -2.6, 0, 2.6, 4.85, 5.2, 5.75])), [4.85, 5.2], [1.0, .30]); p = p + anneaux([[(x, y_peau(x, am) + h, a0 + (d * f if d < -.03 else d)) for d, h in ((.05, .36), (-.025, .36), (-.028, .225), (-.27, .212), (-.285, .19), (-.27, .172), (-.012, .172), (.004, .29), (.05, .30))] for x, f in zip(X2, k)], CAOUT)\n"
     "    for x in np.linspace(-5.0, 5.0, 6): p = p + vis_croix(.14, .03, VISS)"),
])
