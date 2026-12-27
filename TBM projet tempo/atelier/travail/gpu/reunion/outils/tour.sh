# tour.sh <dossier de sortie> : rendus d'un tour de comparaison (camera de la planche A et cinq vues droites), puis planches cote a cote
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
V="$1"; B="$TR/reunion/ens0.blend"; T="$TR/reunion/outils"; CAM="$TR/pupitre/refs/camera_A_0.805.json"; mkdir -p "$V"
( bl "$TR/pupitre/voir_a.py" "$B" "$V" cam="$CAM" nom=camA taille=1520 ech=48 > "$V/log1.txt" 2>&1; bl "$CO/voir.py" "$B" "$V" vues=G,D ortho=1 taille=1500 ech=40 > "$V/log_gd.txt" 2>&1 ) &
( for q in "AVX 0,32,0 0,0,1 82 .8 1500" "ARX 0,32,-81 0,0,-1 82 .8 1500" "DSX 0,40,-41 0,1,.001 60 1.55 900"; do set -- $q; bl "$CO/voir.py" "$B" "$V" ortho=1 centre=$2 dir=$3 large=$4 ratio=$5 taille=$6 ech=40 nom=$1 > "$V/log_$1.txt" 2>&1; done ) &
wait
"$PY" "$T/compare_b.py" "$V"; "$PY" "$T/compare_a.py" "$V/camA.png" "$V/cA_tout.png"
