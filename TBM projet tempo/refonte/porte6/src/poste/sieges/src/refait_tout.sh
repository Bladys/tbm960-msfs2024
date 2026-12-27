#!/bin/bash
# refait_tout.sh : mailles -> rangement -> cartes -> Blender -> neuf.npz (environ 4 min). N'ecrit que dans src/poste/sieges.
T="/h/TBM 980/TBM 960/TBM projet tempo"; Tq="H:/TBM 980/TBM 960/TBM projet tempo"; . "$T/refonte/env.sh"; B="$T/refonte/porte6/src/poste/sieges"; PY="$T/venv/Scripts/python.exe"; cd "$B/src" || exit 1
"$PY" -X utf8 export_np.py > ../travail/export.log 2>&1 && "$PY" -X utf8 remet.py > ../travail/remet.log 2>&1 && bash chaine_2612.sh > ../travail/chaine.log 2>&1 || { echo ECHEC; exit 1; }
LIMITE=500 bl "$Tq/refonte/porte6/src/poste/sieges/src/monte.py" controle sortie final > ../travail/monte.log 2>&1; grep -E "enregistre|CONTROLE|Error" ../travail/monte.log | cut -c1-700
LIMITE=200 bl "$Tq/refonte/porte6/src/poste/outils/lit.py" "$Tq/refonte/porte6/src/poste/sieges/sortie/sieges_bas.blend" "$Tq/refonte/porte6/src/poste/sieges/neuf.npz" | tail -2
