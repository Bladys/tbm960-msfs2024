#!/bin/bash
# tache.sh : ce que fait la coque quand vient son tour (lu au moment du depart)
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail" || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
while read -r l; do [ -z "$l" ] && continue; echo "== $l $(date +%H:%M:%S)" >> tache.log; "$B" -b --factory-startup -t 4 --python $l < /dev/null >> tache.log 2>&1; done < tache.txt
echo "== fini $(date +%H:%M:%S)" >> tache.log
