# joint.sh <moteur.blend> <nom> : joint moteur + capot et les huit modules du train de voisins/
export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; T="$W/train/travail/capot"; B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
L=""; for m in corps bas roue phare trappes verin direction soute; do L="$L $T/voisins/$m.blend"; done
"$B52" $O --python "$W/train/src/joindre.py" -- "$T/sortie/$2.blend" "$1" $L < /dev/null 2>&1 | grep "enregistre\|Error"
