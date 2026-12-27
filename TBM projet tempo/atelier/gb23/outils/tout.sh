# Chaîne complète du groupe de parc Guinault GB2/3. usage : bash tout.sh [construit] [vues] [textures] [modele] [tout]      (plusieurs mots, dans l'ordre)
#   construit : dessine les étiquettes et reconstruit les six modules
#   vues      : fichier fini, faces jamais vues, export d'essai et ses contrôles (textures du moment)
#   textures  : rangement selon ce qui se voit, cuisson, peinture, étiquettes
#   modele    : fichier fini, export, reprise après export, contrôles, fichier texturé à plat pour les images
# Réglages : ATLAS=1024 AO_DEMI=1 pour un essai rapide. Journaux : travail/gb23/journaux. Les outils de Blender s'enchaînent dans un seul Blender : une seule attente dans la file de la machine.
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gb23
export LIMITE=${LIMITE:-7200} ATLAS=${ATLAS:-4096}; C="$FD/../chaine.sh"; L="$TR/journaux"; E="$FD/outils/enchaine.py"; PJ="$TR/projet"; Q=" ${*:-tout} "; [[ $Q == *" tout "* ]] && Q=" construit vues textures modele "
export PATH="$PATH:/c/Windows/System32"
sans_jeu() { local dit=; while tasklist //FI "IMAGENAME eq FlightSimulator2024.exe" 2>/dev/null | grep -qi flightsim; do [ -n "$dit" ] || { echo "le jeu tourne : aucun calcul sur la carte graphique avant sa fermeture"; dit=1; }; sleep 12; done; }
enchaine() { bl "$E" "$L" "$@" | tee "$L/enchaine.log" | cut -c1-300; grep -q "^FIN enchaine" "$L/enchaine.log"; }
export_controle() {      # reprise après export et contrôles, en Python seul
  grep -E "LOD[0-9] :|^seuil|sommets ramenés" "$L/exporte.log" | cut -c1-300
  rm -rf "$TR/ensemble/model_brut"; cp -r "$PJ/model" "$TR/ensemble/model_brut"      # copie avant reprise, pour le contrôle commun
  "$PY" -X utf8 -B "$CO/verifier_famille.py" "$TR/ensemble/model_brut" > "$L/verifie_brut.log" 2>&1; echo "contrôle commun, fichier brut : $(tail -1 "$L/verifie_brut.log" | cut -c1-200)"
  "$PY" -X utf8 -B "$FD/outils/apres_export.py" "$PJ/model" || return 1
  for v in verifier_gb23 verifier_cable verifier_pente verifier_clics verifier_niveaux; do "$PY" -X utf8 -B "$FD/outils/$v.py" "$PJ/model" > "$L/$v.log" 2>&1; echo "$v : $(tail -1 "$L/$v.log")"; grep -E "ECHEC" "$L/$v.log" | cut -c1-240; done
}
for q in $Q; do echo "== $q $(date +%H:%M:%S)"; case $q in
  construit) bash "$C" gb23 dessine; bash "$C" gb23 construit 3 || exit 1;;
  vues) rm -f "$TR/cache"/visibles_gb23*.npz
    enchaine finit "$CO/finaliser.py" "$TR" "$PJ" --- faces env:VIS_PART=0/1 etc:PART "$CO/exporter.py" "$PJ" "$TR/cache" --- reunit etc:REUNI argv:nu "$W/essais/reunit_visibles.py" "$TR/cache/visibles_gb23.npz" 1 --- exporte "etc:sommets ramenés" "$FD/outils/exporter_gb23.py" "$PJ" "$TR/cache" || exit 1
    tail -1 "$L/reunit.log"; export_controle || exit 1;;
  textures) sans_jeu
    enchaine construire_vu "etc:aires :" "$FD/outils/construire_vu.py" "$TR" pieces="$TR/modules" --- cuit_tout "etc:cuisson finie" "$CO/cuire.py" "$TR" || exit 1
    grep -E "aires|px/in|atlas" "$L/construire_vu.log" | cut -c1-300; tail -1 "$L/cuit_tout.log"; bash "$C" gb23 peint || exit 1; bash "$C" gb23 etiquettes || exit 1;;
  modele) enchaine finit "$CO/finaliser.py" "$TR" "$PJ" --- exporte "etc:sommets ramenés" "$FD/outils/exporter_gb23.py" "$PJ" "$TR/cache" --- a_plat "$FD/outils/a_plat.py" "$PJ/TBM960_GROUPE_PARC.blend" "$TR/ensemble/textures.blend" || exit 1
    export_controle || exit 1;;
  *) echo "étape inconnue : $q"; exit 1;;
esac; done
echo "FIN tout.sh $(date +%H:%M:%S)"
