# exports d'essai des modeles actuels, dans refonte/raccords/essai/projet seulement. usage : bash exports_essai.sh train moteur helice aile cales
export LIMITE=2400
for x in "$@"; do
  case $x in
    aile|cales) . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/atelier/env.sh" $x; D="$W/refonte/raccords/essai"; s="$CO/exporter.py"; a=("$D/projet" "$D/cache_$x");;
    *) . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; D="$W/refonte/raccords/essai"; case $x in train) s="$S/exporter_train.py"; a=("$D/projet" "$D/cache_train");; moteur) s="$S/exporter_moteur.py"; a=("$D/projet" "$D/cache_moteur");; helice) s="$S/exporter.py"; a=("$D/projet");; esac;;
  esac
  t=$(date +%s); bl "$s" "${a[@]}" > "$SP/refonte/raccords/essai/journaux/export_$x.log" 2>&1; echo "$x code ${PIPESTATUS[0]} $(($(date +%s) - t)) s $(date +%H:%M:%S)" | tee -a "$SP/refonte/raccords/essai/journaux/exports.txt"
done
