cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"; I="$R/escalier_coffre/juge/img"
C=("contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre")
run() { bl "$R/outils/regarde.py" "$F" "$@" "${C[@]}" passes=40 2>&1 | grep -E "^image|Error|Traceback"; }
L="lampes=21.6,6.4,-84.6,2.2,2.5"
run "$I/k1_1m.png" etat=soute:1 focale=30 centre=22,-2,-84 dir=1,.35,.28 large=47 "vue2=$I/k2_1m_av.png;22,-2,-84;1,.25,-.6;47" "vue3=$I/k3_1m_ar.png;22,-2,-84;1,.25,.75;47"
run "$I/k4_dedans.png" etat=soute:1 "$L" focale=24 centre=8,-1,-84 dir=1,.18,0 large=30 "vue2=$I/k5_coin_bas_av.png;16,-9,-77;.8,.55,-.55;16" "vue3=$I/k6_coin_bas_ar.png;16,-9,-90;.8,.55,.55;16"
run "$I/k7_sous_tablette.png" etat=soute:1 "$L" focale=24 centre=6,7,-83 dir=1,-.55,.12 large=24 "vue2=$I/k8_haut_ar.png;14,7,-89;.8,-.2,.6;14" "vue3=$I/k9_calc.png;-16,0,-83;1,.15,.1;18"
run "$I/k10_porte_bas.png" etat=soute:1 "$L" focale=30 centre=38,4,-84 dir=-.35,-1,.15 large=30 "vue2=$I/k11_charniere.png;25,8,-88;.9,-.3,.35;10" "vue3=$I/k12_seuil.png;24,-13,-84;.7,.7,.15;16"
run "$I/k13_demi.png" etat=soute:.5 focale=30 centre=26,0,-84 dir=.75,.2,.65 large=44
run "$I/k14_tiers.png" etat=soute:.15 focale=30 centre=26,-4,-84 dir=.9,.1,.45 large=36
