#!/bin/bash
# voir.sh <fichier.blend> cle=valeur ... : rendus par voir_bas.py dans vues/
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
F=$1; shift; "$B52" $O --python "$W/train/travail/bas/voir_bas.py" -- "$W/train/travail/bas/$F" "$W/train/travail/bas/vues" "$@" < /dev/null 2>&1 | grep -E "RENDU|Error|Traceback|line|indisponible"
