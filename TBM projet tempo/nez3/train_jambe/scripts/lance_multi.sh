#!/bin/bash
# lance_multi.sh <blend> <dossier> <journal> : gros plans du lot, en un seul lancement
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null 2>&1
V="$W/nez3/train_jambe"
bash "$SP/nez3/b.sh" 420 --python "$V/scripts/multi.py" -- "$1" "$2" taille=1172 ech=40 "V=roue_g|4.6,-1.0,.29|1,.08,.18|11;essieu_g|4.9,0,.29|1,.30,.40|3.2;essieu_axe|4.9,0,.29|1,0,0|2.4;raccord_g|.4,14.4,0|1,-.06,.12|7;raccord_ar|1.6,14.7,-1.2|.75,-.22,-1|5.5;raccord_d|-.4,14.4,0|-1,-.06,.12|7;dessous|0,14.4,0|.25,-1,.10|5.2|BAS_COMPAS,ROUE,BAS_FOURCHE,BAS_ESSIEU,BAS_MASTIC_TETE,BAS_BOULON,BAS_TRESSE;raccord_ar2|1.2,14.5,-1.6|.35,-.05,-1|5;galet|2.0,14.32,-4.93|.9,-.25,.45|3;galet_d|2.0,14.32,-4.93|.25,-1,.35|3;axes|0,13.45,2.15|1,.10,.25|3.6;axe_genou|0,11.55,7.16|1,.10,.25|3.6;plaque|0,7.9,0|.10,-1,.30|4|ROUE;plaque2|0,7.9,.4|.35,-.55,1|4.5|ROUE;phare_bas|1.95,17.9,4.95|.05,-.10,1|2.8;phare|1.82,19.23,4.62|.05,-.22,1|6;fente|1.9,16.8,4.4|.10,-.75,1|3.2;collier_h|.9,12.6,4.6|.8,.25,.9|4;collier_b|-.9,10.4,4.6|-.8,-.35,.9|4" $4 > "$3" 2>&1
echo code $?; grep -a "Error\|Traceback" "$3" | head
