import sys, bpy, collections
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
for o in sorted(bpy.data.objects, key=lambda o:o.name):
    if o.type!="MESH" or not o.name.startswith("KARMAN"): continue
    me=o.data; c=collections.Counter()
    at=[a.name for a in me.attributes if a.domain=="FACE"]
    fi=me.attributes.get("finition") or me.attributes.get("fin")
    for p in me.polygons:
        k=me.materials[p.material_index].name if me.materials else "-"
        c[k]+=len(p.vertices)-2
    print("CPT",o.name,sum(c.values()),dict(c.most_common(8)),at[:6])
