# construit sans planches et rend quelques vues : bash brut.sh <modules> <vues> <prefixe> [largeur] [expo]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
M=$1; V=$2; P=$3; W=${4:-1000}; X=${5:-.7}; E="$R/essais/porte_cabine_brut"; mkdir -p "$E/journaux"; D="$R/porte_cabine"
if [ "$M" != "-" ]; then bl "$SF/construire_fus.py" "$E" brut modules=$M nom=fus1.blend > "$E/journaux/construit.log" 2>&1; grep -E "Error|Traceback|assert|triangles|File|line " "$E/journaux/construit.log" | grep -v Deprecation | tail -12 | cut -c1-260; fi
if [ -n "$V" ]; then LIMITE=900 bl "$D/vues.py" "$E/fus1.blend" "$D/images/$P" vues=$V large_img=$W passes=${6:-14} expo=$X brut=porte_cabine,karman "contexte=$J/TBM960_FUSELAGE.blend" remplace=${7:-porte_cabine} > "$E/journaux/vues.log" 2>&1; grep -E "Error|Traceback|bruts|line " "$E/journaux/vues.log" | tail -6 | cut -c1-260; fi
