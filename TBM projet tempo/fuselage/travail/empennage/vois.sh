# vois.sh <options de voir_fus> : rend dans vues/ depuis empennage.blend (ou $BL)
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=empennage
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
"$B52" $O --python "$W/fuselage/src/voir_fus.py" -- "$W/fuselage/travail/$M/${BL:-$M.blend}" "$W/fuselage/travail/$M/vues" "$@" < /dev/null 2>&1 | grep -i "rendu\|erreur\|error\|line\|Trace"
