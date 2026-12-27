# remplace.py -- <sortie.blend> <train.blend> <module.blend> <module> : met les pieces d'un module reconstruit seul a la place des anciennes dans un train complet
import sys, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[1]); V = [o for o in bpy.data.objects if o.get("module") == A[3]]; C = V[0].users_collection[0]; n0 = len(V)
for o in V: bpy.data.objects.remove(o, do_unlink=True)
for m in [m for m in bpy.data.meshes if not m.users]: bpy.data.meshes.remove(m)
with bpy.data.libraries.load(A[2], link=False) as (a, b): b.objects = list(a.objects)
n = 0
for o in b.objects:
    if o is None: continue
    if o.type != "MESH" or o.get("module") != A[3]: bpy.data.objects.remove(o, do_unlink=True); continue
    C.objects.link(o); n += 1
    for s in o.material_slots:
        k = s.material and bpy.data.materials.get(s.material.name.split(".")[0])
        if k: s.material = k
print("REMPLACE", A[3], n0, "->", n, "objets ; doublons :", [o.name for o in bpy.data.objects if "." in o.name][:8]); bpy.ops.wm.save_as_mainfile(filepath=A[0], check_existing=False)
