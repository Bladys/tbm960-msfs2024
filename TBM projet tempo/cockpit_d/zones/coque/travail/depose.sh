#!/bin/bash
# depose.sh : copie l'essai 4096 approuve vers sortie/ ; coque_bas.blend en dernier (integration part de lui)
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail" || exit 1
S=../sortie; for s in ALBD COMP NORM; do cp essai/texture/CKP_COQUE_$s.png $S/texture/ || exit 1; done
cp essai/coque_haut.blend $S/ && cp uv_essai.npz uv.npz && cp nappes_essai.npz nappes_fige.npz && cp essai/coque_bas.blend $S/coque_bas.blend && ls -la --time-style=+%H:%M $S $S/texture
