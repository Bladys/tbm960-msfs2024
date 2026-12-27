#!/bin/bash
# cuissons de l'interieur dans refonte/porte6/montage : une lettre apres l'autre, chacune son journal. usage : cuissons.sh C G S
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; P="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/montage/fus"; W="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; mkdir -p "$W/porte6/montage/journaux" "$P/faits"; export LIMITE=2700 ATLAS=4096 PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1; n=0
for l in "$@"; do rm -f "$P/faits/cuit_$l"; bl "$SF/cuire_fus.py" "$P" $l > "$W/porte6/montage/journaux/cuit_$l.txt" 2>&1
if grep -q "^cuisson finie" "$W/porte6/montage/journaux/cuit_$l.txt" && ! grep -q "Traceback\|out of memory" "$W/porte6/montage/journaux/cuit_$l.txt"; then echo 4096 > "$P/faits/cuit_$l"; echo "$l $(grep "^cuisson finie" "$W/porte6/montage/journaux/cuit_$l.txt") $(date +%H:%M)"; else echo "ECHEC $l"; grep -i "error\|memory" "$W/porte6/montage/journaux/cuit_$l.txt" | tail -3; n=1; fi; done; exit $n
