# bash f.sh <nom> <pieces> <vues> [options...]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
D="$R/porte_cabine/reprise"; n=$1; p=$2; v=$3; shift 3; LIMITE=2400 bl "$D/forme.py" "$D/img/$n" pieces=$p vues=$v base="$R/porte_cabine/juge/essai/fus1.blend" "$@" 2>&1 | grep -E "piece |lu en|rendu|Error|Traceback|line |assert|note|processeur" | cut -c1-300
