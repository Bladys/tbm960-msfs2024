# un tour complet : construction, controle. usage : bash tour.sh [modules]
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=phare; PY="$SP/venv/Scripts/python.exe"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
L=${1:-phare}; N=${2:-phare}
timeout 580 "$B52" $O --python "$W/train/src/construire_train.py" -- "$W/train/travail/$M" brut modules=$L nom=$N.blend < /dev/null 2>&1 | grep -v "^Blender\|^Read\|^$\|Quit"
"$B52" $O --python "$W/train/src/controle_train.py" -- "$W/train/travail/$M/$N.blend" $M < /dev/null 2>&1 | grep -v "^Blender\|^Read\|^$\|Quit"
