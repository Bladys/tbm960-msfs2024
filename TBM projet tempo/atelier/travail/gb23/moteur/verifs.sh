. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gb23; M=moteur
echo "== controle"; bl "$CO/controle.py" "$TR/$M/$M.blend" $M 2>&1 | grep -v "^Blender\|attente"
echo "== interne"; bl "$TR/$M/croise_interne.py" "$TR/$M/$M.blend" 2>&1 | grep "CROISE\|ARETE"
echo "== jeu capot"; bl "$TR/$M/jeu_capot.py" "$TR/$M/ensemble.blend" "$CO" 2>&1 | grep "^capot\|rror"
echo "== perce"; bl "$CO/perce.py" "$TR/$M/$M.blend" vues=MOTEUR,MOTEUR_G,AV,SOUS_PUPITRE,DESSUS,AR 2>&1 | grep -v "^Blender\|attente\|Read blend" | tail -40
