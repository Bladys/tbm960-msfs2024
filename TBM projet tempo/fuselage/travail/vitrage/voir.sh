# voir.sh fichier.blend cle=valeur...
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; N=$1; shift
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
"$B52" $O --python "$W/fuselage/travail/vitrage/voir_v.py" -- "$W/fuselage/travail/vitrage/$N" "$W/fuselage/travail/vitrage/vues" "$@" < /dev/null 2>&1 | grep "RENDU\|Error\|file d'att\|Traceback\|pose"
