# -*- coding: utf-8 -*-
"""Ecrit helice_070.json, lu par essai_2312/cfg_070.py : cles de l'helice a cinq pales, avec leur note."""
import json, sys
H = {
 "propeller_blades": (5, "cinq pales [O] ; la documentation s'arrete a 4 [D], mais le jeu en accepte 5 et la poussee mesuree le confirme [mesure dans le jeu, 24/12/2026]"),
 "prop_mod_aspect_ratio": (4.5, "allongement d'une pale : la surface totale des cinq pales reste celle d'avant (4 pales a 3,6) [E]"),
 "prop_mod_stall_aoa_scaler": (1.69, "[D] valeur de la documentation : la pale perd la moitie de sa portance a 34 degres d'incidence"),
 "prop_mod_stall_aoa_power": (2.0, "[D] valeur de la documentation"),
 "prop_mod_zero_lift_drag_cf": (0.0100, "[D] valeur de la documentation"),
 "prop_mod_lift_efficiency_cf": (0.30, "MULTIPLIE la trainee induite des pales : plus petit = plus de poussee [mesure dans le jeu, 24/12/2026 : .70 donnait 2380 lb au point fixe, .61 en donnait 2540]. Valeur calculee avec la CFD pour la poussee vraie du point fixe a 228 kt"),
 "thrust_scalar": (1.015, "[mesure dans le jeu, 24/12/2026] .985 donnait 2600 lb au point fixe, 2330 a 50 kt, 1590 a 138 kt et 1068 a 228 kt, soit 1 a 4 % de moins que la poussee tiree du manuel (8 % au point fixe) : 3 % de plus"),
 "minimum_reverse_beta": (-13.0, "l'avion inverse a -9.3 degres [O1 1.3.1], soit -6.8 dans le decalage de beta_min ; la CFD du jeu ne rendait alors que 216 lb a l'arret. A -13 : 725 a 880 lb a l'arret, 1250 a 1690 lb entre 60 et 75 kt [mesures dans le jeu]"),
 "minimum_on_ground_beta": (4.0, "petit pas au sol, lu a 65,9 % du rayon : donne 1 120 tr/min et 3 % de couple au ralenti, comme sur les films [mesure dans le jeu]"),
 "density_on_torque_table": ("0.000225:0, 0.000587:0.6, 0.000857:0.92, 0.000889:0.96, 0.000922:0.99, 0.000957:1, 0.000992:1, 0.002377:1", "la meme table est dans systemes/source.py : le FADEC en deduit le Ng a commander"),
 "torque_automatic_limit": (2491, "limite automatique, juste au-dessus des 100 % : le FADEC de l'avion (SYS_LOI) tient le couple lui-meme"),
}
json.dump(H, open("H:/TBM 980/TBM 960/TBM projet tempo/helice5/helice_070.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(H), "cles")
