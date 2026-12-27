# essai des ailes en une seule fois (chaine.py). usage : bash refonte/ailes/outils/chaine.sh <dossier d'essai, p. ex. ailes> <1024 | 2048 | 4096> etape etape ...   journaux : refonte/essais/<dossier>/journaux/suite.log (resume) et chaine.log (tout)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/atelier/env.sh" aile
dos="$1"; export ATLAS="$2" LIMITE="${LIMITE:-10800}"; shift 2; mkdir -p "$RP/essais/$dos/journaux"
bl "$R/ailes/outils/chaine.py" "$R/essais/$dos" "$@" > "$RP/essais/$dos/journaux/chaine.log" 2>&1; echo "FIN chaine.sh $(date +%H:%M:%S)" >> "$RP/essais/$dos/journaux/suite.log"
