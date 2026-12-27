# -*- coding: utf-8 -*-
"""bl nez_dense.py <sortie.npz de nappe_plis> <image> [nez|dessous|haut] : nappe exacte du karman, maille tres fine, en rayures de reflet et en gris"""
import bpy, sys, numpy as np, math
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; z = np.load(A[0]); P, N = z["P"], z["N"]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
ni, nj = P.shape[:2]; I, J = np.meshgrid(np.arange(ni - 1), np.arange(nj - 1), indexing="ij"); k = lambda i, j: (i * nj + j).ravel(); F = np.stack([k(I, J), k(I + 1, J), k(I + 1, J + 1), k(I, J + 1)], 1)
B = lambda X: np.stack([X[..., 0], -X[..., 2], X[..., 1]], -1).reshape(-1, 3); me = bpy.data.meshes.new("nappe"); me.from_pydata((B(P) * .0254).tolist(), [], F.tolist()); me.validate(); o = bpy.data.objects.new("nappe", me); bpy.context.scene.collection.objects.link(o); me.shade_smooth(); me.normals_split_custom_set_from_vertices(B(N).tolist())
SC = bpy.context.scene; SC.render.engine = "CYCLES"; SC.cycles.samples = 12; SC.cycles.use_denoising = False; SC.render.resolution_x, SC.render.resolution_y = 1300, 900; SC.view_settings.view_transform = "Standard"
m = bpy.data.materials.new("Z"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); ou = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(e.outputs[0], ou.inputs[0]); t = nt.nodes.new("ShaderNodeTexCoord"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(t.outputs["Reflection"], s.inputs[0])
def M(op, a, b=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]
h = M("SQRT", M("ADD", M("MULTIPLY", s.outputs[0], s.outputs[0]), M("MULTIPLY", s.outputs[1], s.outputs[1]))); x = M("MULTIPLY", M("ARCTAN2", s.outputs[2], h), 14 * 2 * math.pi / 1.6); y = M("GREATER_THAN", M("SINE", x), 0); q = M("ADD", M("MULTIPLY", y, .8), .06); c = nt.nodes.new("ShaderNodeCombineColor"); [nt.links.new(q, c.inputs[i]) for i in range(3)]; nt.links.new(c.outputs[0], e.inputs[0])
me.materials.append(m); cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.lens = 50; cam.data.clip_start = .01
BV = lambda v: Vector((v[0], -v[2], v[1]))
for nom, ce, di, la in (("nez", (23, -17, -127), (1, .25, .8), 24), ("dessous", (21, -23, -131), (.6, -.9, .7), 26), ("face", (24, -17, -126), (.35, .2, 1), 20), ("haut", (26, -14, -165), (1, .9, .1), 60)):
    zz = BV(di).normalized(); p = BV(ce) * .0254 + zz * la * .0254 * 50 / 36; h_ = Vector((0, 0, 1)); xx = h_.cross(zz).normalized(); yy = zz.cross(xx); cam.matrix_world = Matrix.Translation(p) @ Matrix((xx, yy, zz)).transposed().to_4x4(); SC.render.filepath = A[1] + "_" + nom + ".png"; bpy.ops.render.render(write_still=True)
