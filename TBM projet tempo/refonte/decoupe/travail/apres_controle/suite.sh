#!/bin/bash
# export et preuves avec le mouvement d'avant (voir exporte_ancien_mouvement.py)
Z="H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/travail/apres_controle"; cd "H:/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=9000
bl "$Z/exporte_ancien_mouvement.py" "$J" "$A/cache_fus" > "$Z/export3.log" 2>&1; grep "Traceback\|Error" "$Z/export3.log" | head -5; cp "$Z/export3.log" "$A/journaux/f_exporte.log"; echo "export $(date +%H:%M)"
"$PY" -X utf8 -B "$Z/verifie_ancien_mouvement.py" > refonte/decoupe/journaux/verifie.log 2>&1; grep "ECHEC\|RESULTAT" refonte/decoupe/journaux/verifie.log; grep -q "RESULTAT : tout est conforme" refonte/decoupe/journaux/verifie.log || exit 1
bash refonte/decoupe/tout.sh paquet
