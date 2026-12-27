# -*- coding: utf-8 -*-
from modif1 import rempl
rempl("pieces_fus_coffre.py",[
("""BAIE = [(18.6, -15.2), (15.20, -18.7), (15.20, -22.1)]; EP_BAIE = .05      # coins interieurs de la baie (x, y) et tole [E] ; a x 15,20 elle passe entre l'embase de la prise (x 15,27) et les deux bras du radiateur d'huile (x 15,10 au plus), qu'elle traversait""",
"""EP_BAIE = .05; BAIE = lambda a: [(18.6, -15.2)] + [(15.20 + .27 * min(max((a + 68.9) / 2.3, 0), 1.1), y) for y in (-18.7, -22.1)]      # tole et coins interieurs de la baie (x, y) a la station a [E] : le fond passe entre l'embase de la prise (x 15,27) et les deux bras du radiateur d'huile (x 15,05 a a -70, 15,34 a a -66,6), qu'il traversait"""),
("""    def fil(a): Q = np.array(chemin([haut(a)] + BAIE + [bas(a)], [1.2, 1.4, 1.2])); return Q
    s0, s1 = fil(a0), fil(a1); G0 = np.stack([np.c_[s0, np.full(len(s0), a0)], np.c_[s1, np.full(len(s1), a1)]], 1);""",
"""    def fil(a): Q = np.array(chemin([haut(a)] + BAIE(a) + [bas(a)], [1.2, 1.4, 1.2])); return Q
    s0 = fil(a0); G0 = np.stack([np.c_[s, np.full(len(s), a)] for s, a in ((s0, a0), (fil(-68.9), -68.9), (fil(a1), a1))], 1);"""),
("""[K.CAPOT.point([(K.U_HAUT + .55, -70.2)], -.155)[0][:2]] + BAIE, BAIE + [K.CAPOT.point""","""[K.CAPOT.point([(K.U_HAUT + .55, -70.2)], -.155)[0][:2]] + BAIE(-70.2), BAIE(-70.2) + [K.CAPOT.point"""),
])
