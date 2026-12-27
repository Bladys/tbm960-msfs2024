import bpy, json, sys
for z in ("planche_cotes","planche_centre","console","plafond","volants"):
    bpy.ops.wm.open_mainfile(filepath="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/%s/sortie/%s_bas.blend"%(z,z)); N={}
    for m in bpy.data.meshes:
        if "finitions" not in m or "fin" not in m.attributes: N["(sans)"]=N.get("(sans)",0)+len(m.polygons); continue
        L=[v for v,_ in json.loads(m["finitions"])]
        for p,q in zip(m.polygons,m.attributes["fin"].data): N[L[q.value]]=N.get(L[q.value],0)+p.area*1e4
    print("ZONE",z,{k:round(v,1) for k,v in sorted(N.items(),key=lambda x:-x[1])[:14]})
