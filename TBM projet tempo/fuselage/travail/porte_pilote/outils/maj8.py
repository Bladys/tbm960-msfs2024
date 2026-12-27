from rempl import rempl
rempl("35_charnieres.py", [('''    for nom, q in plaques: L.append(dict(p=T.tole("PP_BRAS_PLAQUE_" + nom, K, q, d0=.012, d1=.045, maille=(1.2, 2.0), biseau=.015, fin="fuselage_ext", fin_dos="peinture_noire", fin_chant="fuselage_ext", bord=(1.0, 1.6)), nom="PP_BRAS_PLAQUE_" + nom, os_=PP, atlas="D", densite=1.3, eclate=(16, 0, 6), ref="[M] hf_pilote", libelle="Plaque peinte du bras de charnière %s, qui ferme sa poche" % ("haut" if nom == "HAUTE" else "bas")))''',
 '''    o = [T.tole("PP_BRAS_PLAQUE_" + nom, K, q, d0=.012, d1=.045, maille=(1.2, 2.0), biseau=.015, fin="fuselage_ext", fin_dos="peinture_noire", fin_chant="fuselage_ext", bord=(1.0, 1.6)) for nom, q in plaques]
    L.append(dict(p=unis(o), nom="PP_BRAS_PLAQUES", os_=PP, atlas="D", densite=1.3, eclate=(16, 0, 6), ref="[M] hf_pilote", libelle="Plaques peintes des deux bras de charnière, qui ferment leurs poches"))'''),
 ("def charnieres():\n", '''def unis(O):
    """reunit des objets Blender (toles) dans le premier"""
    import bpy
    for q in O:
        if not q.users_collection: bpy.context.scene.collection.objects.link(q)
    with bpy.context.temp_override(active_object=O[0], object=O[0], selected_objects=O, selected_editable_objects=O): bpy.ops.object.join()
    return O[0]


def charnieres():
''')])
