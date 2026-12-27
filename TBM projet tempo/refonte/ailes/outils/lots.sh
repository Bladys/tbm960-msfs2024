# toutes les vues d'un ou plusieurs lots dans un seul Blender (voir_z.py lots=...). usage : bash refonte/ailes/outils/lots.sh <fichier .blend> <dossier> <nom du journal, sans chemin> <lots : repos,volet,pres,debout,plus> [options de voir_z.py]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/atelier/env.sh" aile
fichier="$1"; sortie="$2"; journal="$RP/ailes/journaux/$3.log"; lots="$4"; shift 4; export LIMITE="${LIMITE:-3600}"; mkdir -p "$sortie"
bl "$R/ailes/outils/voir_z.py" "$fichier" "$sortie" lots=$lots taille=1300 ech=32 "avec=$FD/references/avion.blend" "$@" > "$journal" 2>&1; echo "FIN $(date +%H:%M:%S)" >> "$journal"
