cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"
bl "$R/escalier_coffre/juge/verif.py" "$F" x.png "contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre" 2>&1 | grep -E "COMPTE|CROISE|Error|Trace|line " > "$R/escalier_coffre/juge/verif.txt"
