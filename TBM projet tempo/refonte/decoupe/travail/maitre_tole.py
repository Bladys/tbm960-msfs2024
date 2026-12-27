# maitre d'essai avec les joints et les rivets de refonte/essais/tole/essai.blend (planches H et N) ; ne touche a aucun fichier de la chaine
import bpy, os, sys
A = sys.argv[sys.argv.index("--") + 1:]; SRC, TOLE, DST, TEX = A; sys.path.insert(0, os.environ["SF"]); sys.dont_write_bytecode = True
import msfs, jeux_fus as JF
msfs.active()
bpy.ops.wm.open_mainfile(filepath=SRC)
with bpy.data.libraries.load(TOLE) as (d, v): v.objects = [n for n in d.objects if n.startswith("TOLE_")]
M = {}
for l, n, c in (("H", "TBM960_TOLE", 0.0), ("N", "TBM960_TOLE_NOIRE", 1.0)):
    M[l] = u = msfs.materiau(n, "msfs_decal", TEX, *JF.TOLE, ombre=False); u.msfs_alpha_mode = "BLEND"
modele = next(o for o in bpy.data.objects if o.type == "MESH" and o.get("os") == "FUSELAGE" and o.get("atlas") == "A")
for o in v.objects:
    bpy.context.scene.collection.objects.link(o) if o.name not in bpy.context.scene.collection.objects else None
    for k in modele.keys():
        if k not in ("_RNA_UI",) and not k.startswith("cycles"): o[k] = modele[k]
    o["atlas"] = "H" if "JOINT" in o.name else "N"; o.data.materials.clear(); o.data.materials.append(M[o["atlas"]]); c = [min(x.co[i] for x in o.data.vertices) for i in range(3)], [max(x.co[i] for x in o.data.vertices) for i in range(3)]
    print("ajoute", o.name, len(o.data.polygons), "faces", dict(o.items()), [[round(x, 2) for x in y] for y in c])
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True); print("ecrit", DST)
