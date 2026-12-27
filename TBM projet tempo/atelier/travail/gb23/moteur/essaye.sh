# construit, compte et prépare l'aperçu à normales pondérées ; sans argument : mon module seul ; « voisins » : avec les autres modules
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gb23; M=moteur
"$PY" -m py_compile "$TR/moteur/essai.py" && cp "$TR/moteur/essai.py" "$FD/pieces_gb23_moteur.py"; rm -rf "$TR/moteur/__pycache__"
bl "$CO/construire.py" "$TR/$M" brut modules=$M nom=$M.blend 2>&1 | grep -v "^AXE\|^Blender\|plus lourds" | tail -${LIG:-12}
bl "$TR/moteur/compte.py" "$TR/moteur/moteur.blend" | grep "TRI\|LANC"
