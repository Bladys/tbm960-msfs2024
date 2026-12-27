# dernier contrôle complet : ensemble avec les voisins, conformité, croisements et collisions dans tous les états, images d'avancement
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gb23; M=moteur; T="$TR/$M"
rm -f "$T/final_fini.txt"
bl "$CO/construire.py" "$T" brut modules=$M,carrosserie,pupitre,cable,chassis,marquages nom=ensemble.blend 2>&1 | grep "module \|rror\|total" | cut -c1-200 > "$T/ensemble.txt"
bl "$T/ponderer.py" "$T/ensemble.blend" "$T/ensemble_n.blend" "$CO" 2>&1 | grep ponderees >> "$T/ensemble.txt"
bash "$T/verifs.sh" > "$T/verifs.txt" 2>&1
bl "$CO/croise.py" "$T/ensemble.blend" module=$M etats=tout fixes=1 2>&1 | grep "CROISE\|RESULTAT\|pieces\|rror" > "$T/croise_tout.txt"
bl "$CO/collisions.py" "$T/ensemble.blend" module=$M etats=tout fixes=1 2>&1 | grep "CONTACT\|RESULTAT\|rror" > "$T/collisions.txt"
bl "$CO/voir.py" "$T/ensemble_n.blend" "$T/vues/avance" vues=MOTEUR,MOTEUR_G,SOUS_PUPITRE,AV cache=CAR_CAPOT,CAR_VIS_CAPOT,CAPOT taille=1600 2>&1 | grep "RENDU\|rror" > "$T/ouvert.txt"
bl "$CO/voir.py" "$T/ensemble_n.blend" "$T/vues/ouvert" vues=MOTEUR,AV etat=capot:1,timon:1 taille=1300 2>&1 | grep "RENDU\|rror" >> "$T/ouvert.txt"
echo FIN > "$T/final_fini.txt"
