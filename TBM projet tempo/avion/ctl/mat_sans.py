import bpy, sys, re, collections
A = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=A[0])
t = open(A[1], encoding="utf-8").read()
R = collections.defaultdict(set)
for o in bpy.data.objects:
    if o.type != "MESH": continue
    for i, s in enumerate(o.material_slots):
        m = s.material
        if not m: print("MATSANS vide", o.name, i); continue
        if m.name.startswith("decor_"): continue
        if not re.search(r"[\"']?%s[\"']?\s*[:=]" % re.escape(m.name), t): R[m.name].add((o.name, o.get("atlas"), sum(p.material_index == i for p in o.data.polygons)))
for k, v in R.items(): print("MATSANS", k, sorted(v)[:8])
print("MATSANS fin", len(bpy.data.materials))
