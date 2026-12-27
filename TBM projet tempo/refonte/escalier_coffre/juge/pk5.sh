cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"
bl "$R/escalier_coffre/juge/pick.py" "$F" x.png etat=pilote:1 "contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre" "vues=21,-28,-121|.9,.45,-.35|14|50|560,192;870,237;360,60;850,230;700,500;120,850" 2>&1 | grep -E "PICK|Error|Trace"
