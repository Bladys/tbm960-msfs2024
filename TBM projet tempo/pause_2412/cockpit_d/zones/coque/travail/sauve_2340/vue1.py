import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail")
from monte import *
vide(); d, I = charge(); objets(d, I, "b", "BAS"); MA.habille(); print(sum(tris(o) for o in coll("BAS").objects), "triangles")
RE.prepare("jour", ech=40, taille=(1600, 1000)); S = bpy.context.scene; bpy.context.scene.cycles.device = "CPU"
a = bpy.data.lights.new("rendu_amb", "AREA"); a.size = .9; a.energy = 9; o = bpy.data.objects.new("rendu_amb", a); S.collection.objects.link(o); o.location = R.h_vers_blender((0, 30, -140)).tolist()
RE.oeil(Z + "sortie/images/etape1_oeil.png", cap=6, site=-9, champ=88)
RE._camera((-4, 21, -150), (3, 14.5, -112), 92, d_lum=.7); RE.fait(Z + "sortie/images/etape1_ensemble.png")
