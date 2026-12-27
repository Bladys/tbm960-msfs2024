# -*- coding: utf-8 -*-
"""Rendus de controle du capot et de l'entourage : blender -b -P voir_capot.py -- <fichier.blend[+autre.blend...]> <dossier> <vues.json> [prefixe] [noms,separes]
vues.json : liste de dict(nom, centre, dir, large, ratio=.75, taille=1200, cache=[...], seul=[...], cam=dict(R,t,f,c,x0,y0,w,h), etat=[...], coupe=[axe,signe,valeur])"""
import sys, os, json, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); TR = os.path.dirname(os.path.dirname(ICI)); sys.path.insert(0, os.path.join(TR, "src"))
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
import finitions as FI, cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; FICH = A[0].split("+"); OUT = A[1]; VUES = json.load(open(A[2], encoding="utf-8")); PRE = A[3] if len(A) > 3 else ""; CHOIX = A[4].split(",") if len(A) > 4 else None; IN = .0254; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=FICH[0]); SC = bpy.context.scene; VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); VB = np.array(VB3)
for f in FICH[1:]:
    with bpy.data.libraries.load(f) as (a, b):
        b.objects = list(a.objects)
    for o in b.objects:
        if o is not None and o.type == "MESH":
            SC.collection.objects.link(o); o["train"] = 1
OBJ = [o for o in SC.objects if o.type == "MESH"]; REPOS = {o.name: o.matrix_world.copy() for o in OBJ}
# matieres d'apres la table des finitions
for m in bpy.data.materials:
    n = m.name.split(".")[0]; q = FI.F.get(n)
    m.use_nodes = True; nt = m.node_tree; b = next((x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        nt.nodes.clear(); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); s = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(b.outputs[0], s.inputs[0])
    if q:
        b.inputs["Base Color"].default_value = (*q[0], 1); b.inputs["Roughness"].default_value = q[1]; b.inputs["Metallic"].default_value = q[2]
    if n == "capot_ext":
        b.inputs["Base Color"].default_value = (.055, .058, .064, 1); b.inputs["Roughness"].default_value = .20          # ventre noir brillant de l'avion photographie
SC.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices:
        d.use = d.type != "CPU"
    SC.cycles.device = "GPU"
except Exception as e:
    print(e)
SC.cycles.samples = 48; SC.cycles.use_denoising = True; SC.cycles.max_bounces = 6; SC.render.image_settings.file_format = "PNG"; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("CTRL"); SC.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1; nt.links.new(sx.outputs["Z"], mr.inputs[0])
rp = nt.nodes.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position, e[0].color = 0, (.34, .33, .32, 1); e[1].position, e[1].color = 1, (1.1, 1.14, 1.2, 1); q = e.new(.47); q.color = (.40, .39, .38, 1); q = e.new(.54); q.color = (.62, .65, .68, 1); nt.links.new(mr.outputs[0], rp.inputs[0]); bg = nt.nodes.new("ShaderNodeBackground"); ow = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(rp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], ow.inputs[0]); bg.inputs[1].default_value = .9
cam = bpy.data.objects.new("CAM_CTRL", bpy.data.cameras.new("CAM_CTRL")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_end = 200
LU = [bpy.data.objects.new("L%d" % i, bpy.data.lights.new("L%d" % i, "AREA")) for i in range(3)]
for l in LU:
    SC.collection.objects.link(l)


def lumiere(centre, d, large, force=1.0):
    c = VB3 @ Vector(centre) * IN; z = (VB3 @ Vector(d)).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x); R = max(large, 6) * IN * 2.0
    for l, (px, py, pz, en, t) in zip(LU, ((-.9, 1.0, 1.1, 1.0, .9), (1.2, -.35, .9, .35, .7), (.3, 1.1, -1.0, .8, .8))):
        v = x * px + y * py + z * pz; l.location = c + v * R; l.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); l.data.size = t * R; l.data.energy = 26 * en * R * R * force


def rend(f, W, H):
    SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.resolution_percentage = 100; SC.render.filepath = f; verrou = None; t0 = time.time()
    while verrou is None:
        for i in range(2):
            v = os.path.join(TR, "travail", ".rendu%d" % i)
            try:
                if os.path.exists(v) and time.time() - os.path.getmtime(v) > 240: os.remove(v)
                os.close(os.open(v, os.O_CREAT | os.O_EXCL)); verrou = v; break
            except OSError:
                pass
        else:
            time.sleep(1.5)
            if time.time() - t0 > 400: break
    try:
        bpy.ops.render.render(write_still=True)
    except RuntimeError as e:
        print("carte graphique indisponible, rendu par le processeur :", str(e)[:120]); SC.cycles.device = "CPU"; bpy.ops.render.render(write_still=True)
    finally:
        if verrou and os.path.exists(verrou): os.remove(verrou)
    print("RENDU", f, flush=True)


def choisi(o, L): return any(o.name.startswith(n) or o.get("groupe", "") == n for n in L)


COUPE = bpy.data.materials.new("COUPE_"); COUPE.use_nodes = True; next(x for x in COUPE.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.8, .1, .05, 1)
for v in VUES:
    if CHOIX and v["nom"] not in CHOIX: continue
    M = K.etat(*v["etat"]) if "etat" in v else None
    for o in OBJ:
        o.hide_render = ("seul" in v and not choisi(o, v["seul"])) or ("cache" in v and choisi(o, v["cache"]))
        if M is not None and "os" in o and o["os"] in M:
            m = M[o["os"]]; B = np.eye(4); B[:3, :3] = VB @ m[:3, :3] @ VB.T; B[:3, 3] = VB @ m[:3, 3] * IN; o.matrix_world = Matrix(B.tolist()) @ REPOS[o.name]
        else:
            o.matrix_world = REPOS[o.name]
    vieux = {}
    if "coupe" in v:                                     # plan de coupe : [axe (0 x, 1 y, 2 a), garde (+1 au-dessus, -1 au-dessous), valeur]
        ax, sg, val = v["coupe"]; n = [0, 0, 0]; n[ax] = 1; no = VB3 @ Vector(n); co = VB3 @ Vector([k * val for k in n]) * IN
        for o in OBJ:
            if o.hide_render: continue
            vieux[o.name] = o.data; me = o.data.copy(); bm = bmesh.new(); bm.from_mesh(me); inv = o.matrix_world.inverted()
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=inv @ co, plane_no=(o.matrix_world.to_3x3().transposed() @ no), clear_outer=sg < 0, clear_inner=sg > 0)
            bm.to_mesh(me); bm.free(); o.data = me
    W = int(v.get("taille", 1200))
    if "cam" in v:
        c = v["cam"]; R = Matrix(c["R"]); t = Vector(c["t"]); pos = -(R.transposed() @ t); m = (VB3 @ R.transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); m.translation = (VB3 @ pos) * IN; cam.matrix_world = m; f = c["f"]; H = round(W * c["h"] / c["w"]); cx, cy = c["c"]
        cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = f / c["w"] * 36; cam.data.clip_start = .02; cam.data.shift_x = .5 - (cx - c["x0"]) / c["w"]; cam.data.shift_y = ((cy - c["y0"]) - c["h"] / 2) / c["w"]; ce = Vector(v.get("centre", (0, -24, -55))); lumiere(ce, (pos - ce).normalized(), v.get("large", 34), v.get("lum", 1.0))
    else:
        focale = 85; H = int(W * v.get("ratio", .75)); large = v["large"]; c = VB3 @ Vector(v["centre"]) * IN; z = (VB3 @ Vector(v["dir"])).normalized(); up = VB3 @ Vector(v["haut"]) if "haut" in v else Vector((0, 0, 1)); x = up.cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x)
        cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = focale; cam.data.shift_x = cam.data.shift_y = 0; cam.data.clip_start = .005; cam.matrix_world = Matrix.Translation(c + z * large * IN * focale / 36) @ Matrix((x, y, z)).transposed().to_4x4(); lumiere(v["centre"], v["dir"], large, v.get("lum", 1.0))
    rend(os.path.join(OUT, PRE + v["nom"] + ".png"), W, H)
    for n_, me in vieux.items():
        q = bpy.data.objects[n_].data; bpy.data.objects[n_].data = me; bpy.data.meshes.remove(q)
