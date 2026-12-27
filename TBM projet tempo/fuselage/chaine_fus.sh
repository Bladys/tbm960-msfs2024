# chaine du fuselage : etiquettes, construction depliee, cuisson, peinture, assemblage, images, export, controle. usage : chaine_fus.sh <travail> <taille d'atlas> <etapes "abcdefgh"> [modules=a,b]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
T="$1"; export ATLAS=${2:-2048}; E=${3:-abcdefgh}; M="$4"; S="${SOURCES:-$W/fuselage/src}"; mkdir -p "$(cygpath -u "$T")/projet/texture"; J="$T/projet"; L="$(cygpath -u "$T")"
h() { echo "$1 $(date +%H:%M:%S)"; }
case $E in *a*) "$PY" -X utf8 -B "$S/dessiner_fus.py" "$T" 2>&1 | tail -1; h DESSINS;; esac
case $E in *b*) "$B52" $O --python "$S/construire_fus.py" -- "$T" $M < /dev/null > "$L/c_construire.log" 2>&1; grep -E "^module|RESULTAT|Error|Traceback|px/in" "$L/c_construire.log" | cut -c1-200; h CONSTRUIT;; esac
case $E in *c*) "$B52" $O --python "$S/cuire_fus.py" -- "$T" ABQDC < /dev/null > "$L/c_cuire.log" 2>&1; grep -E "Error|Traceback" "$L/c_cuire.log"; tail -2 "$L/c_cuire.log" | cut -c1-200; h CUIT;; esac
case $E in *d*) "$PY" -X utf8 -B "$S/peindre_fus.py" "$T" "$J/texture" ABQDC 2>&1 | tail -4; "$PY" -X utf8 -B "$S/etiquettes_fus.py" "$T" "$J/texture" 2>&1 | tail -2; h PEINT;; esac
case $E in *e*) "$B52" $O --python "$S/finaliser_fus.py" -- "$T" "$J" < /dev/null 2>&1 | grep -v "^00:" | tail -6 | cut -c1-300; h FINALISE;; esac
case $E in *f*) mkdir -p "$L/images"; "$B52" $O --python "$S/rendre_fus.py" -- "$J" "$T/images" - 1400 64 < /dev/null 2>&1 | grep -E "RENDU|Error|Traceback"; h RENDU;; esac
case $E in *g*) "$B52" $O --python "$S/exporter_fus.py" -- "$J" "$T/cache" < /dev/null > "$L/c_exporter.log" 2>&1; grep -E "Error|Traceback|absentes|LOD|niveau" "$L/c_exporter.log" | cut -c1-300; h EXPORTE;; esac
case $E in *h*) "$PY" -X utf8 -B "$S/verifier_export_fus.py" "$J/model" 2>&1 | tail -12 | cut -c1-300; h VERIFIE;; esac
