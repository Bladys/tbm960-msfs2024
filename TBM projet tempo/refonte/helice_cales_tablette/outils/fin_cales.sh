# cales : faces jamais vues, export des cinq niveaux, controle, dans le dossier d'essai. usage : bash fin_cales.sh [etapes : vxm]      v faces vues, x export, m controle
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; . refonte/atelier/env.sh cales; . refonte/helice_cales_tablette/outils/blj.sh; ET=${1:-vxm}; TR="$R/essais/cales"; PJ="$TR/projet"; J="$RP/essais/cales/journaux"; mkdir -p "$RP/essais/cales/cache" "$RP/essais/cales/projet/model"; h() { echo "$1 $(date +%H:%M:%S)"; }; export LIMITE=${LIMITE:-3000}
case $ET in *v*) VIS_PART=0/1 blj "$J/faces.log" "$CO/exporter.py" "$PJ" "$TR/cache" || { tail -5 "$J/faces.log"; exit 1; }; "$PY" -X utf8 "$SP/essais/reunit_visibles.py" "$TR/cache/visibles_cales.npz" 1 | tail -3 | cut -c1-300; h faces;; esac
case $ET in *x*) blj "$J/exporte.log" "$CO/exporter.py" "$PJ" "$TR/cache" || { tail -5 "$J/exporte.log"; exit 1; }; grep -E "LOD[0-9] :|^seuil" "$J/exporte.log" | cut -c1-200; h exporte;; esac
case $ET in *m*) "$PY" -X utf8 -B "$CO/verifier_famille.py" "$PJ/model" > "$J/verifie.log" 2>&1; grep -E "ECHEC|triangles|RESULTAT|Error" "$J/verifie.log" | cut -c1-240; h verifie;; esac
cd "/h/TBM 980/TBM 960"
