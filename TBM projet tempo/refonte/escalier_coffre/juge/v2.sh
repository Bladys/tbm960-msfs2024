cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"; I="$R/escalier_coffre/juge/img"
C=("contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre")
C2=("contexte2=$J/TBM960_MOTEUR.blend" "avec2=CAPOT,VIS_CAPOT,CLOISON")
run() { bl "$R/outils/regarde.py" "$F" "$@" "${C[@]}" passes=40 2>&1 | grep -E "^image|Error|Traceback"; }
run "$I/g1_seuil.png" etat=cabine:1 focale=30 centre=22,-12,-203 dir=.65,.75,-.1 large=15 "vue2=$I/g2_haut_ar.png;22,-12,-214;.6,.7,.25;14" "vue3=$I/g3_limon_av.png;34,-26,-201;.45,.2,.9;15" "vue4=$I/g4_bas_marche.png;40,-38,-206;.55,.65,.5;16" "vue5=$I/g5_rampe_pied.png;24,-10,-197;.7,.35,.65;13"
run "$I/g6_rampe_haut.png" etat=cabine:1 focale=30 centre=23,7,-197 dir=.75,.2,.65 large=13 "vue2=$I/g7_dessous.png;36,-34,-209;.5,-.8,.35;20" "vue3=$I/g8_cote_ar.png;34,-28,-216;.25,.2,-1;30"
run "$I/s05.png" etat=cabine:.25 focale=30 centre=28,-10,-209 dir=1,.3,.2 large=55
run "$I/s50.png" etat=cabine:.5 focale=30 centre=28,-10,-209 dir=.25,.15,1 large=55
run "$I/s75.png" etat=cabine:.75 focale=30 centre=28,-14,-209 dir=.2,.15,1 large=55
run "$I/s00.png" etat=cabine:0 focale=30 centre=22,0,-209 dir=1,.25,.35 large=44
