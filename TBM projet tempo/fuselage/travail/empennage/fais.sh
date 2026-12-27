# fais.sh [modules] : construit, controle ; puis bords ouverts
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=empennage
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
MODS=${1:-$M}; NOM=${2:-$M.blend}
timeout 580 "$B52" $O --python "$W/fuselage/src/construire_fus.py" -- "$W/fuselage/travail/$M" brut modules=$MODS nom=$NOM $3 < /dev/null 2>&1 | grep -v "Deprecat\|use_nodes\|^Blender\|^$\|quit\|Saved" | tail -40
"$B52" $O --python "$W/fuselage/src/controle_fus.py" -- "$W/fuselage/travail/$M/$NOM" $M < /dev/null 2>&1 | grep "DEFAUT\|RESULTAT\|module\|Error\|error" | tail -40
"$B52" $O --python "$W/fuselage/travail/$M/bords.py" -- "$W/fuselage/travail/$M/$NOM" QUEUE < /dev/null 2>&1 | grep "ouverte\|multiple" | head -30
