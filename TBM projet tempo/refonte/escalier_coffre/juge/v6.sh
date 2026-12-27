cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"; I="$R/escalier_coffre/juge/img"
C=("contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre")
run() { bl "$R/outils/regarde.py" "$F" "$@" "${C[@]}" passes=40 2>&1 | grep -E "^image|Error|Traceback"; }
run "$I/m7_face.png" etat=pilote:1 focale=50 centre=24,-17,-121.3 dir=1,.12,.06 large=30 "vue2=$I/m8_30_bras.png;23,-14,-121;1,.3,.55;13" "vue3=$I/m9_30_bas.png;21,-28,-121;.9,.45,-.35;14" "vue4=$I/m10_tiers.png;23,-17,-121;.7,.2,-.75;26"
