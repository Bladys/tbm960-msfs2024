# construction rapide d'un module sans rangement des UV, puis mesure : bash brut.sh coffre|escalier|vitrage [n lignes]
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; m=$1; n=${2:-14}; k=${m:0:1}; E="$R/essais/escalier_coffre"
bl "$SF/construire_fus.py" "$E" brut modules=$m nom=brut_$k.blend 2>&1 | grep -E "Error|Traceback|line [0-9]|assert|module" | tail -8 | cut -c1-300
if [ $m = vitrage ]; then bl "$R/escalier_coffre/outils/mesure.py" "$E/brut_$k.blend" "$E/brut_$k.json" modules=vitrage noms=ISSUE_ 2>&1 | tail -6 | cut -c1-200; "$PY" -X utf8 refonte/escalier_coffre/outils/tableau.py essais/escalier_coffre/brut_$k.json escalier_coffre/avant/mesure_issue.json tri $n | cut -c1-130
else bl "$R/escalier_coffre/outils/mesure.py" "$E/brut_$k.blend" "$E/brut_$k.json" modules=$m 2>&1 | tail -9 | cut -c1-200; "$PY" -X utf8 refonte/escalier_coffre/outils/tableau.py essais/escalier_coffre/brut_$k.json escalier_coffre/avant/mesure_escalier_coffre.json tri $n | cut -c1-130; fi
