# vues du juge refaites : bash t7v.sh <prefixe> <groupes parmi k e m g p i>   -> images/t7/<prefixe>_*.png
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="${F:-$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend}"; FI="$R/essais/issue/projet/TBM960_FUSELAGE.blend"; I="$R/escalier_coffre/images/t7/$1"; P="${N:-40}"
C=("contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre"); C2=("contexte2=$J/TBM960_MOTEUR.blend" "avec2=CAPOT,VIS_CAPOT,CLOISON"); L="lampes=21.6,6.4,-84.6,2.2,2.5"; LC="lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14"
g() { grep -E "^image|Error|Traceback" | sed 's/.*images.t7.//'; }
run() { bl "$R/outils/regarde.py" "$F" "$@" "${C[@]}" passes=$P 2>&1 | g; }
run2() { bl "$R/escalier_coffre/outils/regarde2.py" "$F" "$@" "${C[@]}" "${C2[@]}" passes=$P 2>&1 | g; }
runi() { bl "$R/outils/regarde.py" "$FI" "$@" passes=$P 2>&1 | g; }
case $2 in *k*) run "${I}_k1.png" etat=soute:1 focale=30 centre=22,-2,-84 dir=1,.35,.28 large=47
 run "${I}_k4.png" etat=soute:1 "$L" focale=24 centre=8,-1,-84 dir=1,.18,0 large=30 "vue2=${I}_k5.png;16,-9,-77;.8,.55,-.55;16" "vue3=${I}_k8.png;14,7,-89;.8,-.2,.6;14" "vue4=${I}_k10.png;38,4,-84;-.35,-1,.15;30" "vue5=${I}_k11.png;25,8,-88;.9,-.3,.35;10";; esac
case $2 in *K*) sed -n '/k15/p;/k16/p;/k18/p' refonte/escalier_coffre/juge/v4.sh | sed "s#\$I/k#${I}_k#g" > "/tmp/v4_$$.sh"; . "/tmp/v4_$$.sh"; rm -f "/tmp/v4_$$.sh";; esac
case $2 in *e*) run "${I}_e7.png" etat=cabine:0 expo=.5 "$LC" focale=22 centre=18,-4,-209 dir=-1,.6,-.45 large=40 "vue2=${I}_e8.png;19,0,-204;-1,.5,.5;20"
 run "${I}_g7.png" etat=cabine:1 focale=30 centre=36,-34,-209 dir=.5,-.8,.35 large=20 "vue2=${I}_e4.png;30,-24,-208;.8,-.4,.45;46" "vue3=${I}_g8.png;34,-28,-216;.25,.2,-1;30" "vue4=${I}_e1.png;30,-16,-209;1,.7,.05;52";; esac
case $2 in *m*) run "${I}_m1.png" etat=pilote:1 focale=30 centre=26,-14,-121 dir=1,.6,.35 large=47 "vue2=${I}_m12.png;21,-24,-121;.5,.25,.85;20";; esac
case $2 in *p*) for e in .5 .1 1 0; do run2 "${I}_p5_$e.png" etat=gpu:$e focale=30 sdir=1.6,.5,.35 cache=GPU_CABLE_PARC centre=19,-22,-69 dir=1,.2,.6 large=24; done;; esac
case $2 in *i*) runi "${I}_i11.png" etat=issue:0 expo=.9 "$LC" focale=50 seul=ISSUE_,VITRE_HUBLOT_JOINT_R2,VITRE_HUBLOT_CADRE_R2,VITRE_HUBLOT_R2,ETIQUETTE_ISSUE cache=ISSUE_CADRE centre=-21,18,-182.5 dir=.7,.25,.65 large=34 "vue2=${I}_i12.png;-22,9,-180;.35,-.5,.8;14" "vue3=${I}_i13.png;-20,19,-182.5;1,.1,.3;44"
 runi "${I}_i1.png" etat=issue:0 expo=.5 "$LC" focale=30 centre=-22,17,-182.5 dir=1,.15,.05 large=47 "vue2=${I}_i2.png;-21,9,-182.5;1,.25,.2;15" "contexte=$J/TBM960_FUSELAGE.blend" remplace=vitrage; runi "${I}_i7.png" etat=issue:1 focale=30 sdir=-1.2,1.6,.7 centre=-28,15,-182.5 dir=-.6,.3,1 large=55 "contexte=$J/TBM960_FUSELAGE.blend" remplace=vitrage;; esac
echo vues finies
