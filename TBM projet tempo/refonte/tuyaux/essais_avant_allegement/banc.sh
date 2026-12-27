# bash banc.sh <fonctions> : remplace dans la copie privee, construit la forme
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
"$PY" -X utf8 -B refonte/tuyaux/essais/remplace.py "$S/pieces_alentour.py" refonte/tuyaux/banc/avion/src/pieces_alentour.py | head -1 && LIMITE=${LIMITE:-2400} bl refonte/tuyaux/banc/outils/forme_moteur.py "$R/essais/tuyaux/${2:-forme}.blend" fonction=$1 | grep -v "Dots Stroke\|: Material\|quit"
