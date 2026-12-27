# derniere passe : dessus des coussins ferme, essai complet, controles, vues finales
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=3000; O_="$R/escalier_coffre/outils"
bash $RP/escalier_coffre/outils/t7c.sh | grep "module\|Err\|Trace\|assert"
bash $RP/escalier_coffre/outils/essai_prive.sh escalier_coffre escalier,coffre TD 2048 | grep "module\|Err\|cuit\|fini\|ecart"
bash $RP/escalier_coffre/outils/t7ctrl.sh ec
bash $RP/escalier_coffre/outils/finale_vues.sh t7 PEROCGM I J
echo CHAINE FINIE
