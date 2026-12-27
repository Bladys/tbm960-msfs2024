# usage : . tour.sh <dossier image> <vues> [options regarde]      construit toutes mes pieces puis rend les vues de la video
D="$1"; V="$2"; shift 2; mkdir -p "$RP/cables_moteur/images/$D"; . "$RP/cables_moteur/travail/synchro.sh" | cut -c1-60
. "$RP/cables_moteur/travail/mem.sh"; attends || return 1 2>/dev/null
bl "$R/cables_moteur/travail/forme_cm.py" "$R/essais/cables_moteur/tout.blend" fonction=$(cat "$RP/cables_moteur/travail/tout.txt") 2>&1 | grep -i "error\|Trace\|  File"
[ -n "$V" ] && attends && bl "$R/cables_moteur/travail/regarde_cm.py" "$R/essais/cables_moteur/tout.blend" "$R/cables_moteur/images/$D/r.png" "contexte=$R/essais/cables_moteur/depart.blend" "remplace=$(cat "$RP/cables_moteur/travail/remplace_liste.txt")" video=$V etat=capot_g:1 passes=16 "$@" 2>&1 | grep -i "error\|Trace\|absent\|  File"
