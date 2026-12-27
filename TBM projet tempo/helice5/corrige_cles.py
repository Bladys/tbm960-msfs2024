# -*- coding: utf-8 -*-
import os
p = "H:/TBM 980/TBM 960/TBM projet tempo/helice5/ecrit_helice.py"; s = open(p, encoding="utf-8").read()
L = [
 ('"prop_mod_stall_aoa_scaler": (2.0, "la pale perd la moitie de sa portance a 29 degres d\'incidence ; 13 degres au point fixe a plein couple [calcul]")', '"prop_mod_stall_aoa_scaler": (1.69, "[D] valeur de la documentation : la pale perd la moitie de sa portance a 34 degres d\'incidence")'),
 ('"prop_mod_stall_aoa_power": (4.0, "decrochage de pale plus franc que le defaut 2 [E]")', '"prop_mod_stall_aoa_power": (2.0, "[D] valeur de la documentation")'),
 ('"prop_mod_zero_lift_drag_cf": (0.0069, "calcule avec la CFD pour retrouver la poussee vraie du point fixe a 228 kt, de 37 a 100 % de couple [calcul sur 832 points mesures dans le jeu]")', '"prop_mod_zero_lift_drag_cf": (0.0100, "[D] valeur de la documentation")'),
 ('"prop_mod_lift_efficiency_cf": (0.70, "meme calcul")', '"prop_mod_lift_efficiency_cf": (0.30, "MULTIPLIE la trainee induite des pales : plus petit = plus de poussee [mesure dans le jeu, 24/12/2026 : .70 donnait 2380 lb au point fixe, .61 en donnait 2540]. Valeur calculee avec la CFD pour la poussee vraie du point fixe a 228 kt")'),
 ('"thrust_scalar": (0.971, "meme calcul : point fixe 2776 lb a 100 % de couple, pour 2800 environ sur l\'avion")', '"thrust_scalar": (0.985, "meme calcul : point fixe 2760 lb a 100 % de couple, pour 2800 environ sur l\'avion")'),
 ('donne vers 170 lb de poussee et 3 % de couple au ralenti, comme sur les films [E]', 'donne 1 120 tr/min et 3 % de couple au ralenti, comme sur les films [mesure dans le jeu]'),
]
for a, b in L: assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
q = "H:/TBM 980/TBM 960/TBM projet tempo/essai_2312/avions_071.py"; t = open(q, encoding="utf-8").read(); i = t.index("V = {"); j = t.index("}\nfor c in", i)
t = t[:i] + '''V = {
    "J1": {EN: hel(prop_mod_stall_aoa_scaler=1.8, prop_mod_stall_aoa_power=3, prop_mod_zero_lift_drag_cf=0.007, prop_mod_lift_efficiency_cf=0.29, thrust_scalar=0.955)},
    "J2": {FM: "[AERODYNAMICS]\\ndrag_coef_zero_lift=0.0225\\n"},
''' + t[j:]
t = t.replace("J1 : decrochage de pale plus franc ; J2 : trainee un peu plus faible ; J3 : poussee + 4 %.", "J1 : decrochage de pale plus franc ; J2 : trainee un peu plus faible."); open(q, "w", encoding="utf-8").write(t)
