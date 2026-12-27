# aretes ouvertes d'un objet : blender --background coffre.blend --python bords.py -- NOM
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src"))
import file_attente
import bpy, numpy as np
from collections import Counter
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for nom in A[1:]:
    o = bpy.data.objects.get(nom)
    if o is None: print("ABSENT", nom); continue
    C = Counter(tuple(sorted(e)) for p in o.data.polygons for e in p.edge_keys); B = [e for e, n in C.items() if n != 2]; V = np.array([v.co for v in o.data.vertices]); P = np.array([(V[a] + V[b]) / 2 for a, b in B]); print("BORDS", nom, len(B), Counter(C.values())); print(np.round(P, 3).tolist()[:40]); print("boite", np.round(V.min(0), 3), np.round(V.max(0), 3))
