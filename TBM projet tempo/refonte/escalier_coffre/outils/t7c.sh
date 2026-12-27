# applique tour7 puis construit seulement : bash t7c.sh
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; for m in coffre escalier; do [ -f refonte/escalier_coffre/outils/tour7_$m.py ] && { "$PY" -X utf8 refonte/escalier_coffre/outils/tour7_$m.py || exit 1; }; done
bash refonte/outils/essai_module.sh escalier_coffre escalier,coffre TD 1024 c; grep -A12 Traceback refonte/essais/escalier_coffre/journaux/construit.log | cut -c1-260
