L = [('V = json.load(open(VJ, encoding="utf-8")); pre =', '''def monde_raye():
    """mode miroir : vrai miroir dans un monde raye (celui du juge) ; les pieces s'y refletent l'une dans l'autre, ce que le jeu ne fait pas."""
    w = bpy.data.worlds.new("RAYE"); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeBackground"); o = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(e.outputs[0], o.inputs[0]); zebre(nt, e); t = next(n for n in nt.nodes if n.type == "TEX_COORD"); s = next(n for n in nt.nodes if n.type == "SEPXYZ"); nt.links.new(t.outputs["Generated"], s.inputs[0]); return w


def miroir_(): m = bpy.data.materials.new("MIROIR"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); g = nt.nodes.new("ShaderNodeBsdfAnisotropic"); g.inputs["Roughness"].default_value = 0; o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(g.outputs[0], o.inputs[0]); return m


MODES["miroir"] = miroir_(); MONDES = dict(miroir=monde_raye()); W0 = SC.world
V = json.load(open(VJ, encoding="utf-8")); pre ='''),
('    if "cache" in v:\n', '''    SC.world = MONDES.get(m, W0)
    if "garde" in v:
        for o in SC.objects:
            if o.type == "MESH" and not base(o.name).startswith(tuple(v["garde"].split(","))): o.hide_render = True
    if "cache" in v:\n''')]
