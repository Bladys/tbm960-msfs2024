#!/bin/bash
# tour.sh [construire] [controler] [photos=a,b] [n2=a,b] [vue nom centre dir large [etat] [options]]
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=escalier; PY="$SP/venv/Scripts/python.exe"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
F="grep -v ^\$\|Deprecation\|use_nodes\|Saved\|Fra:\|Read.blend\|Blender.quit\|Blender.5.2\|^enregistre"
while [ $# -gt 0 ]; do case "$1" in
 construire) timeout 580 "$B52" $O --python "$W/fuselage/src/construire_fus.py" -- "$W/fuselage/travail/$M" brut modules=$M nom=$M.blend < /dev/null 2>&1 | $F | tail -25; shift;;
 controler) timeout 580 "$B52" $O --python "$W/fuselage/src/controle_fus.py" -- "$W/fuselage/travail/$M/$M.blend" $M < /dev/null 2>&1 | $F | tail -40; shift;;
 photos=*|n2=*) L="${1#*=}"; timeout 580 "$B52" $O --python "$W/fuselage/travail/$M/voir_n2.py" -- "$W/fuselage/travail/$M/$M.blend" "$W/fuselage/travail/$M/vues" photos=$L < /dev/null 2>&1 | grep "RENDU\|rror"; shift;;
 vue) shift; N=$1; C=$2; D=$3; G=$4; shift 4; X=""; while [ $# -gt 0 ] && [[ "$1" == *=* ]]; do X="$X $1"; shift; done
   timeout 580 "$B52" $O --python "$W/fuselage/src/voir_fus.py" -- "$W/fuselage/travail/$M/${BL:-$M.blend}" "$W/fuselage/travail/$M/vues" centre=$C dir=$D large=$G nom=$N $X < /dev/null 2>&1 | grep "RENDU\|rror";;
 *) echo "? $1"; shift;; esac; done
