#!/bin/bash
# relance b.sh tant que la file est pleine (jusqu'a 6 fois)
for k in 1 2 3 4 5 6; do
  bash "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/b.sh" "$@" ; r=$?
  [ $r = 9 ] || exit $r
done
