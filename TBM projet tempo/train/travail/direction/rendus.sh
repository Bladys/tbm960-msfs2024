#!/bin/bash
# rendus.sh <fichier.blend> "<options voir_train>" ["<options>" ...]  : un appel par jeu d'options, l'un apres l'autre
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=direction; B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
f="$1"; shift
for a in "$@"; do "$B52" $O --python "$W/train/src/voir_train.py" -- "$f" "$W/train/travail/$M/vues" $a < /dev/null 2>&1 | grep -E "Error|error|Traceback|introuvable" ; done; ls -t "$W/train/travail/$M/vues" | head -$#
