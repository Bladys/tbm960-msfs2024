import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/coque/sortie/coque_plafond.blend"); me=bpy.data.objects["COQ_CASQUETTE"].data
s=[tuple(sorted(p.vertices)) for p in me.polygons]; print("casq polys",len(s),"distincts",len(set(s)), "ecrases",sum(len(set(x))!=len(x) for x in s)); print("casq validate origine",me.validate(verbose=False),len(me.polygons))
