# rendu par la camera de la photo dans mes cadrages : bash rend_photo.sh <blend> <face,support,large> [options]
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=phare
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
N=$1; C=$2; shift 2
timeout 580 "$B52" $O --python "$W/train/travail/$M/outils/voir_phare.py" -- "$W/train/travail/$M/$N.blend" "$W/train/travail/$M/vues" photos=$C "$@" < /dev/null 2>&1 | grep "RENDU\|Error\|error\|Traceback" | tail -20
