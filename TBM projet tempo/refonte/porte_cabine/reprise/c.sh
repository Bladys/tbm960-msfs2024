. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
LIMITE=2400 bl "$R/porte_cabine/reprise/croise.py" "$1" 2>&1 | grep -E "CROIS|Error|line"
