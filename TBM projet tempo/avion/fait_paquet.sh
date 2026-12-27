#!/bin/bash
# Sources du paquet de l'avion complet, refaites depuis celles livrees sur H: : axe de l'helice, fuselage, vignettes, puis modeles et textures du projet.
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
J="$SP/avion/projet"; N="paquet_neuf_$(date +%H%M%S)"
mkdir -p "$J/$N"; cp -rp "$P/paquet/PackageDefinitions" "$P/paquet/PackageSources" "$P/paquet/TBM960_NEZ.xml" "$P/paquet/compiler.ps1" "$J/$N/"
R="$W/avion/projet/$N/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez"
"$PY" -X utf8 -B "$SP/avion/src/noeud_helice.py" "$R" || exit 1
"$PY" -X utf8 -B "$SP/avion/patch_avion.py" "$R" "$W/avion/projet/fuselage.json" || exit 1
[ -d "$J/paquet" ] && mv "$J/paquet" "$J/paquet_vieux_$(date +%H%M%S)"
mv "$J/$N" "$J/paquet"
[ -d "$SP/avion/vignettes" ] || echo "ATTENTION : pas de dossier avion/vignettes, les vignettes du menu montrent encore le nez seul"
[ -d "$SP/avion/vignettes" ] && "$PY" -X utf8 -B "$SP/avion/reduire_vignettes_avion.py" "$W/avion/vignettes" "$W/avion/projet/paquet"
"$PY" -X utf8 -B "$SP/avion/src/paquet.py" "$W/avion/projet"
