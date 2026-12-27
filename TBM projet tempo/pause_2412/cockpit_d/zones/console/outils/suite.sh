#!/bin/bash
# attend la fin de la cuisson en cours, puis demande une place pour deux images de la forme basse texturee et le controle de livraison
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils"
for i in $(seq 1 360); do grep -q "fini en\|Error\|Traceback" ../brouillon/cuit4.log && break; sleep 5; done
grep -q "fini en" ../brouillon/cuit4.log || { echo "cuisson non terminee" > ../brouillon/im1.log; exit 1; }
bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/tour.sh" "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils/construit.py" -- images studio 48 oeil pommeau < /dev/null > ../brouillon/im1.log 2>&1
