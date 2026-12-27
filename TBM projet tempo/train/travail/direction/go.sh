#!/bin/bash
# banc d'essai : go.sh <sortie.npz> [noms]   (jamais read_factory_settings : --factory-startup suffit et ne touche pas au profil)
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8
timeout 580 "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" --background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7 --python "$W/train/travail/direction/essai.py" -- "$W/train/travail/direction/$1" $2 < /dev/null 2>&1 | grep -v -E "^Blender|^$|Color management|quit"
