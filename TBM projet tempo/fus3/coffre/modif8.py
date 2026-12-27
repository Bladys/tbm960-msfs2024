# -*- coding: utf-8 -*-
from modif1 import rempl
rempl("pieces_fus_coffre.py",[
("""Z_PR = B.norme(np.array([.60, -.78, .08]));""","""Z_PR = B.norme(np.array([.60, -.78, .20]));"""),
("""# axe et embase de la prise : embouchure recalee sur LVYd (liseré ovale visible)""","""# axe et embase de la prise : embouchure recalee sur LVYd (liseré ovale visible) et retrouvee sur F-HAHF ; corps penche vers l'avant, 12 degres sur LVYd, 15 a 25 sur F-HAHF [M]"""),
("""    M = R_PR; n = 26; t = np.linspace(""","""    M = R_PR @ tra(0, 0, 2.05) @ G.rot("X", -10) @ tra(0, 0, -2.05); n = 26; t = np.linspace("""),
("""(9.45, .60), (9.50, .56), (9.50, 0)], 18, "caoutchouc_noir", seuil=50);""","""(9.45, .60), (9.50, .56), (9.50, 0)], 14, "rouge_peint", seuil=50);"""),
("""    f = p.T(M); E = lambda z: (M @ np.array([0, 0, z, 1.0]))[:3]; q = B.cable([E(9.35), E(10.6), E(12.2), (26.0, -34.5, -68.4), (27.6, -42.0, -66.9), (29.6, -48.6, -65.0), (33.4, -51.9, -62.2), (39.0, -52.42, -58.6), (46.5, -52.42, -53.6), (55.0, -52.42, -50.4), (63.0, -52.42, -45.5)], .55, 14, "gaine_noire", 1.7)
""","""    # deux cables orange cote a cote, lies de noir : trace jusqu'au sol releve sur F-HAHF (photo 651) [M] ; suite au sol [E]
    f = p.T(M); E = lambda z: (M @ np.array([0, 0, z, 1.0]))[:3]; P = np.array(souple([E(9.35), E(10.5), (23.62, -29.0, -67.0), (24.0, -32.1, -66.05), (24.2, -36.2, -64.75), (24.2, -39.0, -64.4), (24.1, -41.4, -64.7), (23.9, -45.0, -65.65), (23.95, -48.4, -66.3), (24.4, -51.0, -65.9), (25.6, -52.55, -63.6), (28.0, -52.7, -59.6), (32.5, -52.7, -55.4), (40.0, -52.7, -51.4), (51.0, -52.7, -48.2), (63.0, -52.7, -45.5)], 2.4))
    u = np.gradient(P, axis=0); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.abs(u[:, 1:2]); s = np.cross(u, w * np.array([1.0, 0, 0]) + (1 - w) * np.array([0, 1.0, 0])); s /= np.linalg.norm(s, axis=1, keepdims=True); q = balaye(P + .285 * s, .275, 9, "silicone_orange") + balaye(P - .285 * s, .275, 9, "silicone_orange")
    for y in (-28.3, -40.4, -49.2): i = int(np.argmin(np.abs(P[:, 1] - y))); q += extrusion(ovale(1.20, .64, 12), -.13, .13, fin="noir_mat").T(repere(P[i], u[i], s[i]))
"""),
("""Fiche rouge du groupe de parc, enfoncée dans la prise, et son câble noir jusqu'au sol : à montrer seulement branché, trappe ouverte", "[P] F-HAHF, N900 ; [E] cotes et tracé\"""","""Fiche rouge du groupe de parc, enfoncée dans la prise, et ses deux câbles orange jusqu'au sol : à montrer seulement branché, trappe ouverte", "[M] F-HAHF : inclinaison, câbles, tracé jusqu'au sol ; [P] N900 ; [E] cotes de la fiche, suite au sol\""""),
# rondeurs allegees dans la barre de remorquage (petites pieces, au fond du coffre)
("""(X(18.6), 0)], 30, "rouge_peint",""","""(X(18.6), 0)], 24, "rouge_peint","""),
("""(X(10.3), .78), (X(10.3), 0)], 24, "rouge_peint")""","""(X(10.3), .78), (X(10.3), 0)], 20, "rouge_peint")"""),
("""], 26, "plastique_blanc", ferme=True)""","""], 22, "plastique_blanc", ferme=True)"""),
("""], 24, "inox_poli", ferme=True)""","""], 20, "inox_poli", ferme=True)"""),
("""(2.0, .21), (1.45, .19), (1.45, 0)], 16, "chrome", seuil=30)""","""(2.0, .21), (1.45, .19), (1.45, 0)], 12, "chrome", seuil=30)"""),
("""(2.40, .20), (2.46, .14), (2.46, 0)], 16, "chrome", seuil=30)""","""(2.40, .20), (2.46, .14), (2.46, 0)], 12, "chrome", seuil=30)"""),
("""(.42, r + .08), (.42, r - .02)], 22, "caoutchouc_noir", ferme=True)""","""(.42, r + .08), (.42, r - .02)], 18, "caoutchouc_noir", ferme=True)"""),
])
