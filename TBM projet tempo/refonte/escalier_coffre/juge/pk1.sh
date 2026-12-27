cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"; I="$R/escalier_coffre/juge/img"
bl "$R/escalier_coffre/juge/pick.py" "$F" x.png etat=cabine:1 "contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre" "vues=22,-12,-203|.65,.75,-.1|15|30|800,441;1200,461;450,520;700,500/34,-28,-216|.25,.2,-1|30|30|657,745;483,520;750,610" 2>&1 | grep -E "PICK|Error|Trace"
