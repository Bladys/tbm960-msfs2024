# tout le chariot avec les voisins livrés, aperçu à normales pondérées, vues, croisements réels
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gb23; M=moteur; L=$M
for v in carrosserie pupitre cable chassis marquages; do [ -f "$FD/pieces_gb23_$v.py" ] && L=$L,$v; done
bl "$CO/construire.py" "$TR/$M" brut modules=$L nom=ensemble.blend 2>&1 | grep "module \|rror\|total" | cut -c1-200
bl "$TR/$M/ponderer.py" "$TR/$M/ensemble.blend" "$TR/$M/ensemble_n.blend" "$CO" 2>&1 | grep ponderees
bl "$CO/voir.py" "$TR/$M/ensemble_n.blend" "$TR/$M/vues" vues=SOUS_PUPITRE,MOTEUR,MOTEUR_G,AV cache=CAR_CAPOT,CAR_VIS_CAPOT,CAPOT taille=1300 2>&1 | grep RENDU
bl "$CO/croise.py" "$TR/$M/ensemble.blend" module=$M etats=capot fixes=1 2>&1 | grep "CROISE\|RESULTAT\|pieces"
