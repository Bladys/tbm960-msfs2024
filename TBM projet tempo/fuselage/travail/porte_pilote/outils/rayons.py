"""blender ... --python rayons.py -- fichier.blend rayons.npz [motifs separes par des virgules, prefixe - pour exclure] : pour chaque rayon (o, d) de l'npz (repere H, pouces), premier objet touche ; ecrit hits.npz (t, nom, p)"""
import sys, bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import geo
z = np.load(a[1]); m = a[2].split(",") if len(a) > 2 else []; oui, non = [x for x in m if not x.startswith("-")], [x[1:] for x in m if x.startswith("-")]
V, F, N = [], [], []; k = 0; VB = np.array(geo.VB)[:3, :3] if hasattr(geo, "VB") else None
for o in bpy.data.objects:
    if o.type != "MESH" or (oui and not any(o.name.startswith(x) for x in oui)) or any(o.name.startswith(x) for x in non): continue
    M = o.matrix_world; v = [M @ x.co for x in o.data.vertices]; V += v
    for p in o.data.polygons: F.append([k + i for i in p.vertices]); N.append(o.name)
    k += len(v)
print("objets", len(set(N)), "faces", len(F)); T = BVHTree.FromPolygons(V, F)
I_ = np.linalg.inv(np.array(z["VB3"])); s = float(z["IN"]); R = []
for o, d in zip(z["o"], z["d"]):
    O, D = Vector((z["VB3"] @ o) * s), Vector(z["VB3"] @ d).normalized(); h = T.ray_cast(O, D); R.append((h[3] / s, N[h[2]], (I_ @ np.array(h[0]) / s)) if h[0] is not None else (np.nan, "", np.full(3, np.nan)))
np.savez(a[1].replace(".npz", "_h.npz"), t=np.array([r[0] for r in R]), nom=np.array([r[1] for r in R]), p=np.array([r[2] for r in R])); print("fait", len(R))
