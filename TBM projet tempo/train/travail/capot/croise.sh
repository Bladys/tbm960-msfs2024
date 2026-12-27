# croise.sh <blend dans sortie/ ou chemin> <json> [mode=..]
export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; T="$W/train/travail/capot"; B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
"$B52" $O --python "$T/croise.py" -- "$1" "$T/sortie/$2" $3 < /dev/null 2>&1 | grep "CROISE\|Error\|line"
