# reconstruit la forme de mes pieces : [B=nom] bash f.sh [fonctions...]   (T = toutes)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$1"; [ -z "$F" -o "$F" = T ] && F=bati_moteur,rubans_bati,tirant_porte:1,tirant_porte:-1,ferrures_tirant:1,ferrures_tirant:-1,raidisseurs:1,raidisseurs:-1,palettes_porte:1,palettes_porte:-1,vis_porte:1,vis_porte:-1,cadre_joints
LIMITE=${LIMITE:-600} bl "$R/barre_capot/outils/forme_bc.py" "$R/essais/barre_capot/${B:-barre}.blend" fonction=$F | grep -v "Dots\|Material$\|quit"
