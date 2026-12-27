#!/bin/bash
# essai de l'option repart sur des modules inchanges : le masque doit sortir identique
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; W="H:/TBM 980/TBM 960/TBM projet tempo/refonte"
LIMITE=1500 bl refonte/outils/faces_vues.py "$W/assemblage/fus/modules" "$W/assemblage/essai_repart.npz" repart="$W/assemblage/fus/vues.npz" > refonte/assemblage/journaux/essai_repart.txt 2>&1; echo "code $?"
venv/Scripts/python.exe - <<'P'
import numpy as np
a=np.load("refonte/assemblage/fus/vues.npz",allow_pickle=True); b=np.load("refonte/assemblage/essai_repart.npz",allow_pickle=True)
print(len(a.files),len(b.files),"cles differentes",set(a.files)^set(b.files)); d=[k for k in a.files if k in b.files and not np.array_equal(a[k],b[k])]; print("valeurs differentes",len(d),d[:10])
P
