# nez2 : occlusion T refaite, peinture, assemblage, faces cachees, export, verificateur
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
export ATLAS=4096; cd "$SP/nez2"; S="$W/nez2/src"; T="$W/nez2/travail"; J="$W/nez2/projet"; E=${1:-abcdef}
if [[ $E == *a* ]]; then "$B52" $O --python "$S/cuire_train.py" -- "$T" T AO < /dev/null > travail/n_cuire.log 2>&1; grep -E "Error|Traceback" travail/n_cuire.log; tail -2 travail/n_cuire.log | cut -c1-200; echo CUIT $(date +%H:%M:%S); fi
if [[ $E == *b* ]]; then "$PY" -X utf8 -B "$S/peindre_train.py" "$T" "$J/texture" TSR 2>&1 | tail -4; echo PEINT $(date +%H:%M:%S); fi
if [[ $E == *c* ]]; then "$B52" $O --python "$S/finaliser_train.py" -- "$T" "$J" < /dev/null > travail/n_finaliser.log 2>&1; grep -E "Error|Traceback" travail/n_finaliser.log; tail -4 travail/n_finaliser.log | cut -c1-300; echo FINALISE $(date +%H:%M:%S); fi
if [[ $E == *d* ]]; then mkdir -p cache_train; bash "$SP/essais/faces_cachees.sh" 3 "$S/exporter_train.py" "$J" "$W/nez2/cache_train" visibles_cache_train.npz > travail/n_cachees.log 2>&1; tail -3 travail/n_cachees.log | cut -c1-240; echo CACHEES $(date +%H:%M:%S); fi
if [[ $E == *e* ]]; then "$B52" $O --python "$S/exporter_train.py" -- "$J" "$W/nez2/cache_train" < /dev/null > travail/n_export.log 2>&1; grep -E "LOD|triangles|Error|Traceback" travail/n_export.log | tail -14 | cut -c1-240; echo EXPORTE $(date +%H:%M:%S); fi
if [[ $E == *f* ]]; then "$PY" -X utf8 -B "$S/verifier_export_train.py" "$J/model" > travail/n_verif.log 2>&1; grep -v "^ *OK" travail/n_verif.log | tail -25 | cut -c1-240; echo VERIFIE $(date +%H:%M:%S); fi
