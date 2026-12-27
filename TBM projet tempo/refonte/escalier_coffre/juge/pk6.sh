cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/issue/projet/TBM960_FUSELAGE.blend"
bl "$R/escalier_coffre/juge/pick.py" "$F" x.png etat=issue:0 "contexte=$J/TBM960_FUSELAGE.blend" "remplace=vitrage" cache=VITRE_HUBLOT_R2,VITRE_HUBLOT_JOINT_R2 "vues=-22,17,-182.5|1,.15,.05|47|30|717,183;717,188;718,185;716,190" 2>&1 | grep -E "PICK|Error|Trace"
