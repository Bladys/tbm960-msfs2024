#!/bin/bash
# vue.sh fichier options... : une vue libre
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
F=$1; shift
"$B52" $O --python "$W/fuselage/src/voir_fus.py" -- "$W/fuselage/travail/cabine/$F.blend" "$W/fuselage/travail/cabine/vues" "$@" < /dev/null 2>&1 | grep -i -E "error|Traceback|ecrit|\.png|line " | tail -8
