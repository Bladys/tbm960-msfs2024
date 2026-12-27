# chaine de fin du tour 7 : forme, comptage, essai complet 2048, issue, vues, controles
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=3000; O_="$R/escalier_coffre/outils"
bash refonte/escalier_coffre/outils/t7c.sh | grep "module\|Err\|Trace\|assert"
bl "$O_/compte.py" "$R/essais/escalier_coffre/fus1.blend" SOUTE,GPU,ETIQUETTE_CALC,ETIQUETTE_COFF,ETIQUETTE_GPU,CARB > "$R/escalier_coffre/images/t7_compte.txt" 2>&1; n=$(grep TOTAL "$R/escalier_coffre/images/t7_compte.txt" | awk '{print $2}'); echo "coffre avec etiquettes : $n"
[ "${n:-99999}" -le 45000 ] || { echo "TROP DE TRIANGLES"; exit 1; }
bash refonte/escalier_coffre/outils/essai_prive.sh escalier_coffre escalier,coffre TD 2048 | grep "module\|Err\|cuit\|fini\|ecart"
bash refonte/outils/essai_module.sh issue vitrage TDAC 1024 | grep "module\|Err\|cuit\|fini\|ecart"; bl "$O_/compte.py" "$R/essais/issue/fus1.blend" ISSUE
N=32 bash refonte/escalier_coffre/outils/t7v.sh c kKempi
echo CHAINE FINIE
