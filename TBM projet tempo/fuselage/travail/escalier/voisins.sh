#!/bin/bash
# reconstruit les voisins (lecture seule de leurs sources) dans voisins.blend ; un module qui ne se construit pas est laisse de cote et signale
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
for L in "peau,porte_cabine,porte_pilote,karman,cabine,equipements" "peau,porte_cabine,karman,cabine,equipements" "peau,porte_cabine,cabine,porte_pilote" "peau,porte_cabine,cabine" "peau,porte_cabine"; do
 "$B52" $O --python "$W/fuselage/src/construire_fus.py" -- "$W/fuselage/travail/escalier" brut modules=$L nom=voisins.blend < /dev/null > "$SP/fuselage/travail/escalier/vues/voisins.log" 2>&1; c=$?
 echo "$(date +%H:%M) $L : code $c"; grep "^module\|Error\|error\|assert" "$SP/fuselage/travail/escalier/vues/voisins.log" | tail -8 | cut -c1-240; [ $c = 0 ] && break
done
