#!/bin/bash
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
timeout 300 "$B52" $O --python "$W/train/travail/direction/contact.py" -- "$@" < /dev/null 2>&1 | grep -v "^Blender\|^$\|Color\|Read blend\|quit"
