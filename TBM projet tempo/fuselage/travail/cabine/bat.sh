#!/bin/bash
# bat.sh [modules] [nom] : construit et controle
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
MO=${1:-cabine}; N=${2:-cabine}
timeout 580 "$B52" $O --python "$W/fuselage/src/construire_fus.py" -- "$W/fuselage/travail/cabine" brut modules=$MO nom=$N.blend < /dev/null 2>&1 | grep -v -E "^$|Blender 5|Blender quit|^Info" | tail -40
[ "$3" = "ctl" ] && "$B52" $O --python "$W/fuselage/src/controle_fus.py" -- "$W/fuselage/travail/cabine/$N.blend" cabine < /dev/null 2>&1 | grep -v -E "^$|Blender 5|Blender quit|^Info" | tail -45
