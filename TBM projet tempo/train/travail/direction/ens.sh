#!/bin/bash
# ens.sh : reunit mon module et les .blend courants des voisins dans ens.blend
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; T="$W/train/travail"; B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
timeout 580 "$B52" $O --python "$W/train/src/joindre.py" -- "$T/direction/${1:-ens.blend}" "${2:-$T/direction/direction.blend}" "$T/corps/corps.blend" "$T/bas/bas.blend" "$T/verin/verin.blend" "$T/roue/roue.blend" "$T/phare/phare.blend" "$T/soute/soute.blend" "$T/trappes/trappes.blend" < /dev/null 2>&1 | grep -E "objets|enregistre|Error"
