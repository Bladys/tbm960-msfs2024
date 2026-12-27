# -*- coding: utf-8 -*-
"""24/12/2026 : avec la CFD, l'air souffle vers l'avant enleve l'essentiel de l'inversion a l'arret (-216 lb mesures au lieu de -963). Calage d'inversion et Ng releves ensemble."""
import os
B = "H:/TBM 980/TBM 960/TBM projet tempo/"
def r(f, L):
    s = open(B + f, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"
    for a, b in L: a, b = a.replace("\n", nl), b.replace("\n", nl); assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(B + f + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(B + f + ".neuf", B + f); print("ok", f)
r("systemes/source.py", [("        but = rs + (80.4 * rt - rs) * min(1, -t / 0.25)\n", "        but = rs + (84 * rt - rs) * min(1, -t / 0.25)      # a fond : 16 % de couple a 1 900 tr/min, la limite d'inversion du manuel\n")])
r("systemes/scenarios.py", [("abs(a.n1 - 80.4) < .4", "abs(a.n1 - 84) < .4")])
s = open(B + "helice5/ecrit_helice.py", encoding="utf-8").read(); a = ' "minimum_on_ground_beta": ('; assert s.count(a) == 1 and "minimum_reverse_beta" not in s
s = s.replace(a, ' "minimum_reverse_beta": (-13.0, "l\'avion inverse a -9.3 degres [O1 1.3.1], soit -6.8 dans le decalage de beta_min ; la CFD du jeu ne rendait alors que 216 lb a l\'arret [mesure dans le jeu] : angle augmente pour retrouver la poussee d\'inversion [calcul]"),\n' + a)
open(B + "helice5/ecrit_helice.py", "w", encoding="utf-8").write(s)
q = "essai_2312/avions_071.py"; s = open(B + q, encoding="utf-8").read(); a = "prop_mod_lift_efficiency_cf=0.29, thrust_scalar=0.955)},"; assert s.count(a) == 1
s = s.replace(a, "prop_mod_lift_efficiency_cf=0.29, thrust_scalar=0.955, minimum_reverse_beta=-15.5)},"); a = '"J2": {FM: "[AERODYNAMICS]\\ndrag_coef_zero_lift=0.0225\\n"},'; assert s.count(a) == 1
s = s.replace(a, '"J2": {FM: "[AERODYNAMICS]\\ndrag_coef_zero_lift=0.0225\\n", EN: hel(minimum_reverse_beta=-10.5)},'); open(B + q, "w", encoding="utf-8").write(s); print("ok helice et avions d'essai")
