B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/"
def change(f, L):
    s = open(B + f, encoding="utf-8").read()
    for a, b in L:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(B + f, "w", encoding="utf-8", newline="\n").write(s)
    if f.endswith(".py"): import ast; ast.parse(s)
    print(f, "ok")
change("atelier.py", [('COMMUNES = ("CKP_GRAVURES", "CKP_VOYANTS", "CKP_VERRE"); BUDGET = dict(coque=40000, planche_centre=45000, planche_cotes=40000,', 'ECRANS = ("TBM960_ECRAN_G", "TBM960_ECRAN_C", "TBM960_ECRAN_D", "TBM960_ECRAN_TAC_G", "TBM960_ECRAN_TAC_D"); COMMUNES = ("CKP_GRAVURES", "CKP_VOYANTS", "CKP_VERRE") + ECRANS; BUDGET = dict(coque=40000, planche_centre=45000, planche_cotes=45000,'),
('''def instance(o, nom, M, ou=None):''', '''def ecran(nom, matiere, M, largeur, hauteur):
    """Surface d'affichage d'un ecran : un rectangle plat (mm), face vers +Z du repere M, coordonnees de texture 0 a 1 (haut a gauche = origine de la page). matiere : une des ECRANS, une par ecran."""
    if matiere not in ECRANS: raise SystemExit("ecran : matiere %s inconnue, choisir dans %s" % (matiere, ECRANS))
    a, b = largeur / 2000, hauteur / 2000; me = bpy.data.meshes.new(nom); me.from_pydata([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)], [], [(0, 1, 2, 3)]); me.uv_layers.new(name="UVMap").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(bpy.data.materials.get(matiere) or bpy.data.materials.new(matiere)); o = bpy.data.objects.new(nom, me); coll("BAS").objects.link(o); o.matrix_world = Matrix(R.matrice_blender(M).tolist()); return o


def instance(o, nom, M, ou=None):''')])
change("matieres.py", [('''        elif m.name == "CKP_VERRE": verre(m)''', '''        elif m.name == "CKP_VERRE": verre(m)
        elif m.name.startswith("TBM960_ECRAN"): ecran(m)'''),
('''def image(chemin, srgb):''', '''def ecran(m, force=1.0):
    """Ecran : la page du G3000 (cockpit_d/g3000/captures/<matiere>.png si elle existe), sinon une vitre noire eteinte."""
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "g3000", "captures", m.name + ".png"); A = Arbre(m); g = A.N("ShaderNodeBsdfPrincipled"); g.name = "PBR"; g.inputs["Base Color"].default_value = (.004, .004, .005, 1); g.inputs["Roughness"].default_value = .16
    if os.path.exists(f): t = A.N("ShaderNodeTexImage"); t.image = image(f, True); t.extension = "EXTEND"; A.L(t.outputs[0], g.inputs["Emission Color"]); g.inputs["Emission Strength"].default_value = force
    s = A.N("ShaderNodeOutputMaterial"); s.name = "SORTIE"; A.L(g.outputs[0], s.inputs[0])


def image(chemin, srgb):''')])
change("jeu.py", [('''    elif nom == "CKP_COLLISION":''', '''    elif nom.startswith("TBM960_ECRAN"): b.update(emissiveFactor=[3500, 3500, 3500], extensions={"ASOBO_tags": {"tags": ["Collision"]}, "ASOBO_material_shadow_options": {"noCastShadow": True}}, pbrMetallicRoughness={"baseColorFactor": [0, 0, 0, 1], "metallicFactor": 0, "roughnessFactor": .25})
    elif nom == "CKP_COLLISION":'''),
('''or (o.data.materials and all(m and m.name == "CKP_VERRE" for m in o.data.materials)):''', '''or (o.data.materials and all(m and (m.name == "CKP_VERRE" or m.name in ECRANS) for m in o.data.materials)):'''),
('''            if m in ("CKP_GRAVURES", "CKP_VERRE"): continue
            r = allege''', '''            if m in ("CKP_GRAVURES", "CKP_VERRE") or m in ECRANS: continue
            r = allege'''),
('''(n if n.endswith(("_GRAVURES", "_VERRE")) else n if n.startswith("COCKPIT_") else "COCKPIT_MOBILES")''', '''(n if n.endswith(("_GRAVURES", "_VERRE")) or any(m in ECRANS for m in a.prims) else n if n.startswith("COCKPIT_") else "COCKPIT_MOBILES")'''),
('''if m not in ("CKP_GRAVURES", "CKP_VERRE", "CKP_VOYANTS") for x in l]
    if base''', '''if m not in ("CKP_GRAVURES", "CKP_VERRE", "CKP_VOYANTS") and m not in ECRANS for x in l]
    if base'''),
('''if m not in ("CKP_GRAVURES", "CKP_VOYANTS", "CKP_VERRE") for x in l]
    if not L''', '''if m not in COMMUNES for x in l]
    if not L''')])
