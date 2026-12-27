#!/bin/bash
# apres suite2 : pose dans le projet source, livree noire, poids, chapitre 6, integration « final ». Ne compile rien, n'installe rien.
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; W="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; B="$W/porte6/montage"; J="$B/journaux"; S="$W/outils/assemblage.sh"; OPT="base=refonte/porte6/montage lettres=CGSTDP admis=LUM_CABINE_FEU_POSTE_D,LUM_CABINE_FEU_POSTE_G"
et() { for e in "$@"; do bash "$S" $OPT $e > "$J/etape_$e.txt" 2>&1; c=$?; grep -E "^(ok|ECHEC|arret|A VOIR) " "$J/etape_$e.txt" | cut -c1-230; echo "etape $e code $c $(date +%H:%M:%S)"; [ $c = 0 ] || [ $e = 5.3 ] || { grep -hE "ECHEC|Error" "$J/$e.log" "$J/etape_$e.txt" 2>/dev/null | head -12 | cut -c1-260; exit 1; }; done; }
[ "$1" = apres ] || et 1.9 5.1
[ "$1" = apres ] || { "$PY" -X utf8 -B "$W/avion/src/paquet.py" "$W/avion/projet" > "$J/livree_paquet.txt" 2>&1; echo "paquet code $? $(date +%H:%M:%S)"; grep -E "ECHEC|RESULTAT" "$J/livree_paquet.txt" | cut -c1-200
( export RS_SORTIE="$B/livree/Raystudio_N530VX" TBM_PROJET="$W/avion/projet" RS_TRAVAIL="$B/livree/travail"; mkdir -p "$RS_SORTIE" "$RS_TRAVAIL"; cd refonte/livree/outils; "$PY" -X utf8 -B livree.py > "$J/livree_suite.txt" 2>&1; echo "livree code $? $(date +%H:%M:%S)"; grep -E "ALERTE|alerte|LIVREE FINIE|Error" "$J/livree_suite.txt" | cut -c1-220; grep -q "^0 alerte" "$J/livree_suite.txt" || exit 1
"$PY" -X utf8 -B pose.py | tail -2 | cut -c1-200; "$PY" -X utf8 -B pose.py sec | tail -1 | cut -c1-200; "$PY" -X utf8 -B controle_fichiers.py | tail -2 | cut -c1-200 ) || exit 1; }
[ "$1" = apres ] || et 5.3 6.1 6.2 6.3
et 6.4 6.5 6.6 6.7 6.8
cd cockpit_d/integration; export TBM960_COPIE=final; SANS_EXPORT=1 bash outils/reprend.sh > journaux/c6_reprend.txt 2>&1; echo "integration code $? $(date +%H:%M:%S)"; tail -12 journaux/c6_reprend.txt | cut -c1-300
