cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=2400
E=refonte/essais/peaux_vitrages; L=refonte/peaux_vitrages/travail/journaux; mkdir -p $L
i=0; until [ -n "$(find $E/projet/TBM960_FUSELAGE.blend -newer refonte/peaux_vitrages/PASSATION.md)" ]; do sleep 10; i=$((i+1)); [ $i -gt 700 ] && exit 1; done; sleep 5; echo "fini essai $(date +%H:%M)"
V="$R/peaux_vitrages/travail/vues_pv.py"; F="$R/essais/peaux_vitrages/projet/TBM960_FUSELAGE.blend"; I="$R/peaux_vitrages/images"
bl "$V" "$F" "$R/peaux_vitrages/travail/vues_fin1.json" "$I" prefixe=t2_ passes=24 > $L/t2_vues1.log 2>&1; echo "vues1 $(date +%H:%M)"
bl "$R/peaux_vitrages/travail/controle_bandes.py" "$R/essais/peaux_vitrages/fus1.blend" "voisins=$J/TBM960_FUSELAGE.blend" tout=1 > $L/bandes.log 2>&1; echo "bandes $(date +%H:%M)"
bl "$V" "$F" "$R/peaux_vitrages/travail/vues_fin2.json" "$I" prefixe=t2_ passes=24 > $L/t2_vues2.log 2>&1; echo "vues2 $(date +%H:%M)"
bl "$V" "$F" "$R/peaux_vitrages/travail/vues_jour.json" "$I" prefixe=t2_ passes=8 > $L/t2_jour.log 2>&1; echo "jour $(date +%H:%M)"
for m in peau vitrage karman immat; do bl "$SF/controle_fus.py" "$R/essais/peaux_vitrages/fus1.blend" $m > $L/cf_$m.log 2>&1; done; echo "controle $(date +%H:%M)"
bl "$SF/collisions_fus.py" "$R/essais/peaux_vitrages/fus1.blend" module=karman min=.04 etats=oxygene > $L/col.log 2>&1; echo "collisions $(date +%H:%M)"
