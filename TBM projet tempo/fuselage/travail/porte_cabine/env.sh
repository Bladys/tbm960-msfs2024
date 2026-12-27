SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=porte_cabine; PY="$SP/venv/Scripts/python.exe"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
construis() { timeout 580 "$B52" $O --python "$W/fuselage/src/construire_fus.py" -- "$W/fuselage/travail/$M" brut modules=${1:-$M} nom=${2:-$M}.blend < /dev/null 2>&1 | grep -v "^Info\|^Read\|^Blender\|^$"; }
controle() { "$B52" $O --python "$W/fuselage/src/controle_fus.py" -- "$W/fuselage/travail/$M/${1:-$M}.blend" $M < /dev/null 2>&1 | grep -v "^Info\|^Read\|^Blender\|^$"; }
voir() { b=$1; shift; "$B52" $O --python "$W/fuselage/src/voir_fus.py" -- "$W/fuselage/travail/$M/$b.blend" "$W/fuselage/travail/$M/vues" "$@" < /dev/null 2>&1 | grep -v "^Info\|^Read\|^Blender\|^$\|Fra:\|Saved"; }
collis() { b=$1; shift; "$B52" $O --python "$W/fuselage/src/collisions_fus.py" -- "$W/fuselage/travail/$M/$b.blend" module=$M min=.04 "$@" < /dev/null 2>&1 | grep -v "^Info\|^Read\|^Blender\|^$"; }
coupe() { b=$1; shift; "$B52" $O --python "$W/fuselage/travail/$M/coupe.py" -- "$W/fuselage/travail/$M/$b.blend" "$W/fuselage/travail/$M/coupe.npz" "$@" < /dev/null 2>&1 | grep "coupes\|Error\|error\|line"; }
dessine() { n=$1; shift; "$PY" "$W/fuselage/travail/$M/coupe_dessin.py" "$W/fuselage/travail/$M/coupe.npz" "$W/fuselage/travail/$M/vues/$n.png" "$@"; }
zoom() { b=$1; shift; (cd "$SP/fuselage/travail/$M" && "$PY" zoom_prep.py "$@") || return 1; "$B52" $O --python "$W/fuselage/travail/$M/zoom.py" -- "$W/fuselage/travail/$M/$b.blend" "$W/fuselage/travail/$M/cadres.json" $ZO < /dev/null 2>&1 | grep -i "rendu\|error\|line"; }
joint_() { (cd "$SP/fuselage/travail/$M" && for n in "$@"; do "$PY" zoom_joint.py $n ${MODE:-h} $CAL; done); }

interieur() { b=$1; shift; (cd "$SP/fuselage/travail/$M" && "$PY" -X utf8 intc.py "$@") || return 1; "$B52" $O --python "$W/fuselage/travail/$M/zoom.py" -- "$W/fuselage/travail/$M/$b.blend" "$W/fuselage/travail/$M/cadres.json" $ZO < /dev/null 2>&1 | grep -i "rendu\|error\|line"; }
