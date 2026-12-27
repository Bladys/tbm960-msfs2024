# relecture independante par l'importeur glTF de Blender (Khronos) : volumes presents, parents, fermeture, positions
import bpy, sys, os, json
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; E = "H:/TBM 980/TBM 960/TBM projet tempo/collisions/essai/"
for f in A:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    r = bpy.ops.import_scene.gltf(filepath=E + f + ".gltf"); j = json.load(open(E + f + ".gltf", encoding="utf-8")); L = [o for o in bpy.data.objects if o.name.startswith("TBM960_COL_")]
    print("LU", f, r, "objets", len(bpy.data.objects), "noeuds", len(j["nodes"]), "volumes", len(L), "attendus", sum(n["name"].startswith("TBM960_COL_") for n in j["nodes"]))
    for o in L:
        import bmesh
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); ouv = sum(1 for e in b.edges if len(e.link_faces) % 2); v = b.calc_volume(signed=True); W = np.array([(o.matrix_world @ x.co)[:] for x in b.verts]) / .0254; b.free()
        print("   %-32s sous %-22s %5d triangles, aretes ouvertes %d, volume %+.4f m3, boite pouces x %.1f %.1f  z %.1f %.1f  y %.1f %.1f, matiere %s" % (o.name, o.parent.name if o.parent else None, len(o.data.polygons), ouv, v, *[q for k in range(3) for q in (W[:, k].min(), W[:, k].max())], o.data.materials[0].name))
