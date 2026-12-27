# -*- coding: utf-8 -*-
"""Images d'etape du fuselage, pieces brutes avec la livree projetee de profil, sur le parking de rendre_fus.py.
blender --background --python apercu_fus.py -- <tout.blend> <dossier des images> [vues|-] [largeur] [ech] [avec=a.blend,...] [centre= dir= large= nom= etat=]"""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.dont_write_bytecode = True
t = open(os.path.join(ICI, "rendre_fus.py"), encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


rem('os.path.join(PROJET, "TBM960_FUSELAGE.blend")', 'PROJET'); rem('for o in list(bpy.data.collections["PRESENTATION"].objects):\n    if o.type == "LIGHT": bpy.data.objects.remove(o)\n', 'for f in [f for f in Q.get("plus", "").split(",") if f]:\n    with bpy.data.libraries.load(f, link=False) as (src, dst): dst.objects = [n for n in src.objects]\n    for o in dst.objects:\n        if o is not None and o.type == "MESH" and "os" in o: SC.collection.objects.link(o)\nbpy.context.view_layer.update(); PIECES = [o for o in SC.objects if o.type == "MESH" and "os" in o]; REP = {o.name: o.matrix_world.copy() for o in PIECES}\nfor o in PIECES:\n    if Q.get("cache") and o.name.startswith(tuple(Q["cache"].split(","))): o.hide_render = True\nif Q.get("fige"):\n    f, n_ = Q["fige"].rsplit("@", 1)\n    with bpy.data.libraries.load(f, link=False) as (src, dst): dst.objects = [n for n in src.objects]\n    L_ = [o for o in dst.objects if o is not None and o.type in ("MESH", "EMPTY", "ARMATURE")]\n    for o in L_: SC.collection.objects.link(o)\n    SC.frame_set(int(n_)); dg = bpy.context.evaluated_depsgraph_get(); G_ = [(o, o.matrix_world.copy(), bpy.data.meshes.new_from_object(o.evaluated_get(dg)) if o.modifiers else None) for o in L_ if o.type == "MESH"]\n    for o, W, me in G_:\n        o.parent = None; o.animation_data_clear(); o.modifiers.clear(); o.matrix_world = W\n        if me: o.data = me\n        o.hide_render = o.name.startswith(("VENTRE", "SOL", "TRAIN_SOL"))\n    for o in L_:\n        if o.type != "MESH": bpy.data.objects.remove(o)\n    SC.frame_set(70)\ncam_ = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); SC.collection.objects.link(cam_); SC.camera = cam_\n')
rem('and not o.name.startswith(tuple(', 'and not o.name.startswith(("LUMIERE", "CAMERA", "COMMANDES", "ETIQ_ECH")) and not o.name.startswith(tuple(')
i = t.index("def pose(e):"); j = t.index("def vue(nom"); t = t[:i] + '''import mouvement_fus as MV
SOUPLES = {}
VB_ = np.array(VB)


def pose(e):
    M = MV.etat(**e)
    for o in PIECES:
        m = M[o["os"]]; B = np.eye(4); B[:3, :3] = VB_ @ m[:3, :3] @ VB_.T; B[:3, 3] = VB_ @ m[:3, 3] * IN
        if np.abs(m[:3, :3] @ m[:3, :3].T - np.eye(3)).max() > 1e-6 or o.name in SOUPLES:
            c = SOUPLES.get(o.name)
            if c is None: c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = SOUPLES[o.name] = c.reshape(-1, 3)
            o.data.vertices.foreach_set("co", (c @ B[:3, :3].T + B[:3, 3]).ravel()); o.data.update(); continue
        o.matrix_world = Matrix(B.tolist()) @ REP[o.name]
    bpy.context.view_layer.update()


def livree(m):
    """matiere de peau : livree projetee selon (a, y) dans les axes de l'objet, donc solidaire des portes."""
    m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); d = os.path.dirname(ICI)
    tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sx.inputs[0]); cx = N.new("ShaderNodeCombineXYZ")
    for s, k, (v0, v1) in (("Y", 0, (60 * IN, 410 * IN)), ("Z", 1, (-40 * IN, 112 * IN))):
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = v0; r.inputs["From Max"].default_value = v1; L.new(sx.outputs[s], r.inputs["Value"]); L.new(r.outputs[0], cx.inputs[k])
    for f, cs in (("livree_c.png", "sRGB"), ("livree_orm.png", "Non-Color")):
        im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(d, f)); im.image.colorspace_settings.name = cs; im.extension = "EXTEND"; L.new(cx.outputs[0], im.inputs[0])
        if cs == "sRGB": L.new(im.outputs[0], b.inputs["Base Color"])
        else:
            q = N.new("ShaderNodeSeparateColor"); L.new(im.outputs[0], q.inputs[0]); L.new(q.outputs[1], b.inputs["Roughness"]); L.new(q.outputs[2], b.inputs["Metallic"])
    b.inputs["Coat Weight"].default_value = .6; b.inputs["Coat Roughness"].default_value = .03


for m in bpy.data.materials:
    if not m.library and m.name.split(".")[0] in ("fuselage_ext", "ventre_ext", "vis_peinte"): livree(m)


''' + t[j:]
rem('s.material.name.startswith(("TBM960_PARE_BRISE", "TBM960_HUBLOTS", "TBM960_GLACE"))', 's.material.name.split(".")[0] in ("vitre", "vitre_cabine")')
rem('for mk in SC.timeline_markers:\n    for c, (nom, n) in AF.ANIMS.items():\n        if nom == mk.name: CLE_IMAGE[c] = mk.frame\n', '')
t += """
vue("g01_avant", (0, 6, -172), (.66, .15, .74), 330, ratio=.58, tourne=120, soleil=(.75, .60, .45))
vue("g02_ouvert", (14, 2, -168), (.92, .20, -.20), 235, ratio=.60, tourne=120, soleil=(.75, .60, .20), cabine=1, pilote=1, soute=1, gpu=1)
vue("g03_cabine", (30, 0, -216), (.88, .20, .42), 118, ratio=.80, tourne=120, soleil=(.75, .60, .45), cabine=1)
vue("g04_queue", (0, 40, -350), (.80, .16, -.58), 230, ratio=.62, tourne=100, soleil=(.75, .60, -.25))
vue("g05_poste", (4, 18, -124), (.66, .24, .72), 92, ratio=.66, tourne=120, soleil=(.75, .60, .45))
vue("g06_pilote", (30, 4, -122), (.80, .16, -.55), 92, ratio=.75, tourne=120, soleil=(.75, .60, .10), pilote=1, soute=1)
"""
exec(compile(t, "rendre_fus_apercu", "exec"))
