#!/bin/bash
# enchaine.sh "options de construit.py" "options de cuit.py" : les deux dans une seule place du tour de role ; la cuisson n'a lieu que si le montage a reussi
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src"
bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/tour.sh" bash -c '"$0" -b --factory-startup -t 4 --python-exit-code 1 --python "$1/construit.py" -- $2 < /dev/null && "$0" -b --factory-startup -t 4 --python-exit-code 1 --python "$1/cuit.py" -- $3 < /dev/null' "$B" "$S" "$1" "$2" 2>&1 | grep --line-buffered -v "^Fra:\|^Read blend\|^$\|Saved: '\|^Time:"
