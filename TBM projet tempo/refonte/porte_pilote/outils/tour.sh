# un tour complet dans un seul Blender.   bash tour.sh <n> <definition> <vues> [etapes : c construit, k controles, u cuit+peint+finit, v vues, j jamais vues, m avec le poste detaille]
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=${LIMITE:-3400} ATLAS=$2; W="$R/porte_pilote/travail"; E="$R/essais/porte_pilote"
[[ ${4:-ckuv} == *c* ]] && bash refonte/outils/essai_module.sh porte_pilote porte_pilote,vitrage PDACBT $2 d > refonte/porte_pilote/travail/d$1.log 2>&1
"$PY" -X utf8 -B - "$1" "$2" "$3" "${4:-ckuv}" "$R" "$SF" "$A" "$EXTRA" <<'PY'
import sys, json
n, q, vues, et, R, SF, A, extra = sys.argv[1:9]; W, E = R + "/porte_pilote/travail", R + "/essais/porte_pilote"; J = E + "/journaux"; L = []; O = R + "/porte_pilote/outils"; sh = "C:/Program Files/Git/usr/bin/bash.exe"
if "c" in et: L.append(dict(nom="construit", script=SF + "/construire_fus.py", args=[E, "modules=porte_pilote,vitrage", "nom=fus1.blend"], log=J + "/construit.log", stop=1)); L.append(dict(nom="compte", script=O + "/compte.py", args=[E + "/fus1.blend", "porte_pilote"], log=W + "/compte%s.txt" % n))
if "k" in et: L += [dict(nom="controle", script=SF + "/controle_fus.py", args=[E + "/fus1.blend", "porte_pilote"], log=W + "/controle%s.log" % n), dict(nom="collisions", script=SF + "/collisions_fus.py", args=[E + "/fus1.blend", "module=porte_pilote", "min=.04", "etats=pilote"], log=W + "/collisions%s.log" % n)]
if "u" in et: L += [dict(nom="cuit", script=SF + "/cuire_fus.py", args=[E, "PDACBT"], log=J + "/cuit.log", stop=1), dict(nom="peint", commande=[sh, "-l", R + "/outils/essai_module.sh", "porte_pilote", "porte_pilote,vitrage", "PDACBT", q, "p"], log=W + "/peint%s.log" % n, stop=0), dict(nom="finit", script=SF + "/finaliser_fus.py", args=[E, E + "/projet"], log=J + "/finit.log", stop=1)]
if "v" in et: L.append(dict(nom="vues", script=O + "/vues.py", args=[E + "/projet/TBM960_FUSELAGE.blend", R + "/porte_pilote/images/apres_", "vues=" + vues, "contexte=" + A + "/projet/TBM960_FUSELAGE.blend", "remplace=porte_pilote,vitrage", "passes=32", *extra.split()], log=W + "/vues%s.log" % n))
if "m" in et: L.append(dict(nom="coin", script=O + "/coin.py", args=[E + "/projet/TBM960_FUSELAGE.blend", R + "/porte_pilote/images/coin%s_" % n, "vues=coin,large,zebre,ar,bas,gros,prise,ouverte,tourne", "rayons=1", "croise=1", "passes=32"], log=W + "/coin%s.log" % n))
if "a" in et: L.append(dict(nom="avant", script=O + "/vues.py", args=[R + "/essais/porte_pilote_avant/projet/TBM960_FUSELAGE.blend", R + "/porte_pilote/images/avant_", "vues=ho,dh,kt,siege5,siege1,voyants,p330,p980,m8,m13,tranche_ar", "contexte=" + A + "/projet/TBM960_FUSELAGE.blend", "remplace=porte_pilote,vitrage", "passes=32"], log=W + "/avant%s.log" % n))
if "j" in et: L.append(dict(nom="jamais", script=O + "/jamais_vues.py", args=[E + "/fus1.blend", "rayons=24", "coques=1", "detail=PP_FERRURES_PORTE"], log=W + "/jamais%s.log" % n))
json.dump(L, open(W + "/etapes%s.json" % n, "w"), indent=1)
PY
bl "$R/porte_pilote/outils/enchaine.py" "$W/etapes$1.json" 2>&1 | tail -40; date
