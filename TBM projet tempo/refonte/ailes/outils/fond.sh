# lance un script de Blender de la zone en arriere-plan, avec son journal. usage : bash refonte/ailes/outils/fond.sh <journal> <script.py> <arguments…>   (LIMITE = secondes)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/atelier/env.sh" aile
export LIMITE="${LIMITE:-1800}"; J="$1"; shift; S="$1"; shift; case "$S" in commun:*) S="$CO/${S#commun:}";; outils:*) S="$R/outils/${S#outils:}";; esac
bl "$S" "$@" > "$J" 2>&1; echo "FIN $? $(date +%H:%M:%S)" >> "$J"
