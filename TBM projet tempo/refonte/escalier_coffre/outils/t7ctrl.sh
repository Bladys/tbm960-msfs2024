# controles du tour 7 : bash t7ctrl.sh ec | issue
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=6000; Z=refonte/escalier_coffre; I=$Z/images; E="$R/essais/escalier_coffre"; EI="$R/essais/issue"; O_="$R/escalier_coffre/outils"; W="$R/escalier_coffre/images"; S="$RP/escalier_coffre/images/_suite_t7$1.txt"; L=$I/t7_ctrl_$1.log; : > $L
EN="H:/TBM 980/TBM 960/TBM projet tempo/refonte/escalier_coffre/images/envers"
if [ $1 = ec ]; then cat > "$S" <<F
"$O_/mesure.py" "$E/fus1.blend" "$E/fin_ec.json" modules=escalier,coffre
"$SF/controle_fus.py" "$E/fus1.blend" escalier
"$SF/controle_fus.py" "$E/fus1.blend" coffre
"$O_/combine.py" "$R/avion/travail_fus/fus1.blend" "$E/fus1.blend" "$EI/fus1.blend" "$E/tout_f.blend"
"$O_/croise.py" "$E/tout_f.blend" "$E/croise_f.json" "sf=$SF"
"$O_/regarde2.py" "$E/tout_f.blend" "$EN/e8/_rien_em8.png" "liste=$EN/em8.txt" envers=ESC_,RAMPE,MP_,SOUTE_,GPU_ passes=1 taille=720x470 brut=1
"$O_/regarde2.py" "$E/tout_f.blend" "$EN/e8/_rien_c8.png" "liste=$EN/c8.txt" envers=ESC_,RAMPE,MP_,SOUTE_,GPU_ passes=1 taille=720x470 brut=1 "contexte2=$J/TBM960_MOTEUR.blend" avec2=CAPOT,VIS_CAPOT,CLOISON
"$O_/plis.py" "$E/tout_f.blend" module=escalier,coffre
"$O_/collisions_ouvertes.py" "$E/tout_f.blend" "sf=$SF" module=escalier min=.04 etats=cabine+pilote
"$O_/collisions_ouvertes.py" "$E/tout_f.blend" "sf=$SF" module=coffre min=.04 etats=gpu
F
else cat > "$S" <<F
"$O_/mesure.py" "$EI/fus1.blend" "$E/fin_v.json" modules=vitrage noms=ISSUE_,ETIQUETTE_ISSUE
"$SF/controle_fus.py" "$EI/fus1.blend" vitrage
"$O_/combine.py" "$R/avion/travail_fus/fus1.blend" "$E/fus1.blend" "$EI/fus1.blend" "$E/tout_i.blend"
"$O_/croise.py" "$E/tout_i.blend" "$E/croise_f_issue.json" "sf=$SF" modules=vitrage noms=ISSUE_ etats=issue
"$O_/collisions_ouvertes.py" "$E/tout_i.blend" "sf=$SF" module=vitrage min=.04 etats=issue
F
fi
bl "$O_/suite.py" "$W/_suite_t7$1.txt" 2>&1 | grep --line-buffered -vE "^\(|^image|^$|Read blend" | cut -c1-900 >> $L
m() { "$PY" -X utf8 $Z/outils/tableau.py $1 $2 tri 300; }
[ $1 = ec ] && { m essais/escalier_coffre/fin_ec.json escalier_coffre/avant/mesure_escalier_coffre.json > $I/fin_ec.txt; "$PY" -X utf8 $Z/outils/croise_compare.py "$E/croise_avant.json" "$E/croise_f.json" > $I/fin_croise.txt; echo "== mouvement" >> $L; (cd "$SF" && "$PY" -X utf8 -B mouvement_fus.py 2>&1 | tail -n 5) >> $L; }
[ $1 = issue ] && { m essais/escalier_coffre/fin_v.json escalier_coffre/avant/mesure_issue.json > $I/fin_v.txt; "$PY" -X utf8 $Z/outils/croise_compare.py "$E/croise_avant_issue.json" "$E/croise_f_issue.json" > $I/fin_croise_issue.txt; }
echo "FIN CONTROLES $1" >> $L
