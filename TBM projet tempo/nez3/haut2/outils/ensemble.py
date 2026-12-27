"""Assemble le train : corps, phare, bas, roue de base0.blend + mes quatre modules d'un autre fichier.
blender --background --python ensemble.py -- <base.blend> <lot.blend> <sortie.blend>"""
import sys, bpy
BASE, LOT, OUT = sys.argv[sys.argv.index("--") + 1:][:3]; MIENS = ("verin", "direction", "trappes", "soute")
bpy.ops.wm.open_mainfile(filepath=BASE); SC = bpy.context.scene
with bpy.data.libraries.load(LOT, link=False) as (a, b): b.objects = list(a.objects)
new = [o for o in b.objects if o is not None and "os" in o]; mods = {o["module"] for o in new}
for o in [o for o in SC.objects if "os" in o and o.get("module") in mods]: 
    n = o.name; o.name = "VIEUX_" + n; bpy.data.objects.remove(o)
c = bpy.data.collections.get("TRAIN") or SC.collection
for o in new:
    c.objects.link(o); o.name = o.name.split(".00")[0]
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("ENSEMBLE", len(new), "objets de", sorted(mods), "->", OUT)
