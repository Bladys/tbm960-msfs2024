#!/bin/bash
# chaine_2612.sh : apres remet.py ; repeint les ilots changes, refait leurs ombres, compose les cartes, textes, mouvements (sans Blender). Ensuite : bl monte.py
. "/h/TBM 980/TBM 960/TBM projet tempo/refonte/env.sh"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"; cd "/h/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src" || exit 1
"$PY" -X utf8 peinture.py retouche && "$PY" -X utf8 occlusion.py ${G:-5 6 8 11 13} && "$PY" -X utf8 occlusion.py reunit && "$PY" -X utf8 compose.py && "$PY" -X utf8 textes.py && "$PY" -X utf8 mouvements.py; echo "fin $? $(date +%H:%M:%S)"
