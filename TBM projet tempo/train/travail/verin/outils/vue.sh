# une vue libre de mon blend, convertie en jpg : bash vue.sh <nom> <centre> <dir> <large> [autres options de voir_train]
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=verin; B="${BLEND:-$W/train/travail/$M/$M.blend}"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
n=$1; c=$2; d=$3; l=$4; shift 4
"$B52" $O --python "$W/train/src/voir_train.py" -- "$B" "$W/train/travail/$M/vues" centre=$c dir=$d large=$l nom=$n "$@" < /dev/null 2>&1 | grep -i "error\|Traceback"
"$SP/venv/Scripts/python.exe" -c "
from PIL import Image; import sys
Image.open('$W/train/travail/$M/vues/$n.png').convert('RGB').save('$W/train/travail/$M/vues/$n.jpg',quality=90)"
