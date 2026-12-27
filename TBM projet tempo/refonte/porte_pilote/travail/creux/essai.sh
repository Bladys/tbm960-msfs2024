# bash essai.sh <prefixe> "<vues>"   garniture et vitrage d'essai, sans cuisson
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; C="$R/porte_pilote/travail/creux"; export PYTHONDONTWRITEBYTECODE=1
bl "$C/atelier_c.py" "f=garnitures:('haut',);" etat=1 taille=1200x800 passes=24 sdir=${3:-.9,-.35,.6} sortie="$C/$1_" "vues=$2" 2>&1 | grep -E "poche|prise|dos |image|coule|Error|Trace|line|ilots|TOTAL"
