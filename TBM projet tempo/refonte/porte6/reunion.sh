#!/bin/bash
# montage de l'interieur : dessins, faces jamais vues, reunion, controle des pieces (dossier a part : refonte/porte6/montage)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; W="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; P="$W/porte6/montage/fus"; J="$W/porte6/montage/journaux"; mkdir -p "$J"; export LIMITE=2700 ATLAS=4096 PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
d() { echo "$1 $(date +%H:%M:%S)"; }
( "$PY" -X utf8 -B "$SF/dessiner_fus.py" "$P" > "$J/dessin.txt" 2>&1 && mkdir -p "$P/decors" && cp -p refonte/porte6/sortie/decors/pp_etiquette_prise.png "$P/decors/" && d dessin || d "ECHEC dessin" ) &
bl "$W/outils/faces_vues.py" "$P/modules" "$P/vues_neuf.npz" fils=8 repart="$P/vues_avant2.npz" > "$J/vues.txt" 2>&1; [ -s "$P/vues_neuf.npz" ] || { d "ECHEC vues"; tail -5 "$J/vues.txt"; exit 1; }; mv -f "$P/vues_neuf.npz" "$P/vues.npz"; d vues; tail -2 "$J/vues.txt" | cut -c1-300; wait
rm -f "$P/fus1.blend"; bl "$W/porte6/construire6.py" "$P" pieces="$P/modules" vues="$P/vues.npz" > "$J/construit.txt" 2>&1 || { d "ECHEC reunion"; tail -8 "$J/construit.txt"; exit 1; }; [ -s "$P/fus1.blend" ] || { d "ECHEC reunion"; grep -E "Error|decor hors" "$J/construit.txt" | tail -4; exit 1; }; d reunion; grep -E "^(atlas|triangles|decor sans|enregistre)|Error" "$J/construit.txt" | cut -c1-250
bl "$SF/controle_fus.py" "$P/fus1.blend" > "$J/controle.txt" 2>&1; d controle; tail -25 "$J/controle.txt" | cut -c1-250
bl "$W/raccords/outils/planches_changees.py" "$W/assemblage/fus/fus1.blend" "$P/fus1.blend" 2>&1 | grep PLANCHE | cut -c1-420; d fini
