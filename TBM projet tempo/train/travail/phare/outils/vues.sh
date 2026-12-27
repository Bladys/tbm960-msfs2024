# rendus : bash vues.sh <blend sans extension> <mode> ...
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=phare
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
N=$1; shift
timeout 580 "$B52" $O --python "$W/train/src/voir_train.py" -- "$W/train/travail/$M/$N.blend" "$W/train/travail/$M/vues" "$@" < /dev/null 2>&1 | grep -v "^Blender\|^Read\|^$\|Quit\|Saved\|Deprec\|use_nodes\|Read blend\|Fra:" | tail -20
