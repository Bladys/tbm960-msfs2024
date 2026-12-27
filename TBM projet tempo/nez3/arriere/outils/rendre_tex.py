"""mon modele vu par les cameras de la video. blender -b -P rendre_video.py -- <ensemble.blend> <cameras.json> <dossier> <images> [ech] [sans=A,B] [portes=100]"""
import sys, os, json, math
sys.dont_write_bytecode = True
import bpy
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; F, J, OUT, IMS = A[:4]; ECH = int(A[4]) if len(A) > 4 and "=" not in A[4] else 64; O = dict(x.split("=", 1) for x in A if "=" in x)
bpy.ops.wm.open_mainfile(filepath=F); SC = bpy.context.scene; CMD = bpy.data.objects.get("COMMANDES"); IN = .0254; VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
SC.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if any(d.type == t for d in pr.devices): break
    except Exception: pass
for d in pr.devices: d.use = d.type != "CPU"
SC.cycles.device = "GPU"; SC.cycles.samples = ECH; SC.cycles.use_denoising = True; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; SC.render.image_settings.file_format = "PNG"
w = bpy.data.worlds.new("CIEL"); SC.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; n.clear(); e = n.new("ShaderNodeTexEnvironment"); d_ = r"C:\Program Files\Blender Foundation\Blender 5.2\5.2\datafiles\studiolights\world"; e.image = bpy.data.images.load(os.path.join(d_, [f for f in sorted(os.listdir(d_)) if "court" in f or "forest" in f or "city" in f][0])); b = n.new("ShaderNodeBackground"); b.inputs[1].default_value = float(O.get("ciel", 1.0)); o = n.new("ShaderNodeOutputWorld"); l.new(e.outputs[0], b.inputs[0]); l.new(b.outputs[0], o.inputs[0])
if CMD:
    P = float(O.get("portes", 100)); CMD["PORTE_GAUCHE"] = P; CMD["PORTE_DROITE"] = 0.0; CMD["BOUCHON_HUILE"] = 0.0; CMD.update_tag(); SC.frame_set(70)
if O.get("etire", "1") == "1":                                  # les cameras de la video sont dans une echelle axiale plus longue de 3,4 %
    h = bpy.data.objects.new("ETIRE", None); SC.collection.objects.link(h); h.scale = (1, 1.03413, 1); h.location = (0, -1.280 * IN, 0)
    for q in list(bpy.data.objects):
        if q.type == "MESH" and q.parent is None: q.parent = h
sys.path.insert(0, O["src"])
import finitions as FI
if O.get("ouvre", "1") == "1" and not CMD:                       # construction brute : porte gauche ouverte, tirant deploye (angle OUVERTURE_PORTE des sources)
    import numpy as np, pieces_capot as PC
    c = 1; T_ = PC._tirant(c); q_, ax_, ang_ = np.array(T_["q"]), np.array(T_["ax"]), math.radians(T_["ang"]); deg = float(O.get("angle", PC.OUVERTURE_PORTE))
    def tourne(X):
        X = X - q_; return X * math.cos(ang_) + np.cross(ax_, X) * math.sin(ang_) + np.outer(X @ ax_, ax_) * (1 - math.cos(ang_)) + q_
    for q in bpy.data.objects:
        if q.type != "MESH" or q.get("os") not in ("PORTE_G", "TIRANT_G", "TIGE_G"): continue
        me = q.data; v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M_ = np.array(q.matrix_world); v = v @ M_[:3, :3].T + M_[:3, 3]; h = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / IN
        if q["os"] == "TIGE_G": h = h + np.array(T_["d0"]) * T_["course"]
        if q["os"] != "PORTE_G": h = tourne(h)
        h = PC.tourne_porte(h, c, deg); v = np.stack([h[:, 0], -h[:, 2], h[:, 1]], 1) * IN; q.matrix_world = Matrix.Identity(4) if q.parent is None else q.parent.matrix_world; q.matrix_parent_inverse = Matrix.Identity(4); me.vertices.foreach_set("co", (np.c_[v, np.ones(len(v))] @ np.linalg.inv(np.array(q.matrix_world)).T)[:, :3].ravel()); me.update()
for m in bpy.data.materials:                                    # construction brute : couleurs de base des finitions
    f = FI.F.get(m.name)
    if not f: continue
    m.use_nodes = True; b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
    if b is None: b = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled"); s_ = next((x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL"), None) or m.node_tree.nodes.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(b.outputs[0], s_.inputs[0])
    b.inputs["Base Color"].default_value = (*f[0], 1); b.inputs["Roughness"].default_value = f[1]; b.inputs["Metallic"].default_value = f[2]
m = bpy.data.materials.get("gaufre")                            # feuille gaufree : les trois images de gaufre(), normale DirectX remise en OpenGL
if m and O.get("tex"):
    nt = m.node_tree; L_ = nt.links; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); uv = nt.nodes.new("ShaderNodeUVMap"); u_ = bpy.data.objects["CAISSON_ISOLE"].data.uv_layers; print("UV", [x.name for x in u_], u_.active.name); uv.uv_map = u_.active.name
    ma = nt.nodes.new("ShaderNodeMapping"); g_ = (1.0, 1.0) if O.get("uvpret") else (1 / 2.0, 1 / 2.08); ma.inputs["Scale"].default_value = (*g_, 1); L_.new(uv.outputs[0], ma.inputs[0]); T_ = {}
    for k in ("ALBD", "COMP", "NORM"):
        t_ = nt.nodes.new("ShaderNodeTexImage"); t_.image = bpy.data.images.load(os.path.join(O["tex"], "TBM960_GAUFRE_%s.png" % k)); t_.image.colorspace_settings.name = "sRGB" if k == "ALBD" else "Non-Color"; L_.new(ma.outputs[0], t_.inputs[0]); T_[k] = t_
    L_.new(T_["ALBD"].outputs[0], b.inputs["Base Color"]); s1 = nt.nodes.new("ShaderNodeSeparateColor"); L_.new(T_["COMP"].outputs[0], s1.inputs[0]); L_.new(s1.outputs[1], b.inputs["Roughness"]); s2 = nt.nodes.new("ShaderNodeSeparateColor"); L_.new(T_["NORM"].outputs[0], s2.inputs[0]); inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L_.new(s2.outputs[1], inv.inputs[1])
    c2 = nt.nodes.new("ShaderNodeCombineColor"); L_.new(s2.outputs[0], c2.inputs[0]); L_.new(inv.outputs[0], c2.inputs[1]); L_.new(s2.outputs[2], c2.inputs[2]); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.uv_map = u_.active.name; L_.new(c2.outputs[0], nm.inputs["Color"]); L_.new(nm.outputs[0], b.inputs["Normal"])
cache = [x for x in O.get("sans", "").split(",") if x]
for q in bpy.data.objects:
    if q.type == "MESH": q.hide_render = any(q.name.startswith(c) for c in cache)
for c in bpy.data.collections: c.hide_render = False
C = json.load(open(J)); cam = SC.camera or bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM"))
if cam.name not in SC.collection.all_objects: SC.collection.objects.link(cam)
SC.camera = cam; cam.data.clip_start = .01; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36
for im in IMS.split(","):
    c = C[im]; W, H = c["taille"]; g = float(O.get("k", 1.5)); R = Matrix(c["R"]); ctr = VB @ Vector(c["C"]) * IN; x, y, z = (VB @ Vector(R[i]) for i in range(3)); cam.matrix_world = Matrix.Translation(ctr) @ Matrix((x, -y, -z)).transposed().to_4x4(); m = max(W, H)
    cam.data.lens = c["f"] * 36 / W; cam.data.shift_x = -(c["cx"] - W / 2) / W; cam.data.shift_y = (c["cy"] - H / 2) / W; SC.render.resolution_x, SC.render.resolution_y = int(W * g), int(H * g); SC.render.resolution_percentage = 100; SC.render.filepath = os.path.join(OUT, "m_%s.png" % im); bpy.ops.render.render(write_still=True); print("RENDU", im, flush=True)
