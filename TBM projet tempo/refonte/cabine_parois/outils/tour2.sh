# un tour complet en une seule attente dans la file : ETAPES=dc | dcupf | v   TAILLE=1024   bash tour2.sh <nom> <modules a construire> [-- <options de vues_cabine.py, etat ferme>] [-- <options, seconde passe>] ...
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; export PYTHONUTF8=1
N=$1; MODS=$2; shift 2; Z="$RP/cabine_parois"; O="$R/cabine_parois/outils"; J="$Z/travail/tour_$N.log"; E="$R/essais/cabine_parois"; EP="$RP/essais/cabine_parois"; SF="$R/cabine_parois/arbre/src/fuselage"; ET=${ETAPES:-dc}; export ATLAS=${TAILLE:-1024} SF_RELIEF="$SF"; X="$EP/projet/texture"; LT=${LETTRES:-C}
if [ "$NEUFS" = 1 ]; then REMPLACE="$MODS,cabine_meubles,sieges,porte_cabine"; VOISINS=("voisin1=$R/essais/cabine_meubles/projet/TBM960_FUSELAGE.blend;cabine_meubles" "voisin2=$R/essais/sieges/projet/TBM960_FUSELAGE.blend;sieges" "voisin3=$R/essais/porte_cabine/projet/TBM960_FUSELAGE.blend;porte_cabine"); fi
mkdir -p "$X" "$EP/journaux"; : > "$J"
"$PY" -X utf8 -B "$O/arbre.py" "$S" "$R/cabine_parois/arbre/src" >> "$J" 2>&1 || { echo "ARRET arbre" >> "$J"; exit 1; }
"$PY" -X utf8 -B -c "
import os, sys, shutil
a, b = sys.argv[1:]
for f in os.listdir(a):
    if f.endswith(('.png', '.xml')) and not os.path.exists(os.path.join(b, f)):
        try: os.link(os.path.join(a, f), os.path.join(b, f))
        except OSError: shutil.copy2(os.path.join(a, f), os.path.join(b, f))" "$A/projet/texture" "$E/projet/texture"
case $ET in *d*) for m in $(echo $MODS | tr , ' '); do [ -f "$SF/dessins_fus_$m.py" ] && "$PY" -X utf8 -B "$SF/dessiner_fus.py" "$E" $m 2>&1 | tail -1 | cut -c1-160 >> "$J"; done;; esac
L=(); plus() { [ ${#L[@]} -gt 0 ] && L+=("++"); L+=("$@"); }      # chaque etape commence par son nom
case $ET in *c*) plus construit "$SF/construire_fus.py" "$E" "modules=$MODS" nom=fus1.blend; plus compte "$O/compte.py" "$E/fus1.blend" cabine_parois,vitrage; plus "?controle" "$SF/controle_fus.py" "$E/fus1.blend" cabine_parois;; esac
case $ET in *u*) plus cuit "$SF/cuire_fus.py" "$E" $LT;; esac
case $ET in *[ur]*) plus "!relief" "$PY" -X utf8 -B "$O/relief_parois.py" "$E";; esac
case $ET in *p*) for n in $("$PY" -X utf8 -B -c "import sys; sys.path.insert(0, sys.argv[1]); import jeux_fus as J; print(' '.join(J.JEUX[l]['mat'] for l in sys.argv[2] if l in J.JEUX))" "$SF" "$LT" | tr -d '\r') TBM960_ETIQUETTES; do for q in ALBD COMP NORM; do rm -f "$X/${n}_$q.png"; done; done
  plus "!peint" "$PY" -X utf8 -B "$SF/peindre_fus.py" "$E" "$E/projet/texture" $LT; plus "!etiq" "$PY" -X utf8 -B "$SF/etiquettes_fus.py" "$E" "$E/projet/texture"; plus "!complete" "$PY" -X utf8 -B "$O/complete_etiquettes.py" "$A/projet/texture" "$E/projet/texture";; esac
case $ET in *f*) plus finit "$SF/finaliser_fus.py" "$E" "$E/projet";; esac
[ "$JOURS" = 1 ] && plus "?jours" "$O/jours.py" "$E/fus1.blend" "$R/essais/base/projet/TBM960_FUSELAGE.blend" "$MODS" pas=${PAS:-1.0}
B="${BLEND:-$E/fus1.blend}"; case $ET in *f*) B="$E/projet/TBM960_FUSELAGE.blend";; esac; k=0
while [ $# -gt 0 ]; do [ "$1" = "--" ] && shift; Q=(); while [ $# -gt 0 ] && [ "$1" != "--" ]; do Q+=("$1"); shift; done
  [ ${#Q[@]} -gt 0 ] && BB="$B"; [ "$VUE_FORME" = 1 ] && case " ${Q[*]} " in *" terre="*) BB="$E/fus1.blend";; esac; k=$((k+1)); plus "?vues$k" "$O/vues_cabine.py" "$BB" "$R/cabine_parois/images/$N.png" passes=${PASSES:-24} expo=.5 "lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14" "contexte=${CONTEXTE:-$R/essais/base/projet/TBM960_FUSELAGE.blend}" "remplace=${REMPLACE:-$MODS}" ${VOISINS:+"${VOISINS[@]}"} "${Q[@]}"; done
"$PY" -X utf8 -B - "$R/cabine_parois/travail/plan_$N.json" "${L[@]}" <<'FIN'
import sys, json
P, q = [], []
for a in sys.argv[2:] + ["++"]:
    if a == "++": P.append(q) if q else None; q = []
    else: q.append(a)
o = {"construit": 0, "compte": 1, "controle": 1, "jours": 9}; tot = [x for x in P if x[0].strip("?") in o or any(y.startswith("terre=") for y in x)]; tot.sort(key=lambda x: o.get(x[0].strip("?"), 5)); P = tot + [x for x in P if x not in tot]
json.dump(P, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=0); print("plan :", [x[0] for x in P])
FIN
rm -f "$Z/travail/plan_$N.log"; mkdir -p "$Z/travail/j_$N"; LIMITE=${LIMITE:-3000} bl "$O/chaine.py" "$R/cabine_parois/travail/plan_$N.json" "$R/cabine_parois/travail/j_$N" > "$Z/travail/j_$N/chaine.log" 2>&1
cat "$Z/travail/plan_$N.log" >> "$J"; cat "$Z/travail/j_$N"/*.log | grep -E "^COMPTE|DEFAUT|^module|RESULTAT|^image|Error|Traceback|px/in|decor hors|pente du relief|^JOUR" | cut -c1-230 >> "$J"
echo "TOUR FINI $(date +%H:%M:%S)" >> "$J"
