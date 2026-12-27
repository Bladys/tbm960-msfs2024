#!/bin/bash
TT="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_ouvrants"
for i in 1 2 3; do bash "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/b.sh" 420 --python "$TT/contact_issue.py" -- "$TT/contact_issue.txt" seuls > "$TT/contact_issue.log" 2>&1; grep -q "FILE PLEINE" "$TT/contact_issue.log" || break; done
