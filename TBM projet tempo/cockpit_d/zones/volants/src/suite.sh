#!/bin/bash
# lance une suite d'etapes de tout.py par le tour de role. suite.sh <duree s> <journal> etape...
D="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d"; cd "$D/zones/volants"; T=$1; J=$2; shift 2
DUREE=$T bash "$D/outils/tour.sh" "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python src/tout.py -- "$@" < /dev/null > "travail/$J.log" 2>&1; echo "fin $?" >> "travail/$J.log"; tail -1 "travail/$J.log"
