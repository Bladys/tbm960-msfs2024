# Images de présentation et de contrôle, d'après le fichier texturé (travail/gb23/ensemble/textures.blend) et d'après les fichiers exportés. usage : bash images.sh [finales] [references] [plan] [niveaux]
# Un seul Blender par mot. Jamais sur la carte graphique pendant que le jeu tourne : on attend sa fermeture.
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gb23
export LIMITE=${LIMITE:-7200}; B="$TR/ensemble/textures.blend"; V="$TR/ensemble/vues"; J="$TR/journaux/images"; S="$FD/outils/studio.py"; E="$FD/outils/enchaine.py"; mkdir -p "$V" "$J" "$TR/ensemble/controle"; T=${TAILLE:-1600}; N=${ECH:-200}
export PATH="$PATH:/c/Windows/System32"
sans_jeu() { local dit=; while tasklist //FI "IMAGENAME eq FlightSimulator2024.exe" 2>/dev/null | grep -qi flightsim; do [ -n "$dit" ] || { echo "le jeu tourne : aucune image avant sa fermeture"; dit=1; }; sleep 12; done; }
for q in ${*:-finales references plan niveaux}; do echo "== $q $(date +%H:%M:%S)"; sans_jeu; case $q in
  finales) bl "$E" "$J" -repos "$S" "$B" "$V" vues=PHOTO,FOURNI,FOURNI_AR,ARRIERE taille=$T ech=$N --- -pupitre "$S" "$B" "$V" vues=PUPITRE etat=allume:1,v_dc:.79,a_dc:.35,v_ac:.77,hz:.5,dc:1,cle:.5 taille=$T ech=$((N * 3 / 2)) --- \
      -moteur "$S" "$B" "$V" vues=MOTEUR etat=capot:1,timon:1 taille=$T ech=$N --- -avion "$S" "$B" "$V" vues=AVION,AVION_BAS etat=cable:1,allume:1,v_dc:.79,a_dc:.35,v_ac:.77,hz:.5,dc:1,cle:.5 avec="$FD/refs/avion.blend" taille=$T ech=$N;;
  references) bl "$E" "$J" -references "$S" "$B" "$TR/ensemble/controle" appareil=photo,fourni,fourni_ar taille=1500 ech=120; "$PY" -X utf8 "$FD/outils/compare_ref.py" "$TR/ensemble/controle" "$TR/ensemble/controle";;
  plan) bl "$E" "$J" -plan_d "$CO/voir.py" "$B" "$TR/ensemble/controle" ortho=1 centre=0,16,0 dir=-1,0,0 large=58 nom=D ratio=.62 taille=1400 ech=48 --- -plan_av "$CO/voir.py" "$B" "$TR/ensemble/controle" ortho=1 centre=0,16,0 dir=0,0,1 large=34 nom=AV ratio=1.1 taille=1100 ech=48 --- \
      -plan_ar "$CO/voir.py" "$B" "$TR/ensemble/controle" ortho=1 centre=0,16,0 dir=0,0,-1 large=34 nom=AR ratio=1.1 taille=1100 ech=48
      for v in D:58 AV:34 AR:34; do "$PY" "$FD/outils/plan.py" "$TR/ensemble/controle/${v%:*}.png" vue=${v%:*} centre=0,16,0 large=${v#*:}; done;;
  niveaux) L=(); for k in 0 1 2 3 4; do L+=(--- -n$k "$CO/voir.py" "$TR/ensemble/niveaux.blend" "$TR/ensemble/controle/n$k" vues=PHOTO,FOURNI_AR seul=N${k}_ taille=1100 ech=48); done
      bl "$E" "$J" relit "etc:ECRIT" "$FD/outils/exporte_vers_blend.py" "$TR/projet/model" "$TR/projet/texture" "$TR/ensemble/niveaux.blend" "${L[@]}"; "$PY" -X utf8 "$FD/outils/planche_niveaux.py" "$TR/ensemble/controle" "$TR/projet/model/TBM960_GROUPE_PARC.xml";;
  *) echo "mot inconnu : $q";;
esac; done
echo "FIN images.sh $(date +%H:%M:%S)"
