# bash lance.sh <dossier> <etapes F c i k u p f r> [vues] [passes] [commun] [forme]  ; ATLAS, FACES, PIECES dans l'environnement ; un seul Blender pour tout
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export R J S PY LIMITE=7200 ATLAS=${ATLAS:-1024} SEULS="${PIECES-$(cat refonte/tuyaux/essais/noms.txt)}"
mkdir -p "$RP/essais/tuyaux/projet/texture"; "$PY" -X utf8 -B refonte/tuyaux/essais/plan.py "$@" || exit 1
case $2 in *c*) "$PY" -X utf8 -B refonte/tuyaux/banc/avion/src/decors.py "$R/essais/tuyaux" | tail -1
"$PY" -c "
import os, sys, shutil
a, b = sys.argv[1:]
for f in os.listdir(a):
    if f.endswith(('.png', '.xml')) and not os.path.exists(os.path.join(b, f)): shutil.copy2(os.path.join(a, f), os.path.join(b, f))" "$A/projet/texture" "$R/essais/tuyaux/projet/texture";; esac
bl "$R/tuyaux/essais/suite.py" "$R/essais/tuyaux/$1/etapes.json" > "refonte/essais/tuyaux/$1/suite.log" 2>&1; grep "^###\|^SUITE\|Error\|ARRET" "refonte/essais/tuyaux/$1/suite.log" | cut -c1-200; date
