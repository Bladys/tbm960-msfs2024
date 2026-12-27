# etape nez2 : cuisson I, peinture K et I, assemblage, faces cachees, export du capot et du moteur, controle
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
cd "$SP/nez2"; S="$W/nez2/src"; T="$W/nez2/travail_m"; J="$W/nez2/projet"; export ATLAS=${ATLAS:-4096}
case $1 in *c*) timeout 3000 "$B52" $O --python "$S/cuire_moteur.py" -- "$T" I < /dev/null > travail_m/cuire_I.log 2>&1; grep -E "Error|Traceback" travail_m/cuire_I.log; echo CUIT $(date +%H:%M:%S);; esac
case $1 in *p*) for l in K I; do "$PY" -X utf8 -B "$S/peindre_moteur.py" "$T" "$J/texture" $l 2>&1 | tail -2; done; echo PEINT $(date +%H:%M:%S);; esac
case $1 in *f*) timeout 900 "$B52" $O --python "$S/finaliser_moteur.py" -- "$T" "$J" < /dev/null 2>&1 | grep -v "^00:" | tail -6; echo FINALISE $(date +%H:%M:%S);; esac
cd "$P"
