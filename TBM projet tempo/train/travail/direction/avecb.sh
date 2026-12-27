#!/bin/bash
# avecb.sh <KMOD> <sortie sans extension> : construit mon module avec des cotes K changees en memoire
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8 KMOD="$1"; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
timeout 580 "$B52" $O --python "$W/train/travail/direction/avec_k.py" -- construire_train.py "$W/train/travail/direction" brut modules=direction nom=$2.blend < /dev/null 2>&1 | grep -E "change|^module|Error|error|Traceback|chape"
