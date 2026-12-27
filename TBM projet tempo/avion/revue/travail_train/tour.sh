#!/bin/bash
# relance b.sh tant que la file est pleine
for k in 1 2 3; do
  bash "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/b.sh" "$@" ; r=$?
  [ $r = 9 ] || exit $r
done
