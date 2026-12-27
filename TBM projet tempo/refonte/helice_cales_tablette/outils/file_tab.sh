# tablette : forme (niveau 0), cuisson, peinture, puis les sept vues. usage : bash file_tab.sh <prefixe> [etapes : fup] [taille : 4096]
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; H="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; V="$H/essais/vues"
[ "${2:-fup}" = non ] || LIMITE=2400 ECH=${ECH:-48} bash refonte/tablette/tablette.sh "$H/essais/tablette" ${3:-4096} ${2:-fup} > "$RP/essais/tablette/chaine_$1.log" 2>&1
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/helice_cales_tablette/outils/blj.sh; VU=$(tr -d '\r\n' < "$RP/essais/tablette/vues.txt")
LIMITE=900 blj "$RP/essais/vues/tab_$1.log" "$H/helice_cales_tablette/outils/vues_modele.py" "$V" "$1_" "modeles=$H/essais/tablette/model/TBM960_TABLETTE_LOD0.gltf@$H/essais/tablette/texture" "vues=$VU" temps=TAB_CORPS:3.3333,TAB_GRIFFES:3.3333 passes=48 taille=1300x930 sdir=-.5,1.0,-.9 soleil=2.2 ciel=1.0 cache=TAB_LOGEMENT
tail -3 "$RP/essais/tablette/chaine_$1.log" | cut -c1-250; tail -2 "$RP/essais/vues/tab_$1.log"
