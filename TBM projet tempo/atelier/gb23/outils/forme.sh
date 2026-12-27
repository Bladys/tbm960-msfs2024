# Dans un seul Blender : modules changés, réunion, contrôles de forme, fichier fini, faces jamais vues, export d'essai (textures du moment). usage : bash forme.sh [module ...]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gb23
export LIMITE=7200 ATLAS=1024; J="$TR/journaux/forme"; mkdir -p "$J"; E="$TR/ensemble/ens0.blend"; PJ="$TR/projet"; S=(); rm -f "$TR/cache"/visibles_gb23*.npz
for m in "$@"; do S+=(module_$m "$CO/construire.py" "$TR" module=$m dans="$TR/modules" brut ---); done
S+=(ens0 "$CO/construire.py" "$TR/ensemble" brut pieces="$TR/modules" nom=ens0.blend --- -flotte "$FD/outils/flotte.py" "$E" --- -collisions "$CO/collisions.py" "$E" etats=tout min=.04 fixes=1 --- -croise "$CO/croise.py" "$E" etats=tout fixes=1 --- -coplanaires "$TR/cable/coplanaires.py" "$E")
for m in carrosserie chassis moteur pupitre cable; do S+=(--- -controle_$m "$CO/controle.py" "$E" $m); done
S+=(--- ens1 "$CO/construire.py" "$TR" pieces="$TR/modules" --- finit "$CO/finaliser.py" "$TR" "$PJ" --- faces env:VIS_PART=0/1 etc:PART "$CO/exporter.py" "$PJ" "$TR/cache" --- reunit etc:REUNI argv:nu "$W/essais/reunit_visibles.py" "$TR/cache/visibles_gb23.npz" 1 --- exporte "etc:sommets ramenés" "$FD/outils/exporter_gb23.py" "$PJ" "$TR/cache" --- -perce "$CO/perce.py" "$E" vues=toutes)
bl "$FD/outils/enchaine.py" "$J" "${S[@]}" | tee "$J/chaine.txt"; grep -q "exporte : \(fini\|sorti\)" "$J/chaine.txt" || { echo "FIN forme : ARRET"; exit 1; }
cp "$J/exporte.log" "$TR/journaux/exporte.log" 2>/dev/null
"$PY" -X utf8 -B "$FD/outils/apres_export.py" "$PJ/model" && for v in verifier_gb23 verifier_cable verifier_pente verifier_clics verifier_niveaux; do "$PY" -X utf8 -B "$FD/outils/$v.py" "$PJ/model" > "$J/$v.log" 2>&1; echo "$v : $(tail -1 "$J/$v.log")"; done
echo "FIN forme $(date +%H:%M:%S)"
