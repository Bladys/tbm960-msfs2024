cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"; I="$R/escalier_coffre/juge/img"
C=("contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre")
run() { bl "$R/outils/regarde.py" "$F" "$@" "${C[@]}" passes=40 2>&1 | grep -E "^image|Error|Traceback"; }
run "$I/k15_porte_eclairee.png" etat=soute:1 focale=24 "lampes=34,-6,-84,6,6" centre=34,9,-84 dir=-.45,-1,.05 large=30
run "$I/k16_elec_iso.png" etat=soute:1 seul=SOUTE_ELEC,SOUTE_TABLETTE,ETIQUETTE_COFFRE expo=1.2 focale=30 centre=8,8,-83 dir=1,.15,.35 large=34 "vue2=$I/k17_elec_dessous.png;8,9,-83;.6,-1,.2;34"
run "$I/k18_haut_porte.png" etat=soute:1 "lampes=21.6,6.4,-84.6,3,2.5" focale=30 centre=20,8,-82 dir=1,-.25,-.15 large=22
run "$I/k19_piq.png" etat=soute:1 "lampes=21.6,6.4,-84.6,2.2,2.5" focale=30 centre=12,7.8,-81 dir=.5,-1,.1 large=12
