# construit, controle ; usage : bash fais.sh [nom du blend]
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=verin; N="${1:-verin}"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
timeout 580 "$B52" $O --python "$W/train/src/construire_train.py" -- "$W/train/travail/$M" brut modules=$M nom=$N.blend < /dev/null 2>&1 | grep -v "fonte\|Deprec\|m.use_nodes\|^$\|Blender\|Info" | tail -14
"$B52" $O --python "$W/train/src/controle_train.py" -- "$W/train/travail/$M/$N.blend" $M < /dev/null 2>&1 | grep "DEFAUT\|RESULTAT"
