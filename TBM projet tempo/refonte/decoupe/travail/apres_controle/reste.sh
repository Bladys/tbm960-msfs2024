#!/bin/bash
# les etapes de tout.sh que l'echec de `collisions` (TBM960_POSTE.xml, change par une autre equipe) a empechees : memes lignes, memes journaux
cd "H:/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; D=refonte/decoupe
eval "$(sed -n '/^cd "\$(cygpath/,/^melanges()/p' $D/tout.sh | sed 's/DE=\${1:-tout}/DE=preuves/')"
etape niveau1_de_pres "" "${P[@]}" $D/niveau1_de_pres.py "$VIEUX" "$J/model"
etape images_13m "" "${P[@]}" $D/images_13m.py "$VIEUX" "$J/model" moyen "$W/$D/avant_apres_13m.png"
etape trous_3_ouvert "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 3
etape trous_4_ferme "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 4 etat=ferme
melanges
