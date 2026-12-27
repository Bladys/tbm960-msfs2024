# ecrit la liste des etapes de la chaine complete : construire, controler, cuire, peindre, finir, regarder.  python fait_chaine.py R SF J PY zone prefixe passes sortie.json
import sys, json
R, SF, J, PY, Z, PRE, PAS, OUT = sys.argv[1:9]; E = R + "/essais/" + Z; W = R + "/peaux_vitrages/travail"; I = R + "/peaux_vitrages/images"; L = "AFBTPCD"; F = E + "/projet/TBM960_FUSELAGE.blend"; FUS = J + "/TBM960_FUSELAGE.blend"; V = W + "/vues_pv.py"
p = lambda *a: ["p", PY, "-X", "utf8", "-B"] + list(a); X = [["b", SF + "/construire_fus.py", E, "modules=peau,vitrage,karman,immat", "nom=fus1.blend"]]
X += [["b?", SF + "/controle_fus.py", E + "/fus1.blend", m] for m in ("peau", "vitrage", "karman", "immat")]
X += [["b?", SF + "/collisions_fus.py", E + "/fus1.blend", "module=karman", "min=.04", "etats=oxygene"], ["b?", W + "/controle_bandes.py", E + "/fus1.blend", "voisins=" + FUS, "tout=1"], ["b?", W + "/ecart_formes.py", E + "/fus1.blend", FUS]]
X += [["b", SF + "/cuire_fus.py", E, L], p(SF + "/peindre_fus.py", E, E + "/projet/texture", L), p(SF + "/etiquettes_fus.py", E, E + "/projet/texture"), p(W + "/complete_etiq.py", J + "/texture", E + "/projet/texture"), ["b", SF + "/finaliser_fus.py", E, E + "/projet"]]
X += [["b?", V, F, W + "/" + v, I, "prefixe=" + PRE, "passes=" + PAS] for v in ("vues_fin1.json", "vues_fin2.json", "vues_jour.json")]
json.dump(X, open(OUT, "w", encoding="utf8"), indent=1); print(len(X), "etapes")
