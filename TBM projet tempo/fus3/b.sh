#!/bin/bash
# Lance Blender sans fenetre. Les outils du fuselage (construire_fus, voir_fus, controle_fus, collisions_fus, rendre_fus...) attendent eux-memes leur tour ; un script a toi doit commencer par : import sys; sys.path.insert(0, "<ton src>"); import file_attente
# usage : bash b.sh <secondes maxi> --python <script.py> -- <arguments>       (parametre timeout de l'outil Bash : (secondes + 60) x 1000, 600000 au plus)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null 2>&1
T=$1; shift; timeout "$T" "$B52" $O "$@" < /dev/null; r=$?; [ $r = 124 ] && echo "TEMPS DEPASSE"; exit $r
