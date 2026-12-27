cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"; I="$R/escalier_coffre/juge/img"
FI="$R/essais/issue/projet/TBM960_FUSELAGE.blend"
C=("contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre")
C2=("contexte2=$J/TBM960_MOTEUR.blend" "avec2=CAPOT,VIS_CAPOT,CLOISON")
L="lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14"
bl "$R/outils/regarde.py" "$FI" "$I/i8_sans_cache.png" etat=issue:0 expo=.5 "$L" focale=30 centre=-19,26,-182.5 dir=1,-.05,.2 large=14 cache=ISSUE_CACHE,ETIQUETTE_ISSUE_TIRER_CACHE "vue2=$I/i9_joint.png;-19,14,-172.5;1,.1,.1;14" "vue3=$I/i10_ensemble_int.png;-20,19,-182.5;1,.12,0;50" "contexte=$J/TBM960_FUSELAGE.blend" "remplace=vitrage" passes=40 2>&1 | grep -E "^image|Error|Traceback"
# panneau depose : seules les pieces de l'issue (sans contexte)
bl "$R/outils/regarde.py" "$FI" "$I/i11_depose.png" etat=issue:0 expo=.9 "$L" focale=50 seul=ISSUE_,VITRE_HUBLOT_JOINT_R2,VITRE_HUBLOT_CADRE_R2,VITRE_HUBLOT_R2,ETIQUETTE_ISSUE cache=ISSUE_CADRE centre=-21,18,-182.5 dir=.7,.25,.65 large=34 "vue2=$I/i12_tranche_bas.png;-22,9,-180;.35,-.5,.8;14" "vue3=$I/i13_cadre.png;-20,19,-182.5;1,.1,.3;44" passes=40 2>&1 | grep -E "^image|Error|Traceback"
bl "$R/escalier_coffre/outils/regarde2.py" "$F" "$I/p7_broches.png" etat=gpu:1 cache=GPU_CABLE_PARC focale=50 sdir=1.6,.5,.35 expo=1 "lampes=24,-24,-69,1.5,2" centre=17.8,-19.5,-69.5 dir=1,-.75,.05 large=6 "vue2=$I/p8_broches_face.png;17.8,-19.5,-69.5;.7,-1,0;6" "${C[@]}" "${C2[@]}" passes=40 2>&1 | grep -E "^image|Error|Traceback"
bl "$R/outils/regarde.py" "$F" "$I/m11_demi.png" etat=pilote:1 focale=30 centre=24,-12,-121 dir=.8,.2,-.6 large=40 "vue2=$I/m12_bras.png;21,-24,-121;.5,.25,.85;20" "${C[@]}" passes=40 2>&1 | grep -E "^image|Error|Traceback"
