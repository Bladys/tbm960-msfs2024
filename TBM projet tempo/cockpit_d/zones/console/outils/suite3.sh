#!/bin/bash
# retouche des faces a plus de quatre cotes, controles, puis trois images de la forme basse, dans une seule place de la file
O="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils"; cd "$O"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$B" -b --factory-startup -t 4 --python-exit-code 1 --python retouche.py < /dev/null || exit 1
exec "$B" -b --factory-startup -t 4 --python construit.py -- images studio 48 "$@" < /dev/null
