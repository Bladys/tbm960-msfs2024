cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"; I="$R/escalier_coffre/juge/img"
bl "$R/outils/regarde.py" "$F" "$I/h1_rampe.png" etat=cabine:1 expo=.7 "lampes=60,10,-190,20;60,-10,-210,15" focale=40 centre=22.5,-3,-197 dir=1,.15,.35 large=30 "vue2=$I/h2_rampe_30.png;22.5,3,-197;1,.3,.5;12" "contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre" passes=40 2>&1 | grep -E "^image|Error|Traceback"
