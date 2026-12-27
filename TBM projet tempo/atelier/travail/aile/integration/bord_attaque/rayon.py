# rayon.py <blend> [avec=<blend>] : premier objet touché d'en haut au-dessus de la bande antidérapante
import sys, os
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import bpy, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, os.environ["FDW"]); import cotes_aile as G
bpy.ops.wm.open_mainfile(filepath=a[0])
for f in a[1:]:
    with bpy.data.libraries.load(f) as (s, d): d.objects = s.objects
    for o in d.objects:
        if o and o.type == "MESH" and not o.users_collection: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); IN = .0254; R = {}
for x in np.arange(29.0, 48.0, .5):
    l = []
    for z in np.arange(-133.0, -146.0, -.5):
        ok, p, n, i, o, M = bpy.context.scene.ray_cast(dg, Vector((x * IN, -z * IN, 1.0)), Vector((0, 0, -1))); y = p[2] / IN; yt = float(np.ravel(G.y_haut(np.array([max(x, 29.63)]), np.array([z])))[0]) if ok else 0; R.setdefault(o.name if ok else "-", []).append((round(float(x), 1), round(float(z), 1), round(y - yt, 3)))
for n, l in R.items(): e = np.array(l); print(n, len(l), "x %.1f..%.1f a %.1f..%.1f hauteur %.3f..%.3f" % (e[:, 0].min(), e[:, 0].max(), e[:, 1].min(), e[:, 1].max(), e[:, 2].min(), e[:, 2].max()))
