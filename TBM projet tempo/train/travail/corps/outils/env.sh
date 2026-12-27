SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=corps; PY="$SP/venv/Scripts/python.exe"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
D="$W/train/travail/corps"; OU="$D/outils"
construit() { timeout 580 "$B52" $O --python "$W/train/src/construire_train.py" -- "$D" brut modules=${1:-corps} nom=${2:-corps}.blend < /dev/null 2>&1 | grep -v -E "^(Blender|Color|Read|Info|$)" | tail -${3:-25}; }
voir() { local f=$1; shift; "$B52" $O --python "$W/train/src/voir_train.py" -- "$f" "$@" < /dev/null 2>&1 | grep -E "RENDU|Error|error|indispo" ; }
voirtr() { local f=$1; shift; "$B52" $O --python "$OU/voir_fonderie.py" -- "$f" "$@" < /dev/null 2>&1 | grep -E "RENDU|Error|error|indispo|Trace" ; }
controle() { "$B52" $O --python "$W/train/src/controle_train.py" -- "$D/${1:-corps}.blend" corps < /dev/null 2>&1 | grep -E "DEFAUT|module|RESULTAT|Error"; }
libre() { local f=$1; shift; "$B52" $O --python "$OU/libre.py" -- "$f" "$@" < /dev/null 2>&1 | grep -E "Error|error|indispo|Trace" ; }
mosaique() { "$PY" "$OU/mosaique.py" "$@"; }
dev() { timeout 580 "$B52" $O --python "$OU/construire_dev.py" -- "$D" brut modules=${1:-corps} nom=${2:-corps}.blend < /dev/null 2>&1 | grep -v -E "^(Blender|Color|Read|Info|$)|Deprec|use_nodes" | tail -${3:-25} | cut -c1-330; }
compte() { "$B52" $O --python "$OU/compte.py" -- "$D/${1:-corps}.blend" < /dev/null 2>&1 | grep COMPTE; }
libre2() { local f=$1; shift; "$B52" $O --python "$OU/libre2.py" -- "$f" "$@" < /dev/null 2>&1 | grep -E "Error|error|indispo|Trace" ; }
essai() { timeout 580 "$B52" $O --python "$OU/essai.py" -- "$D/$1.blend" "${@:2}" < /dev/null 2>&1 | grep -E "ESSAI|fonte|Error|error|Trace|File" ; }
cote() { local f=$1 s=$2; shift 2; "$PY" -X utf8 "$OU/cadre.py" ecrit "$D/vues/cadres.json" "$@" && "$B52" $O --python "$OU/voir_ph.py" -- "$f" "$D/vues" cadres="$D/vues/cadres.json" gris=1 ech=20 $OPT < /dev/null 2>&1 | grep -E "Error|error|indispo|Trace|File"; "$PY" -X utf8 "$OU/cadre.py" planche "$s" "$@"; }
