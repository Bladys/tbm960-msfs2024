# copie du source commun vers le banc : tout sauf mes deux fichiers corriges et le fuselage
import os, shutil, filecmp
a = "refonte/avion/src"; b = "refonte/tuyaux/banc/avion/src"
for d, _, F in os.walk(a):
    if "__pycache__" in d or "fuselage" in d: continue
    for f in F:
        p = os.path.join(d, f); q = os.path.join(b, os.path.relpath(p, a))
        if f in ("pieces_alentour.py", "decors.py") or f.endswith(".tuyaux_neuf"): continue
        if not os.path.exists(q) or not filecmp.cmp(p, q, shallow=False): os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copy2(p, q); print("copie", f)
