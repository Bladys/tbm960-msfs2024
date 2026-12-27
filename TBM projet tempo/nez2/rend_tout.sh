. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
cd "$SP/nez2"
timeout 1500 "$B52" $O --python "$W/nez2/src/rendre.py" -- "$W/nez2/projet" "$W/nez2/images" 09_ensemble,10_portes_ouvertes,11_cote_droit,12_prise_air,13_prise_air_detail,14_echappement,15_compartiment,16_moteur,17_moteur_droite,18_moteur_seul,19_reducteur,20_blanc_neutre,21_sortie_echappement 1920 128 < /dev/null > rendre_n.log 2>&1
echo NEZ $(date +%H:%M:%S)
timeout 1500 "$B52" $O --python "$W/nez2/src/rendre_train.py" -- "$W/nez2/projet" "$W/nez2/images" - 1920 160 < /dev/null > rendre_t.log 2>&1
echo TRAIN $(date +%H:%M:%S)
timeout 1500 "$B52" $O --python "$W/nez2/src/rendre_train.py" -- "$W/nez2/projet" "$W/nez2/images" n01,n02,n03,n04,n05,n06 1920 160 avec=TBM960_HELICE.blend@4/18,TBM960_MOTEUR.blend < /dev/null > rendre_tn.log 2>&1
echo TRAIN_NEZ $(date +%H:%M:%S)
