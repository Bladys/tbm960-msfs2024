#!/bin/bash
# relance le lanceur tant que la file est pleine : file.sh <secondes> <journal> --python ... -- ...
S=$1; J=$2; shift 2
for i in $(seq 1 12); do bash "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/b.sh" $S "$@" > "$J" 2>&1; r=$?; grep -q "FILE PLEINE" "$J" || break; done
date >> "$J"; exit $r
