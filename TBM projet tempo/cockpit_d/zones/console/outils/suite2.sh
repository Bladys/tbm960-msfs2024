#!/bin/bash
# forme haute, puis cuisson 4096, controles et deux images, dans une seule place de la file
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils"
"/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe" -X utf8 exporte.py 1 || exit 1
exec "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils/construit.py" -- cuit 4096 "$@" < /dev/null
