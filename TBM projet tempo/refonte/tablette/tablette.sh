# tablette, de la forme au modele fini. usage : bash refonte/tablette/tablette.sh <dossier de sortie> [taille de cuisson : 4096] [etapes : fdruptm] [reduit : 1024]
#   f fabrique (forme, faces cachees, travail/a_cuire.pkl), d deplie (Blender), r range serre, u cuit (Blender), p peint, t les quatre niveaux avec la planche, m controle le module
#   le comportement et la configuration sortent de comportement.py, appele par fabrique_tablette.py ; la place sur la vitre vient de src/place.json
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; . refonte/helice_cales_tablette/outils/blj.sh; H="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; SO="${1:-$H/tablette/sortie}"; TA=${2:-4096}; ET=${3:-fdruptm}; RED=${4:-1024}; W="$H/tablette/travail"; J="$H/tablette/travail/journal"; h() { echo "$1 $(date +%H:%M:%S)"; }; pause() { while [ -e "/h/TBM 980/TBM 960/TBM projet tempo/refonte/PAUSE_JEU" ]; do sleep 5; done; }; cd refonte/tablette/src; mkdir -p "$SO"
case $ET in *f*) pause; "$PY" -X utf8 -B fabrique_tablette.py "$SO" place.json 0 > "$J.forme.log" 2>&1 || { tail -5 "$J.forme.log"; exit 1; }; grep "LOD\|planche" "$J.forme.log" | cut -c1-260; h forme;; esac
case $ET in *d*) blj "$J.deplie.log" "$H/tablette/src/cuit_tablette.py" "$W" etapes=d || { tail -5 "$J.deplie.log"; exit 1; }; grep "depliage" "$J.deplie.log"; h deplie;; esac
case $ET in *r*) pause; "$PY" -X utf8 -B range_uv.py "$W" "apercu=$W/uv.png" > "$J.range.log" 2>&1 || { tail -5 "$J.range.log"; exit 1; }; tail -4 "$J.range.log"; h range;; esac
case $ET in *u*) blj "$J.cuit.log" "$H/tablette/src/cuit_tablette.py" "$W" etapes=u taille=$TA ech=${ECH:-64} || { tail -5 "$J.cuit.log"; exit 1; }; tail -2 "$J.cuit.log"; h cuit;; esac
case $ET in *p*) pause; "$PY" -X utf8 -B peint_tablette.py "$SO/texture" reduit=$RED > "$J.peint.log" 2>&1 || { tail -5 "$J.peint.log"; exit 1; }; tail -4 "$J.peint.log"; h peint;; esac
case $ET in *t*) pause; "$PY" -X utf8 -B fabrique_tablette.py "$SO" place.json > "$J.tout.log" 2>&1 || { tail -5 "$J.tout.log"; exit 1; }; grep "LOD\|planche" "$J.tout.log" | cut -c1-260; h niveaux;; esac
case $ET in *m*) "$PY" -X utf8 -B verifie_tablette.py "$SO" > "$J.controle.log" 2>&1; grep "ECHEC\|RESULTAT\|triangles visibles\|Error" "$J.controle.log" | cut -c1-240; h controle;; esac
cd "/h/TBM 980/TBM 960"
