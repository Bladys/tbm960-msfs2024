import bpy
bpy.ops.wm.open_mainfile(filepath="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/parois/modules/mod_porte_pilote.blend",load_ui=False)
for n in ("PP6_PARE_BRISE_G","PP6_PARE_BRISE_D","PP6_MONTANT_D","PP_VOYANTS_BAGUES","PP_SEUIL"):
    o=bpy.data.objects.get(n); print("PLANCHE",n,o and o.get("atlas"))
