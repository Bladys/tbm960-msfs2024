# py.sh script.py fichier.blend [arguments] : lance un script d'etude dans Blender
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; S=$1; N=$2; shift 2
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
timeout 570 "$B52" $O --python "$W/fuselage/travail/vitrage/$S" -- "$W/fuselage/travail/vitrage/$N" "$@" < /dev/null 2>&1 | grep -v "^Blender\|^$\|Read\|quit" | cut -c1-600
