#!/bin/bash
# go.sh <modules> <nom.blend> : dessine, construit, controle le module bas
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; PY="$SP/venv/Scripts/python.exe"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
MODS=${1:-bas}; NOM=${2:-bas.blend}
"$PY" -X utf8 "$W/train/src/dessiner_train.py" "$W/train/travail/bas" | tail -2
timeout 580 "$B52" $O --python "$W/train/src/construire_train.py" -- "$W/train/travail/bas" brut modules=$MODS nom=$NOM < /dev/null 2>&1 | grep -v -E "^(Blender 5|Color management|Read prefs|$)" | tail -60
"$B52" $O --python "$W/train/src/controle_train.py" -- "$W/train/travail/bas/$NOM" bas < /dev/null 2>&1 | grep -E "DEFAUT|module|RESULTAT|Error|Traceback"
