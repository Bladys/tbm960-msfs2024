# -*- coding: utf-8 -*-
"""Un tour complet du module sieges, en un seul Blender.  python tour.py <definition> <etapes : c construit, u cuit, r relief, p peint, f finit, k controles, v rendus> <prefixe> <vues separees par des virgules> [options de regarde_s.py...]
Ecrit le plan et rend sa ligne de commande ; journaux : refonte/essais/sieges_b/journaux."""
import json, os, subprocess, sys
N, ET, P, V = sys.argv[1:5]; X = sys.argv[5:]; W = os.environ["W"]; R = W + "/refonte"; SF = R + "/avion/src/fuselage"; E = R + "/essais/sieges_b"; J = E + "/journaux/"; T = E + "/projet/texture"; L = []; env = dict(ATLAS=N)
def s(j, script, *a, **k): L.append(dict(journal=J + j + ".log", script=script, args=list(a), env=env, **k))
if "c" in ET: s("construit", SF + "/construire_fus.py", E, "modules=sieges", "nom=fus1.blend")
if "u" in ET: s("cuit", SF + "/cuire_fus.py", E, "S")
if "r" in ET: s("relief", SF + "/relief_sieges.py", E, python=1)
if "p" in ET: s("peint", SF + "/peindre_fus.py", E, T, "S", python=1); s("etiquettes", SF + "/etiquettes_fus.py", E, T, python=1, libre=1)
if "f" in ET: s("finit", SF + "/finaliser_fus.py", E, E + "/projet")
if "v" in ET:
    LU = ["expo=.5", "lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14"]; DE = ["contexte=%s/avion/projet/TBM960_FUSELAGE.blend" % R, "remplace=sieges,CABINE_SIEGES_PASSAGERS,CABINE_SURPIQURES_PASSAGERS,CABINE_CEINTURES_PASSAGERS,CABINE_PIEDS_PASSAGERS,CABINE_ACCOUDOIRS_SIEGES"]
    Q = subprocess.run([sys.executable, R + "/sieges/vues.py", R + "/sieges/images/" + P] + V.split(","), capture_output=True, text=True, encoding="utf-8").stdout.split("\n"); s("voit", R + "/sieges/regarde_s.py", E + "/projet/TBM960_FUSELAGE.blend", *[q for q in Q if q], *LU, *DE, *(X or ["taille=1300x950", "passes=64"]))
if "w" in ET:                                             # dehors, porte ouverte, au soleil ; et sous les cameras des photos du vrai avion
    Q = subprocess.run([sys.executable, R + "/sieges/vues.py", R + "/sieges/images/" + P, "porte", "loin8", "loin13"], capture_output=True, text=True, encoding="utf-8").stdout.split("\n"); DE = ["contexte=%s/avion/projet/TBM960_FUSELAGE.blend" % R, "remplace=sieges,CABINE_SIEGES_PASSAGERS,CABINE_SURPIQURES_PASSAGERS,CABINE_CEINTURES_PASSAGERS,CABINE_PIEDS_PASSAGERS,CABINE_ACCOUDOIRS_SIEGES"]
    s("voit_dehors", R + "/sieges/regarde_s.py", E + "/projet/TBM960_FUSELAGE.blend", *[q for q in Q if q], "etat=cabine:1", "taille=1300x950", "passes=48", *DE, libre=1); s("voit_photos", R + "/sieges/regarde_s.py", E + "/projet/TBM960_FUSELAGE.blend", R + "/sieges/images/x.png", "photos=ho_cabine,dh_cabine", "passes=48", "expo=.5", "lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14", *DE, libre=1)
if "k" in ET: s("controle", SF + "/controle_fus.py", E + "/fus1.blend", "sieges", libre=1); s("releve", R + "/sieges/releve.py", E + "/fus1.blend", E + "/releve.npz", "CABINE_", libre=1); s("collisions", SF + "/collisions_fus.py", E + "/fus1.blend", "module=sieges", "min=.04", "etats=cabine", libre=1)
json.dump(L, open(E + "/plan.json", "w", encoding="utf-8"), indent=1); print(E + "/plan.json")
