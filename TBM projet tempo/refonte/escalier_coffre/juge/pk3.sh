cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"
bl "$R/escalier_coffre/juge/pick.py" "$F" x.png etat=pilote:1 "contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre" "vues=22,-3,-121|.5,.85,.2|14|30|950,700;700,760;1150,750;940,600" 2>&1 | grep -E "PICK|Error|Trace"
bl "$R/escalier_coffre/juge/pick.py" "$F" x.png etat=soute:1 "contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre" "vues=20,8,-82|1,-.25,-.15|22|30|1140,455;1165,500;1225,455;995,490;620,495;1010,505" 2>&1 | grep -E "PICK|Error|Trace"
