# multi.sh fichier.blend liste.json
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
"$B52" $O --python "$W/fuselage/travail/vitrage/multi_t.py" -- "$W/fuselage/travail/vitrage/$1" "$W/fuselage/travail/vitrage/vues" "liste=$W/fuselage/travail/vitrage/$2" < /dev/null 2>&1 | grep "RENDU\|Error\|Traceback\|line "
