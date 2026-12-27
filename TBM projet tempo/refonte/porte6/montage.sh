#!/bin/bash
# montage d'essai de l'interieur du 26/12 : construit les modules a part (refonte/porte6/montage/modules), sans toucher a l'assemblage de la copie 5
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; P="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; D="$P/porte6/montage/fus/modules"; mkdir -p "$D"; export LIMITE=1500 PYTHONDONTWRITEBYTECODE=1
for m in "$@"; do ( bl "$P/avion/src/fuselage/construire_fus.py" "$P/porte6/montage/fus" "module=$m" "dans=$D" brut > "$D/mod_$m.log" 2>&1; echo "$m : $(grep -E '^module |^range ' "$D/mod_$m.log" | tr '\n' ' ' | cut -c1-200)$(grep -E 'Error|Traceback' "$D/mod_$m.log" | tail -2 | cut -c1-300)" ) & done; wait
