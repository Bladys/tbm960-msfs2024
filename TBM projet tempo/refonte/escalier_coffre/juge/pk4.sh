cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"
bl "$R/escalier_coffre/juge/pick.py" "$F" x.png etat=pilote:1 "contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre" "vues=24,-12,-121|.8,.2,-.6|40|30|600,700;560,680;660,740;690,690;640,670" 2>&1 | grep -E "PICK|Error|Trace"
