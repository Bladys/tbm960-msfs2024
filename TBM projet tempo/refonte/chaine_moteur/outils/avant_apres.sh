# Planche avant / apres.   bash avant_apres.sh <dossier des images d'apres (jeu_moteur.py)> <nom> <sortie.jpg>
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
V="$R/outils/video_moteur"; J="$R/chaine_moteur/images"; I="$1"; N="$2"
"$PY" -X utf8 -B "$R/chaine_moteur/outils/planche.py" "$3" "Moteur du TBM 960 : le vrai avion, l'ancien modèle, le nouveau" 760 \
 "Côté gauche, porte ouverte;$V/v874.png;$J/874_avant.png;$I/874_$N.png" \
 "Pied de la barre qui tient la porte : le gros tube est redevenu blanc, le joint n'est plus noir;$V/v865d.png;$J/865d_avant.png;$I/865d_$N.png" \
 "Dedans de la porte : plus de bandes noires au pied des nervures;$V/v877.png;$J/877_avant.png;$I/877_$N.png;.12,0,.95,.30" \
 "Tubes d'inox, vannes et batterie;$V/v877.png;$J/877_avant.png;$I/877_$N.png;.05,.45,.88,1"
