# construction complete de la copie, controles, cuisson et vues.   fini.sh <definition> [etapes ckufv]
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; export LIMITE=2400 PYTHONDONTWRITEBYTECODE=1 ATLAS=$1; unset PP_CACHE; ET=${2:-ckufv}; C="$R/porte_pilote/travail/creux"; S="$C/src/fuselage"; E="$C/essai"; CB="/h/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/creux"; X="$CB/essai/projet/texture"; mkdir -p "$X"; OUT="$R/porte_pilote/outils"
if [[ $ET == *c* ]]; then "$PY" -X utf8 -B "$C/prepare.py"; bl "$S/construire_fus.py" "$E" modules=porte_pilote,vitrage nom=fus1.blend > "$CB/construit.log" 2>&1; bl "$OUT/compte.py" "$E/fus1.blend" porte_pilote > "$CB/compte.log" 2>&1; grep TOTAL "$CB/compte.log"; fi
if [[ $ET == *k* ]]; then bl "$S/controle_fus.py" "$E/fus1.blend" porte_pilote > "$CB/controle.log" 2>&1; bl "$S/collisions_fus.py" "$E/fus1.blend" module=porte_pilote min=.04 etats=pilote > "$CB/collisions.log" 2>&1; bl "$C/croise.py" "$E/fus1.blend" > "$CB/croise.log" 2>&1; grep -E "DEFAUT|RESULTAT" "$CB/controle.log" "$CB/collisions.log"; grep -E "croise|FINI" "$CB/croise.log"; bl "$C/poste.py" "$E/fus1.blend" > "$CB/poste.log" 2>&1; grep "^Z" "$CB/poste.log"; fi
if [[ $ET == *u* ]]; then "$PY" -X utf8 -B -c "
import os, sys, shutil
a, b = sys.argv[1:]
for f in os.listdir(a):
    if f.endswith(('.png', '.xml')) and not os.path.exists(os.path.join(b, f)): shutil.copy2(os.path.join(a, f), os.path.join(b, f))" "$A/projet/texture" "$E/projet/texture"
"$PY" -X utf8 -B "$S/dessiner_fus.py" "$E" porte_pilote > "$CB/dessin.log" 2>&1
bl "$S/cuire_fus.py" "$E" PDACBT > "$CB/cuit.log" 2>&1; echo "cuit $(date +%H:%M)"
"$PY" -X utf8 -B "$S/peindre_fus.py" "$E" "$E/projet/texture" PDACBT > "$CB/peint.log" 2>&1; "$PY" -X utf8 -B "$S/etiquettes_fus.py" "$E" "$E/projet/texture" >> "$CB/peint.log" 2>&1; echo "peint $(date +%H:%M)"; fi
if [[ $ET == *f* ]]; then bl "$S/finaliser_fus.py" "$E" "$E/projet" > "$CB/finit.log" 2>&1; echo "fini $(date +%H:%M)"; fi
grep -lE "Traceback|Error:" "$CB"/{construit,cuit,peint,finit,dessin}.log
F="$E/projet/TBM960_FUSELAGE.blend"
if [[ $ET == *v* ]]; then bl "$OUT/vues.py" "$F" "$C/f_" "vues=joint,siege,siege1,dehors0" "vue_joint=oeil=(-157,6.0,-128.0),cible=(23,6.0,-128.0),champ=18,taille=(1600,2000)" "contexte=$A/projet/TBM960_FUSELAGE.blend" remplace=porte_pilote,vitrage passes=32 > "$CB/vues.log" 2>&1; bl "$OUT/coin_haut.py" "$F" "$C/g_" vues=haut,haut2,haut3,coin,prise,bas rayons=1 croise=1 passes=32 > "$CB/coin.log" 2>&1; grep -E "Error|image|crois|CROIS" "$CB/vues.log" "$CB/coin.log" | cut -c1-260; fi; date
