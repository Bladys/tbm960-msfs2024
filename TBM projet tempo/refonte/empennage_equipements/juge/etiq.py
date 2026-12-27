# Lecture seule : etiquettes presentes dans un .blend.
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
L = sorted(o.name for o in bpy.data.objects if o.name.startswith("ETIQUETTE_"))
print("ETIQUETTES", len(L), L)
for o in bpy.data.objects:
    if o.name.startswith(("ETIQUETTE_KEEP", "ETIQUETTE_NUMERO", "ETIQUETTE_POINT", "ETIQUETTE_CRIC")):
        c = np.array([o.matrix_world @ v.co for v in o.data.vertices]); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
        print(o.name, o.get("module", ""), np.round(c.min(0), 1), np.round(c.max(0), 1))
