# bash tout_brut.sh <n> : construit en brut escalier+coffre et vitrage, mesure, assemble avec le reste de l'avion -> essais/escalier_coffre/tout<n>.blend
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; Z=refonte/escalier_coffre; E="$R/essais/escalier_coffre"; n=$1; J1=$Z/images/brut_$n
bl "$SF/construire_fus.py" "$E" brut modules=escalier,coffre nom=brut_ec.blend 2>&1 | grep -E "Error|Traceback|line [0-9]|assert|module|dos de" | cut -c1-300 > $J1.log
bl "$SF/construire_fus.py" "$E" brut modules=vitrage nom=brut_v.blend 2>&1 | grep -E "Error|Traceback|line [0-9]|assert|module|dos de" | cut -c1-300 >> $J1.log
bl $Z/outils/mesure.py "$E/brut_ec.blend" "$E/brut_ec.json" modules=escalier,coffre 2>&1 | grep -E "^(total|module|escalier|coffre|TOTAL)|tri" | tail -n 5 | cut -c1-200 >> $J1.log
"$PY" -X utf8 $Z/outils/tableau.py essais/escalier_coffre/brut_ec.json escalier_coffre/avant/mesure_escalier_coffre.json tri 300 > $J1.txt
bl $Z/outils/mesure.py "$E/brut_v.blend" "$E/brut_v.json" modules=vitrage noms=ISSUE_ > /dev/null 2>&1; "$PY" -X utf8 $Z/outils/tableau.py essais/escalier_coffre/brut_v.json escalier_coffre/avant/mesure_issue.json tri 300 >> $J1.txt
bl $Z/outils/combine.py "$R/avion/travail_fus/fus1.blend" "$E/brut_ec.blend" "$E/brut_v.blend" "$E/tout$n.blend" 2>&1 | grep -E "ajoutes|ecrit|Error" >> $J1.log; echo "fin" >> $J1.log
