# bash cams.sh <blend> [suffixe] : rendus du module ferme dans les trois cameras calees
O_="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/outils"; G="PORTE_PILOTE,PP_LEVIER_EXT,PP_LEVIER_INT,PP_BOUTON,PP_PENE_AR,PP_PENE_HAUT,PP_PENE_AV,PP_PENE_BAS,VITRE_PILOTE"
bash r.sh ${1:-porte_pilote} "cam:$O_/c980.npz|v980$2|pilote:.14|$G|" "cam:$O_/c330.npz|v330$2|pilote:.14|$G|" "cam:$O_/chls.npz|vhls$2||$G|"
