cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=1200
O="$R/empennage_equipements/juge"; B="$R/essais/juge_empennage_equipements/projet/TBM960_FUSELAGE.blend"; AU="$R/essais/empennage_equipements/projet/TBM960_FUSELAGE.blend"
bl "$SF/collisions_fus.py" "$B" etats=gouvernes > "$O/collisions.txt" 2>&1; echo FAIT_COLLISIONS
bl "$O/etiq.py" "$AU" > "$O/etiq_auteur.txt" 2>&1; echo FAIT_ETIQ
bl "$R/outils/regarde.py" "$AU" "$O/a1_statique_auteur.png" centre=-15,7.3,-312 dir=-1,.1,.1 large=12 taille=1600x1100 passes=16 "vue2=$O/a2_bout_prof_meche.png;95,31,-389;.45,.75,-.5;22" "vue3=$O/a3_meche_direction.png;-.4,101,-398;1,.25,-.3;20" "vue4=$O/a4_quille.png;7,-11,-300;1,-.15,0;44" "vue5=$O/a5_haut_derive_cote.png;0,92,-368;1,.1,.05;30"
echo FAIT_VUES
