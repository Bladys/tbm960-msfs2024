#!/bin/bash
# construit direction.blend et le controle ; tour.sh [sans]  : "sans" = sans controle
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=direction; B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
timeout 580 "$B52" $O --python "$W/train/src/construire_train.py" -- "$W/train/travail/$M" brut modules=$M nom=$M.blend < /dev/null 2>&1 | grep -E "^module|Error|error|Traceback|line|chape"
[ "$1" = sans ] || "$B52" $O --python "$W/train/src/controle_train.py" -- "$W/train/travail/$M/$M.blend" $M < /dev/null 2>&1 | grep -E "DEFAUT|RESULTAT|module|Error"
