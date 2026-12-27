# [DEV=1] [PBCOR=1] [VERR=1] [COUT=1] [AXE=1] [PEAUFIN=1] bat.sh modules nom.blend [options] : construit un essai
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=vitrage
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
MODS=$1; NOM=$2; shift 2
timeout ${DUREE:-580} "$B52" $O --python "$W/fuselage/travail/vitrage/construire_corrige.py" -- "$W/fuselage/travail/$M" brut modules=$MODS nom=$NOM "$@" < /dev/null 2>&1 | grep -v "^Blender\|^$\|Read prefs\|quit" | tail -${LIG:-40}
