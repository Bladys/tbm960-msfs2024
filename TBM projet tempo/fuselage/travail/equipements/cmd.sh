# raccourcis : source cmd.sh
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=equipements; PY="$SP/venv/Scripts/python.exe"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
bati() { timeout 580 "$B52" $O --python "$W/fuselage/src/construire_fus.py" -- "$W/fuselage/travail/$M" brut modules="$1" nom="$2" < /dev/null 2>&1 | grep -v -E "^Blender|^$|Read blend|WARNING|register|Color management" ; }
verifie() { "$B52" $O --python "$W/fuselage/src/controle_fus.py" -- "$W/fuselage/travail/$M/$1" $M < /dev/null 2>&1 | grep -v -E "^Blender|^$" ; }
voir() { f="$1"; shift; "$B52" $O --python "$W/fuselage/src/voir_fus.py" -- "$W/fuselage/travail/$M/$f" "$W/fuselage/travail/$M/vues" "$@" < /dev/null 2>&1 | grep -v -E "^Blender|^$|Saved|Time" | tail -12; }
libres() { f="$1"; shift; "$B52" $O --python "$W/fuselage/travail/$M/vues.py" -- "$W/fuselage/travail/$M/$f" "$W/fuselage/travail/$M/vues" "$@" < /dev/null 2>&1 | grep -v -E "^Blender|^$|Saved|Time" | tail -12; }
