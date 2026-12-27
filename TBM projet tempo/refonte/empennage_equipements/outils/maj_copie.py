# -*- coding: utf-8 -*-
"""met la copie isolée des sources au niveau du dossier partagé, sauf mes fichiers en cours.  maj_copie.py <partagé> <copie> nom,nom (à garder)"""
import os, sys, shutil, filecmp
a, b, garde = sys.argv[1], sys.argv[2], set(sys.argv[3].split(",")); n = []
for f in sorted(os.listdir(a)):
    p, q = os.path.join(a, f), os.path.join(b, f)
    if not os.path.isfile(p) or f in garde or f.endswith((".pyc", ".avant", ".neuf.py", ".tmp")): continue
    if not os.path.exists(q) or os.path.getsize(p) != os.path.getsize(q) or not filecmp.cmp(p, q, shallow=False): shutil.copy2(p, q + ".neuf"); os.replace(q + ".neuf", q); n.append(f)
print(len(n), "fichiers mis à jour :", " ".join(n))
