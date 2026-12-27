SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=trappes; PY="$SP/venv/Scripts/python.exe"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
T="$W/train/travail/$M"
construis() { timeout 580 "$B52" $O --python "$W/train/src/construire_train.py" -- "$T" brut modules=${1:-$M} nom=${2:-$M.blend} < /dev/null 2>&1 | grep -v "^Blender\|^$\|Warn\|Info:" ; }
controle() { "$B52" $O --python "$W/train/src/controle_train.py" -- "$T/${1:-$M.blend}" $M < /dev/null 2>&1 | grep -v "^Blender\|^$\|Warn\|Info:"; }
voir() { "$B52" $O --python "$W/train/src/voir_train.py" -- "$T/$M.blend" "$T/vues" "$@" < /dev/null 2>&1 | grep -i "RENDU\|error\|Traceback\|indispon"; }
voirv() { local f="$1"; shift; "$B52" $O --python "$W/train/src/voir_train.py" -- "$T/$f" "$T/vues" "$@" < /dev/null 2>&1 | grep -i "RENDU\|error\|Traceback\|indispon"; }
heurts() { local f="$1"; shift; "$B52" $O --python "$W/train/src/collisions_train.py" -- "$T/$f" module=$M "$@" < /dev/null 2>&1 | grep -v "^Blender\|^$\|Warn\|Info:\|Read blend"; }
