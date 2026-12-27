cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"; I="$R/escalier_coffre/juge/img"
FI="$R/essais/issue/projet/TBM960_FUSELAGE.blend"
C=("contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre")
C2=("contexte2=$J/TBM960_MOTEUR.blend" "avec2=CAPOT,VIS_CAPOT,CLOISON")
run() { bl "$R/outils/regarde.py" "$F" "$@" "${C[@]}" passes=40 2>&1 | grep -E "^image|Error|Traceback"; }
run2() { bl "$R/escalier_coffre/outils/regarde2.py" "$F" "$@" "${C[@]}" "${C2[@]}" passes=40 2>&1 | grep -E "^image|Error|Traceback"; }
run "$I/m1_1m.png" etat=pilote:1 focale=30 centre=26,-14,-121 dir=1,.6,.35 large=47 "vue2=$I/m2_av.png;24,-7,-121;.8,.45,.7;22" "vue3=$I/m3_ar.png;24,-7,-121;.8,.45,-.7;22" "vue4=$I/m4_bas.png;24,-9,-121;.8,-.5,.3;22" "vue5=$I/m5_haut.png;22,-3,-121;.5,.85,.2;14"
run "$I/m6_demi.png" etat=pilote:.5 focale=30 centre=28,-12,-121 dir=.5,.3,1 large=47
run2 "$I/p1_1m.png" etat=gpu:1 focale=30 sdir=1.6,.5,.35 centre=19,-22,-69 dir=1,.3,.25 large=30 "vue2=$I/p2_prise_30.png;18,-20,-70;1,.05,-.25;10" "vue3=$I/p3_av.png;18,-21,-70;.8,.15,.8;14" "vue4=$I/p4_bas.png;18,-22,-70;.8,-.55,.2;14"
run2 "$I/p5_demi.png" etat=gpu:.5 focale=30 sdir=1.6,.5,.35 cache=GPU_CABLE_PARC centre=19,-22,-69 dir=1,.2,.6 large=24
run2 "$I/p6_ferme.png" etat=gpu:0 focale=30 sdir=1.6,.5,.35 centre=19,-21,-69 dir=1,.15,.2 large=22
runi() { bl "$R/outils/regarde.py" "$FI" "$@" "contexte=$J/TBM960_FUSELAGE.blend" "remplace=vitrage" passes=40 2>&1 | grep -E "^image|Error|Traceback"; }
L="lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14"
runi "$I/i1_1m.png" etat=issue:0 expo=.5 "$L" focale=30 centre=-22,17,-182.5 dir=1,.15,.05 large=47 "vue2=$I/i2_30_bas.png;-21,9,-182.5;1,.25,.2;15" "vue3=$I/i3_30_haut.png;-19,27,-182.5;1,-.35,.3;15" "vue4=$I/i4_biais.png;-22,17,-182.5;.6,.1,.8;34"
runi "$I/i5_dehors.png" etat=issue:0 focale=30 centre=-24,18,-182.5 dir=-1,.15,.2 large=40
runi "$I/i6_demi.png" etat=issue:.5 focale=30 sdir=-1.2,1.6,.7 centre=-28,15,-182.5 dir=-1,.35,.55 large=55 "vue2=$I/i7_un.png;-28,15,-182.5;-.6,.3,1;55"
