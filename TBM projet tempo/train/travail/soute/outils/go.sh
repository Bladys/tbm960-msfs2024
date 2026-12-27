# go.sh construit | controle | voir <arguments de voir_train> : raccourcis du module soute
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=soute
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
F='^Info|^Blender|Read blend|DeprecationWarning|m.use_nodes|^$'
case "$1" in
 construit) timeout 580 "$B52" $O --python "$W/train/src/construire_train.py" -- "$W/train/travail/$M" brut modules=$M nom=$M.blend < /dev/null 2>&1 | grep -Ev "$F";;
 controle) "$B52" $O --python "$W/train/src/controle_train.py" -- "$W/train/travail/$M/$M.blend" $M < /dev/null 2>&1 | grep -Ev "$F";;
 voir) shift; f=$1; shift; "$B52" $O --python "$W/train/src/voir_train.py" -- "$W/train/travail/$M/$f" "$W/train/travail/$M/vues" "$@" < /dev/null 2>&1 | grep -Ev "$F|Saved|^Fra|Time:";;
 script) shift; s=$1; shift; "$B52" $O --python "$W/train/travail/$M/outils/$s" -- "$@" < /dev/null 2>&1 | grep -Ev "$F|Saved|^Fra|Time:";;
 joint) shift; s=$1; shift; L=(); for f in "$@"; do L+=("$W/train/travail/$f"); done; "$B52" $O --python "$W/train/src/joindre.py" -- "$W/train/travail/$M/$s" "${L[@]}" < /dev/null 2>&1 | grep -E "objets|enregistre|Error|error";;
 choc) shift; f=$1; shift; "$B52" $O --python "$W/train/src/collisions_train.py" -- "$W/train/travail/$M/$f" module=$M "$@" < /dev/null 2>&1 | grep -Ev "$F";;
 *) echo inconnu;;
esac
