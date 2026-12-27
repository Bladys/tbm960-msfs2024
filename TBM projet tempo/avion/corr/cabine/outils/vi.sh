# vi.sh <fichier.blend> <dossier> <options...>
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
timeout 280 "$B52" $O --python "$W/avion/corr/cabine/outils/voir_int.py" -- "$W/avion/corr/cabine/travail/$1" "$W/avion/corr/cabine/img/$2" "${@:3}" < /dev/null 2>&1 | grep -v "^Info\|Saved\|Read blend\|^Blender\|^$\|Fra:" | tail -12
