# bash vues9.sh <blend> <dossier> <images>  : rend puis met cote a cote
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"; cd "$SP/compartiment"; mkdir -p "$2"
timeout 590 "$B52" $O --python "$W/compartiment/rendre9.py" -- "$1" "$W/compartiment/cams9.json" "$W/compartiment/$2" $3 48 "sans=${4:-PORTE_G,VIS_PORTE_G,TIRANT_G,TIGE_G,FERRURE_TIRANT_G,CHARNIERE_G}" k=1.2 < /dev/null 2>&1 | grep -i "error\|Traceback" | tail
for i in ${3//,/ }; do "$PY" cote.py $2 $i 900; done
