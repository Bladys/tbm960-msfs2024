#!/bin/bash
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; W="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; P="$W/assemblage/fus"; J=refonte/assemblage/journaux; export LIMITE=1500 ATLAS=4096
d() { echo "$1 $(date +%H:%M:%S)"; }
"$PY" -X utf8 -B "$SF/dessiner_fus.py" "$P" > $J/pf_dessin.txt 2>&1 || { d "ECHEC dessin"; exit 1; }; d dessin
"$PY" -X utf8 -B "$W/outils/construire_tout.py" "$SF" "$P" places=2 seulement=1 modules=porte_pilote,vitrage > $J/pf_modules.txt 2>&1 || { d "ECHEC modules"; exit 1; }; d modules
bl "$W/outils/faces_vues.py" "$P/modules" "$P/vues_neuf.npz" fils=6 repart="$P/vues.npz" > $J/pf_vues.txt 2>&1; [ -s "$P/vues_neuf.npz" ] || { d "ECHEC vues"; exit 1; }; mv -f "$P/vues_neuf.npz" "$P/vues.npz"; d vues; grep "repart" $J/pf_vues.txt | cut -c1-400
bl "$SF/construire_fus.py" "$P" pieces="$P/modules" vues="$P/vues.npz" > $J/pf_construit.txt 2>&1 || { d "ECHEC construction"; exit 1; }; d construction; tail -2 $J/pf_construit.txt | cut -c1-300
bl "$W/raccords/outils/planches_changees.py" "$W/raccords/avant_porte_2135/fus1.blend" "$P/fus1.blend" 2>&1 | grep PLANCHE | cut -c1-500; d fini
