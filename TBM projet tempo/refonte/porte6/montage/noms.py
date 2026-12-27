import bpy,json,glob
for f in sorted(glob.glob("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/montage/modules/mod_*.json")):
    with bpy.data.libraries.load(f[:-5]+".blend",link=False) as (s,d): A=set(s.objects)
    o=set(json.load(open(f,encoding="utf-8"))["ordre"]); print("NOMS",f[-22:],"manquent",sorted(o-A),"en trop",sorted(A-o)[:12])
