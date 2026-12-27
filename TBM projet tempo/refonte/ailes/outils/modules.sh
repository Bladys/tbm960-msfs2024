# construit plusieurs modules l'un apres l'autre et compte leurs triangles. usage : bash refonte/ailes/outils/modules.sh "saumon volet peau" [dossier]
for m in $1; do bash "$(dirname "$0")/module.sh" $m ${2:-ailes}; done; echo "FIN modules $1 $(date +%H:%M:%S)" >> "$(dirname "$0")/../journaux/modules.log"
