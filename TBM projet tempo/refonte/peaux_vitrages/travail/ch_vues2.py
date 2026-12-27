L = []
def r(a, b): L.append((a, b))
r('''if "hublots" in OP:                                                              # essai de teinte des hublots : r,v,b,a de 0 a 255 (sRGB)
''', '''if OP.get("hublots", "").endswith(".png"):                                        # essai d'une image de verre, a l'echelle que verres_uv.py donne au jeu : 1 = 40 pouces
    neuve = bpy.data.images.load(OP["hublots"]); nb = 0
    for m in bpy.data.materials:
        for x in [x for x in (m.node_tree.nodes if m.node_tree else []) if x.type == "TEX_IMAGE" and x.image and "HUBLOTS_ALBD" in x.image.name + x.image.filepath]:
            x.image = neuve; u = m.node_tree.nodes.new("ShaderNodeUVMap"); u.uv_map = "UVMap"; g = m.node_tree.nodes.new("ShaderNodeMapping"); g.inputs["Scale"].default_value = (1 / 40, 1 / 40, 1); m.node_tree.links.new(u.outputs[0], g.inputs[0]); m.node_tree.links.new(g.outputs[0], x.inputs[0]); nb += 1
    print("image de verre posee dans", nb, "noeuds")
elif "hublots" in OP:                                                              # essai de teinte des hublots : r,v,b,a de 0 a 255 (sRGB)
''')
