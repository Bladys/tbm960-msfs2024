# essai complet (sources partagees $SF) en une seule place de Blender : complet.sh <definition> <prefixe des images> <noms de vues|tout|aucune> [passes] [etapes : cupfkr]
#   c construit, u cuit, p peint, f finit, k controle, r regarde (dans l'avion complet) ; journal : refonte/essais/empennage_equipements/journaux/complet_<prefixe>.log
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
export ATLAS=$1; P=$2; N=$3; PA=${4:-24}; ET=${5:-cupfkr}; Z=${ZONE:-empennage_equipements}; E="$R/essais/$Z"; EP="$RP/essais/$Z"; Q="$RP/empennage_equipements"; I="$R/empennage_equipements/images"; mkdir -p "$EP/projet/texture" "$EP/journaux"; W="$R/empennage_equipements/travail"
[ -n "$SRCS" ] && SF="$SRCS"
e=0; case $ET in *p*) e=1;; esac; "$PY" -X utf8 -B "$W/liens.py" "$A/projet/texture" "$E/projet/texture" $e || exit 1
case $ET in *c*) for m in empennage equipements; do [ -f "$SF/dessins_fus_$m.py" ] && "$PY" -X utf8 -B "$SF/dessiner_fus.py" "$E" $m 2>&1 | tail -1 | cut -c1-200; done;; esac
eval "$(sed -n '/^declare -A V/,/^V\[rivets\]/p' "$Q/travail/vues.sh")"; [ "$N" = tout ] && N=$(echo "${!V[@]}" | tr ' ' ,)
"$PY" -X utf8 -B "$W/etapes.py" "$E" "$SF" "$R" "$PY" "$ET" "$I" "$P" "$N" "$PA" "${CTX:-$J/TBM960_FUSELAGE.blend}" "${TAILLE:-1200x800}" "${EXTRA:-}" "$(for k in "${!V[@]}"; do echo "$k=${V[$k]}"; done)" > "$EP/etapes_$P.json" || exit 1
LIMITE=${LIMITE:-5400} bl "$W/chaine.py" "$E/etapes_$P.json" > "$EP/journaux/complet_$P.log" 2>&1
grep -E "^===|^---|Error|RESULTAT|ECHEC|px/in|triangles" "$EP/journaux/complet_$P.log" | cut -c1-220
