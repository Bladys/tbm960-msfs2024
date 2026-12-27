cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
export LIMITE=2400
O="$R/empennage_equipements/juge"; B="$R/essais/juge_empennage_equipements/projet/TBM960_FUSELAGE.blend"
v() { echo "vue=$O/$1.png;$2;$3;$4;$5"; }
bl "$O/zebre.py" "$B" "$(v z1_derive_g 0,62,-355 1,.1,-.2 95 Z)" "$(v z2_plan_dessus 45,25,-375 .1,1,-.15 95 X)" "$(v z3_cone_emplanture 5,18,-375 1,.55,-.4 50 Y)" "$(v z4_haut_derive 0,92,-380 1,.15,-.1 42 Z)" "$(v z5_bord_attaque_plan 30,27,-356 .3,.35,1 55 Y)" "$(v z6_saumon_plan_d -92,29,-368 -.4,.5,1 18 Y)"
bl "$R/outils/regarde.py" "$B" "$O/e1_dir35_prof30.png" centre=0,40,-365 dir=.8,.25,-.6 large=130 taille=2048x1366 passes=24 etat=direction:35,tab_dir:13.5,profondeur:30,tab_prof:-15 "contexte=$J/TBM960_FUSELAGE.blend" remplace=empennage,equipements \
  "vue2=$O/e2_dir26_prof10.png;0,40,-365;-.8,.25,-.6;130" "vue3=$O/e3_bielles_dessous.png;42,22,-389;.5,-.8,-.6;22" "vue4=$O/e4_charniere_bas.png;0,30,-366;1,.35,-.5;26"
bl "$R/outils/regarde.py" "$B" "$O/e5_dir_neg_prof_neg.png" centre=0,45,-368 dir=-.7,.3,-.65 large=110 taille=2048x1366 passes=24 etat=direction:-26,tab_dir:-9.5,profondeur:-10,tab_prof:20 "contexte=$J/TBM960_FUSELAGE.blend" remplace=empennage,equipements \
  "vue2=$O/g20b_cone_joint_dessus.png;0,22,-366;-.5,1,-.3;26" "vue3=$O/g27_fuselage_ar_d.png;0,10,-320;-1,.25,-.1;120"
