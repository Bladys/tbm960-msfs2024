# Le moteur comme le joueur le voit de loin : memes places, niveau 0 et niveau 1, a 8, 10 et 13 m, portes ouvertes.   bash vues_loin.sh <projet> <dossier images> [niveaux="0 1"] [modele=<dossier> textures=<dossier> nom=avant]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; P="$1"; D="$2"; shift 2; NIV="0 1"; PLUS=(); NOM=
for a in "$@"; do case "$a" in niveaux=*) NIV="${a#niveaux=}";; nom=*) NOM="${a#nom=}_";; *) PLUS+=("$a");; esac; done
V=$("$PY" -c "
import math
L = []
for m, az, champ in ((8, 55, 17), (10, -50, 14), (13, 40, 11)):
    R = m / .0254; a = math.radians(az); L.append('%dm;%.1f,12,%.1f;0,-1,33.5;%g' % (m, R * math.sin(a), 33.5 - R * math.cos(a), champ))
print('|'.join(L))")
for n in $NIV; do "$PY" -X utf8 -B "$R/outils/jeu_moteur.py" "$P" "$D" "libre=$V" nom=${NOM}n$n niveau=$n large=1100 "${PLUS[@]}"; done
