. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
U="$TR/integration/controle_mecanique"; E="$TR/controle1/ens0.blend"; c=$1
for s in "" "volet:1,aileron:15,tab:14" "volet:1,aileron:-20" "train:.45" "train:1" "amorti:.8"; do
  echo "##### cote=$c etat=$s"; bl "$CO/perce.py" "$E" vues=toutes etat="$s" cote=$c avec="$FD/references/avion.blend" seuil=1 | grep -E "VUE|RESULTAT"
done
