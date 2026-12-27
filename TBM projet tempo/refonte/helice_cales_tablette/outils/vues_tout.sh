# toutes les vues de l'helice. usage : bash vues_tout.sh <prefixe> <dossier des modeles> <dossier des textures> [vues : face,troisquarts,...] [niveau : 0]
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; . refonte/helice_cales_tablette/outils/blj.sh; H="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; M="$H/avion/reference_model"; T="$H/avion/projet/texture"; V="$H/essais/vues"; N=${5:-0}; export LIMITE=${LIMITE:-1500}; mkdir -p "$RP/essais/vues"
CAP="${CAPTEX:-$H/avion/projet/texture.RAYSTUDIO_N530VX}"; [ -d "$CAP" ] || CAP="$T"
blj "$RP/essais/vues/$1_helice.log" "$H/helice_cales_tablette/outils/vues_modele.py" "$V" "$1_" "modeles=$2/TBM960_HELICE_LOD$N.gltf@$3@axe:0;$M/TBM960_CAPOT_LOD0.gltf@$CAP;$M/TBM960_MOTEUR_LOD0.gltf@$T" "helice=${4:-face,troisquarts,nez_pres,decoupe,decoupe_ar,decoupe_av,contre,arriere,dos,dos_pres,pied_ar,pale_av}" taille=1300x930 passes=${PASSES:-64}
tail -2 "$RP/essais/vues/$1_helice.log"; cd "/h/TBM 980/TBM 960"
