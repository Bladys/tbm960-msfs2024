# usage : bash tour.sh <dossier images> <etat> <videos> [autres options de regarde]   : mes pieces texturees de l'essai, dans le compartiment complet
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
REMP=BATI_MOTEUR,SILENTBLOCS,RUBANS_BATI,TIRANT_,TIGE_,FERRURE_TIRANT_,CROCHET_TIRANT,PORTE_G_INT,PORTE_D_INT,VIS_PORTE_,PALETTE_,CADRE_PORTES,JOINT_ROUGE
D=$1; E=$2; V=$3; shift 3
LIMITE=${LIMITE:-590} PASSES=${PASSES:-24} LP=${LP:-1300} bash refonte/barre_capot/outils/v.sh ${B:-projet/TBM960_MOTEUR.blend} $D $REMP "$E" "$V" seul=$REMP "$@"
