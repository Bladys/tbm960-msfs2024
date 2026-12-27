# bl casq.py : essai de retouche_casquette sur la coque de l'equipe poste ; ecrit sortie/casquette_porte.blend et corr/casq.npz
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"src/travail_porte/corr/neuf",T+"src"]
import bpy, numpy as np, pieces6_porte as M
bpy.ops.wm.open_mainfile(filepath=T+"src/poste/coque/sortie/coque_plafond.blend"); o=bpy.data.objects["COQ_CASQUETTE"]; print([a.name+":"+a.domain+":"+a.data_type for a in o.data.attributes],list(o.data.keys()))
print("casquette : triangles avant, apres, retires",M.retouche_casquette(o)); print([a.name+":"+a.domain for a in o.data.attributes],o.data.validate(verbose=False))
for x in list(bpy.data.objects):
    if x.name!="COQ_CASQUETTE": bpy.data.objects.remove(x)
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=T+"sortie/casquette_porte.blend",compress=True,copy=True)
