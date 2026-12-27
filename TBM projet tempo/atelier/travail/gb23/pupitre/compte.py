# triangles par objet du pupitre : blender --background --python compte.py -- <fichier.blend>
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.environ.get("CO", ""))
A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[1])
import chemin, file_attente, bpy
bpy.ops.wm.open_mainfile(filepath=A[0]); L = []
for o in bpy.data.objects:
    if o.type == "MESH" and (o.name.startswith("PUP_") or o.name.startswith("ETIQUETTE_")): o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name))
for n, k in sorted(L, reverse=True): print("TRI %5d %s" % (n, k))
print("TRI", sum(n for n, k in L), "en", len(L), "objets")
