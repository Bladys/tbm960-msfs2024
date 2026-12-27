# bash essai2.sh <prefixe> "<f>" "<vues>" [etat] [sdir] [taille]
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; C="$R/porte_pilote/travail/creux"; export PYTHONDONTWRITEBYTECODE=1
bl "$C/atelier_c.py" "f=$2" etat=${4:-1} taille=${6:-1200x800} passes=24 sdir=${5:-.9,-.35,.6} sortie="$C/$1_" "vues=$3" 2>&1 | grep -E "poche|prise|dos |image|coule|Error|Trace|line|TOTAL|ecart"
