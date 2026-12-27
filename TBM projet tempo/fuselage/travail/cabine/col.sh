#!/bin/bash
# col.sh fichier options... : collisions entre groupes
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8
F=$1; shift
"$B52" --background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7 --python "$W/fuselage/src/collisions_fus.py" -- "$W/fuselage/travail/cabine/$F.blend" "$@" < /dev/null 2>&1 | grep -E "CONTACT|RESULTAT|Error|Traceback"
