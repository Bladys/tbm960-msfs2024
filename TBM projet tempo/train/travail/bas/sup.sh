#!/bin/bash
# sup.sh <vue> [mode] [cadre] : photo | contour | rendu
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
"$SP/venv/Scripts/python.exe" "$W/train/travail/bas/superpose_bas.py" "$W/train/travail/bas/vues" "$1" "$W/train/travail/bas/vues/s_$1${4}.jpg" ${2:-trois} $3
