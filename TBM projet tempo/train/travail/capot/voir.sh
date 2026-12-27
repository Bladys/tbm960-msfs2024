# voir.sh <json> <prefixe> [vues] [avec le train : 1]
export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; T="$W/train/travail"; B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
F="$T/capot/sortie/${FICH:-moteur0.blend}"; if [ "$4" = 1 ]; then for m in ${MODS:-trappes corps bas roue phare}; do F="$F+$T/capot/voisins/$m.blend"; done; fi
"$B52" $O --python "$T/capot/voir_capot.py" -- "$F" "$T/capot/vues" "$T/capot/$1" "$2" $3 < /dev/null 2>&1 | grep "RENDU\|Error\|error\|Traceback\|line" | sed 's/.*vues.//' | tr '\n' ' '
