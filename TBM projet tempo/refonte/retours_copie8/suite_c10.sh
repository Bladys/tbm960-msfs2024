#!/bin/bash
# 28/12/2026, copie 10 : a lancer APRES chaine_c10.sh. Pose dans les sources du paquet, sans compiler ni installer.
cd "/h/TBM 980/TBM 960/TBM projet tempo" || exit 1; d() { echo "$1 $(date +%H:%M:%S)"; }; tasklist | grep -qi flightsim && { echo "JEU OUVERT"; exit 9; }
S=PackageSources/SimObjects/Airplanes; CN=cockpit_d/integration/final/projet/paquet/$S/Rays_TBM960_Nez/attachments/Rays/TBM960_Cabine/model; CE=cockpit_d/integration/final/essai/paquet/$S/Rays_TBM960_Cockpit/attachments/Rays/TBM960_Cabine/model; PYV=venv/Scripts/python.exe
d pose; bash refonte/retours_copie6/lumiere/tout.sh pose; d "pose finie (ECHEC etape export = connu)"
for m in refonte/avion/projet/model refonte/avion/projet/paquet/$S/Rays_TBM960_Nez/attachments/Rays/TBM960_Cabine/model cockpit_d/integration/final/projet/model $CN $CE; do "$PYV" -X utf8 -B refonte/porte6/joint_gltf.py "$m" "$m" 2>&1 | tail -2 | cut -c1-200; done; d joint      # joint_gltf.py <entree> <sortie> : un dossier a la fois, sur lui-meme
for f in $CN/*.bin; do b=$(basename "$f"); [ -e "$CE/$b" ] && cmp -s "$f" "$CE/$b" && ln -f "$f" "$CE/$b" && echo "lie $b"; done
"$PYV" -X utf8 cockpit_d/g3000/radar/pose_paquets.py --ecrit 2>&1 | tail -3 | cut -c1-200; "$PYV" -X utf8 -B refonte/retours_copie8/vol/pose_vol.py 2>&1 | tail -3 | cut -c1-200; d "SUITE FINIE"
