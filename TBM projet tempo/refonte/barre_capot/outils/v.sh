# vues rapides d'un essai de forme : bash v.sh <blend> <dossier d'images> <remplace> <etat> <liste video ou -> [options vue_bc...]
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
b="$1"; d="$2"; r="$3"; e="$4"; v="$5"; shift 5; mkdir -p "$RP/barre_capot/images/$d"
o=(); [ "$v" != "-" ] && o+=("video=$v" "large_photo=${LP:-1100}")
bl "$R/barre_capot/outils/vue_bc.py" "$R/essais/barre_capot/$b" "$R/barre_capot/images/$d/x.png" "contexte=${CTX:-$J/TBM960_MOTEUR.blend}" "remplace=$r" "etat=$e" passes=${PASSES:-20} "${o[@]}" "$@" | grep -v "^$" | tail -${QUEUE:-14}
