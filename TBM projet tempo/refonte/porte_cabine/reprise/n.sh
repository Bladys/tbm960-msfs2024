. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
cd "$R/porte_cabine/reprise"; LIMITE=2400 bl "$R/porte_cabine/reprise/num.py" "$@" 2>&1 | grep -v "^Blender\|^$\|note : lu" | tail -${Q:-60} | cut -c1-600
