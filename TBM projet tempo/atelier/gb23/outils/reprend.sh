# Après l'export : copie du fichier brut et contrôle commun, reprise (sol en pente, os, boîtes), puis tous les contrôles. Python seul.
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gb23
PJ="$TR/projet"; L="$TR/journaux/final"; mkdir -p "$L"; rm -rf "$TR/ensemble/model_brut"; cp -r "$PJ/model" "$TR/ensemble/model_brut"
"$PY" -X utf8 -B "$CO/verifier_famille.py" "$TR/ensemble/model_brut" > "$L/verifie_brut.log" 2>&1; echo "contrôle commun, fichier brut : $(tail -1 "$L/verifie_brut.log" | cut -c1-200)"
"$PY" -X utf8 -B "$FD/outils/apres_export.py" "$PJ/model" || exit 1
for v in verifier_gb23 verifier_cable verifier_pente verifier_clics verifier_niveaux; do "$PY" -X utf8 -B "$FD/outils/$v.py" "$PJ/model" > "$L/$v.log" 2>&1; echo "$v : $(tail -1 "$L/$v.log")"; grep -E "ECHEC" "$L/$v.log" | cut -c1-240; done
exit 0
