#!/bin/bash
# usage: r.sh nom centre dir large [autres...]
SPP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; TT="$SPP/avion/revue3/travail_ouvrants"
n=$1; c=$2; d=$3; l=$4; shift 4
bash "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/b.sh" 200 --python "$SPP/avion/src/rendre_avion.py" -- "$SPP/avion/revue3/projet" "$TT" - 1600 48 centre=$c dir=$d large=$l nom=$n "$@" > "$TT/log_$n.txt" 2>&1
grep -E "RENDU|QUOI|Error|PLEINE|DEPASSE" "$TT/log_$n.txt"
