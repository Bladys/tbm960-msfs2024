cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"; I="$R/escalier_coffre/juge/img"
C=("contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre")
C2=("contexte2=$J/TBM960_MOTEUR.blend" "avec2=CAPOT,VIS_CAPOT,CLOISON")
run() { bl "$R/outils/regarde.py" "$F" "$@" "${C[@]}" passes=32 2>&1 | grep -E "^image|Error|Traceback"; }
run "$I/x.png" photos=ho_escalier,dh_escalier,ho_cabine
bl "$R/escalier_coffre/outils/regarde2.py" "$F" "$I/x.png" photos=ho_soute "${C[@]}" "${C2[@]}" passes=32 | grep -E "^image|Error|Traceback"
run "$I/e1_face.png" etat=cabine:1 focale=30 centre=30,-16,-209 dir=1,.7,.05 large=52 "vue2=$I/e2_avant.png;28,-18,-208;.7,.45,.75;52" "vue3=$I/e3_arriere.png;28,-18,-210;.7,.45,-.75;52" "vue4=$I/e4_bas.png;30,-24,-208;.8,-.4,.45;46" "vue5=$I/e5_haut.png;24,-14,-208;.55,1,.15;40"
run "$I/e6_demi.png" etat=cabine:.5 focale=30 centre=28,-6,-209 dir=1,.35,.45 large=60
run "$I/e7_ferme_int.png" etat=cabine:0 expo=.5 "lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14" focale=22 centre=18,-4,-209 dir=-1,.6,-.45 large=40 "vue2=$I/e8_ferme_int_30.png;19,0,-204;-1,.5,.5;20"
