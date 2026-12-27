# bl compte.py <avant.blend> <apres.blend> <sortie.json> : triangles par piece de ma zone
import bpy, sys, json
A = sys.argv[sys.argv.index("--") + 1:]; R = {}
for k, f in (("avant", A[0]), ("apres", A[1])):
    bpy.ops.wm.open_mainfile(filepath=f, load_ui=False); R[k] = {o.name: [sum(len(p.vertices) - 2 for p in o.data.polygons), str(o.get("atlas") or next((m.name for m in o.data.materials if m), ""))] for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith(("PEAU_", "KARMAN_", "VITRE_", "IMMAT_"))}
json.dump(R, open(A[2], "w", encoding="utf8"), indent=0)
g = lambda n: "peau" if n.startswith("PEAU") else "karman" if n.startswith("KARMAN") else "immat" if n.startswith("IMMAT") else "vitrage"
for z in ("peau", "karman", "vitrage", "immat"):
    a, b = ({n: v for n, v in R[k].items() if g(n) == z} for k in ("avant", "apres")); print("COMPTE", z, "avant", sum(v[0] for v in a.values()), "apres", sum(v[0] for v in b.values()))
    for n in sorted(set(a) | set(b)): print("  C", n, a.get(n, ["-"])[0], "->", b.get(n, ["-"])[0], b.get(n, a.get(n))[1])
