#!/bin/bash
# suite de l'assemblage apres la livree : pose, poids, chapitre 6, integration de la copie 5 (ne compile rien)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; W="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; S="$W/outils/assemblage.sh"; J=refonte/assemblage/journaux
export RS_SORTIE="$W/assemblage/livree/Raystudio_N530VX" TBM_PROJET="$W/avion/projet" RS_TRAVAIL="$W/assemblage/livree/travail"
while ! grep -q "LIVREE FINIE\|Error\|ARRET" $J/livree_suite.txt; do sleep 2; done; grep -E "alerte|LIVREE FINIE|Error|ARRET" $J/livree_suite.txt; grep -q "^0 alerte" $J/livree_suite.txt || exit 1
( cd refonte/livree/outils; "$PY" -X utf8 -B pose.py | tail -3; "$PY" -X utf8 -B pose.py sec | tail -2; "$PY" -X utf8 -B controle_fichiers.py | tail -3 ) | cut -c1-250; echo "posee $(date +%H:%M:%S)"
unset RS_SORTIE TBM_PROJET RS_TRAVAIL
for e in 5.3 6.1 6.2 6.3 6.4 6.5 6.6 6.7 6.8; do bash "$S" $e > $J/final_$e.txt 2>&1; c=$?; grep -E "^(ok|ECHEC) +[0-9]" $J/final_$e.txt | cut -c1-230; [ $c = 0 ] || { echo "arret a $e"; grep -hE "ECHEC|Error" $J/$e.log | head -20 | cut -c1-260; [ $e = 5.3 ] || exit 1; }; done
echo "chapitre 6 fini $(date +%H:%M:%S)"
