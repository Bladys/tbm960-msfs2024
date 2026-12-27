# bash tour.sh <dossier> [vues vgd] [passes] : construit la forme sur le banc puis rend les vues demandees
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=3600; mkdir -p refonte/essais/tuyaux/$1
bash refonte/tuyaux/essais/banc.sh tubes_prelevement,colliers_prelevement,vannes_prelevement,ferrures_vertes,caisson,durites,plenum,radiateur_huile,climatisation_droite,degivrage_levre,conduit_admission,sorties_separateur,equipements_prise,tuyere $1 > refonte/essais/tuyaux/$1/banc.log 2>&1
for q in $(echo "${2:-vgd}" | grep -o .); do bash refonte/tuyaux/essais/vues.sh $1 "$R/essais/tuyaux/$1.blend" "$J/TBM960_MOTEUR.blend" $(cat refonte/tuyaux/essais/noms.txt) ${3:-16} $q >> refonte/essais/tuyaux/$1/vues.log 2>&1; done
grep -i "triangles\|error\|Trace" refonte/essais/tuyaux/$1/banc.log | cut -c1-200; tail -4 refonte/essais/tuyaux/$1/vues.log; ls refonte/essais/tuyaux/$1/*.png; date
