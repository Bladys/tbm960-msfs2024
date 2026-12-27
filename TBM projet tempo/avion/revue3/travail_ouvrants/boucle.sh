#!/bin/bash
# relance tant que la file est pleine : boucle.sh <journal> <script> <liste>
TT="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_ouvrants"
for i in 1 2 3 4; do bash "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/b.sh" 420 --python "$TT/$2" -- $3 > "$TT/$1" 2>&1; grep -q "FILE PLEINE" "$TT/$1" || break; done
