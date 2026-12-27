exec(open("travail/pose_grains.py",encoding="utf-8").read().split('R("jeu.py"')[0])
R("atelier.py",[('COMMUNES = ("CKP_GRAVURES", "CKP_VOYANTS", "CKP_VERRE") + ECRANS;','PLAQUE = "TBM960_IMMAT_POSTE"; ECRANS += (PLAQUE,); COMMUNES = ("CKP_GRAVURES", "CKP_VOYANTS", "CKP_VERRE") + ECRANS;')])
R("jeu.py",[
('    elif nom.startswith("TBM960_ECRAN"): b.update(',
 '    elif nom == "TBM960_IMMAT_POSTE": b.update(alphaMode="BLEND", extensions={"ASOBO_material_geometry_decal": {"mode": "default", "normalBlendFactor": 0, "emissiveBlendFactor": 0, "occlusionBlendFactor": 0, "decalChan0": True, "decalChan1": False, "decalChan2": True}, "ASOBO_material_shadow_options": {"noCastShadow": True}}, pbrMetallicRoughness={"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": .5})      # le jeu y ecrit l\'immatriculation du joueur (reglages d\'integration, 25/12)\n    elif nom.startswith("TBM960_ECRAN"): b.update('),
('def tout(Z, niveaux=(0, 1, 2, 3, 4)):\n',
'''def sans_arriere(O):
    """Le volume provisoire de la coque (derriere a = -152,35) ne part pas dans le jeu : la vraie cabine est dans le fuselage. Rend de quoi remettre les formes : il sert encore d'ecran a l'ombre d'ensemble."""
    import bmesh; k, avant = 0, []
    for o in O:
        me = o.data
        if "finitions" not in me or "fin" not in me.attributes: continue
        L = [str(v or "") for v, _ in json.loads(me["finitions"])]; b = bmesh.new(); b.from_mesh(me); c = b.faces.layers.int["fin"]; M = o.matrix_world.copy(); a = lambda f: max(-(M @ v.co).y / .0254 for v in f.verts)
        F = [f for f in b.faces if 0 <= f[c] < len(L) and (L[f[c]] == "coque_provisoire" or (L[f[c]].startswith("moquette") and a(f) <= -152.35))]
        if F: k += len(F); bmesh.ops.delete(b, geom=F, context="FACES"); n = me.copy(); b.to_mesh(n); n.update(); avant.append((o, me)); o.data = n
        b.free()
    print("  %d faces du volume arriere provisoire laissees de cote" % k); return avant


def tout(Z, niveaux=(0, 1, 2, 3, 4)):
    avant = sans_arriere(Z["coque"]) if "coque" in Z else []
    try: return tout_(Z, niveaux)
    finally:
        for o, me in avant: o.data = me


def tout_(Z, niveaux=(0, 1, 2, 3, 4)):
'''),
])
