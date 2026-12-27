. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"; D="$SP/fus3/porte_pilote"; R="$W/fus3/porte_pilote"; O_="/c/Users/Rays/AppData/Local/Temp/claude/8a4345dc8b7c3e2e/ad593b84-57c0-4319-bc90-a8f67d28efc5/tasks/bn038p5vd.output"
for i in $(seq 1 150); do grep -q "construit :\|ECHEC\|ECHOUE\|PAS DE FICHIER" "$O_" && break; sleep 1; done; date; grep -v "PP_\|PEAU" "$O_" | cut -c1-200; F="$R/t/fus0.blend"
bash "$SP/fus3/b.sh" 200 --python "$R/src/controle_fus.py" -- "$F" porte_pilote > "$D/f_controle.txt" 2>&1 &
bash "$SP/fus3/b.sh" 250 --python "$R/src/collisions_fus.py" -- "$F" module=porte_pilote min=.04 etats=pilote > "$D/f_collisions.txt" 2>&1 &
bash "$SP/fus3/b.sh" 200 --python "$R/rayons.py" -- "$F" > "$D/f_rayons.txt" 2>&1 &
bash "$SP/fus3/b.sh" 200 --python "$R/verts3.py" -- "$F" 0 > "$D/f_verts.txt" 2>&1 &
bash "$SP/fus3/b.sh" 200 --python "$R/vues.py" -- "$F" "$R/vues" "$R/v_der.json" taille=640 ech=16 > "$D/f_vues.txt" 2>&1 &
wait; date; grep -E "module|RESULTAT|DEFAUT" "$D/f_controle.txt" | cut -c1-200; grep -E "CONTACT|RESULTAT" "$D/f_collisions.txt" | cut -c1-140; grep -E "rayons|PP_PEAU |PP_CAISSON|PP_CADRE |PEAU_AV_G|rien" "$D/f_rayons.txt" | cut -c1-200; grep -E "IMAGE|PEAU" "$D/f_verts.txt" | cut -c1-500; grep -E "Error" "$D/f_vues.txt"
