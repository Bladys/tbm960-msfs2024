# bash camsod.sh <blend> [suffixe] : rendus de la porte dans les cameras ho et dh ramenees dans le repere ferme
O_="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/outils"; G="PORTE_PILOTE,PP_LEVIER_EXT,PP_LEVIER_INT,PP_BOUTON,PP_PENE_AR,PP_PENE_HAUT,PP_PENE_AV,PP_PENE_BAS,VITRE_PILOTE"
bash r.sh ${1:-pt} "cam:$O_/cho.npz|vho$2|pilote:.14|$G|" "cam:$O_/cdh.npz|vdh$2|pilote:.14|$G|"
