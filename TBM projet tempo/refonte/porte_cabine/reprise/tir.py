# rendu d'argile : utilise SC, O, A ; les faces vues de dos sortent en rouge
VUES = dict(
    coin_av=((11, -2, -207), (21, -11, -200), 45, (-.7, -.2, -.5)),
    coin_av2=((13, -20, -192), (21, -13.5, -199.5), 60, (-.4, -.8, .5)),
    coin_ar=((9, -20, -250), (18.5, -14.5, -236.5), 50, (-.4, -.3, -.8)),
    coin_ar2=((5, -8, -250), (18.5, -13, -236.5), 45, (-.7, .5, -.4)),
    coin_ar3=((3, -22, -226), (18, -14.5, -234), 45, (-.7, -.5, .5)),
    bas=((-12, -28, -202), (21, -6, -218), 35, (-.5, .3, .8)),
    face=((-32, 4, -218), (22, -2, -218), 42, (-.35, .6, .72)),
    face2=((-32, 4, -218), (22, -2, -218), 42, (-.30, -.5, -.8)),
    fond=((0, -4, -210), (22.5, -4, -210), 34, (-.18, .3, .93)),
    fond2=((0, -4, -210), (22.5, -4, -210), 34, (-.22, .9, .1)),
    bosse=((0, -3, -229), (21, -3, -229), 34, (-.22, .9, .3)),
    poche=((8, 10, -222), (21.7, 3, -229), 40, (-.5, .8, .3)),
    poche2=((6, -6, -238), (21.7, 3.5, -229), 45, (-.5, .3, -.7)),
    poche3=((10, 14, -236), (21.5, 2, -227), 45, (-.6, .7, .2)),
    tab=((-4, -8, -214), (21, 9, -218), 55, (-.4, -.8, .4)),
    tab_ar=((14, 16, -252), (21.4, 8.8, -238), 60, (-.2, .6, -.8)),
    chant_ar=((20, 8, -254), (22, 5, -239), 45, (.4, .5, -.8)),
    chant_av=((22, 12, -184), (23, 14, -196), 45, (.4, .5, .8)),
    hub=((6, 17, -204), (20, 14, -219), 45, (-.5, .7, .4)),
    hub2=((-4, 12, -217), (20.5, 14.5, -217), 45, (-.4, .8, .3)),
    sangle=((8, -4, -205), (22.5, -4, -215), 40, (-.4, .5, .7)))
CO = O.get("couleur"); EX = O.get("dos", "1") == "1"
SC.render.engine = "CYCLES"; SC.cycles.samples = int(O.get("passes", 24)); SC.cycles.use_denoising = True
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", True) for d in pr.devices]; SC.cycles.device = "GPU"
except Exception as e: print("processeur", e)
from finitions import F as FI
def mat(nom):
    m = bpy.data.materials.new("ARG_" + nom); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); so = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); c = FI[nom][0] if CO and nom in FI else (.5, .5, .5); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = FI[nom][1] if CO and nom in FI else .5; b.inputs["Metallic"].default_value = FI[nom][2] if CO and nom in FI else 0
    if EX: g = nt.nodes.new("ShaderNodeNewGeometry"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, 0, 0, 1); x = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(g.outputs["Backfacing"], x.inputs[0]); nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], so.inputs[0])
    return m
MM_ = {}
for o in SC.objects:
    if o.type == "MESH":
        for s in o.material_slots:
            n = s.material.name.split(".")[0] if s.material else "x"; MM_.setdefault(n, None); MM_[n] = MM_[n] or mat(n); s.material = MM_[n]
w = bpy.data.worlds.new("m"); SC.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.55, .6, .68, 1); bg.inputs[1].default_value = .45
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); SC.collection.objects.link(cam); SC.camera = cam; cd.clip_start = .005; sl = bpy.data.lights.new("s", "SUN"); sl.energy = 3.2; sl.angle = .02; so_ = bpy.data.objects.new("s", sl); SC.collection.objects.link(so_); SC.view_settings.view_transform = "Standard"
W1 = int(O.get("larg", 1000))
for v in O.get("vues", "").split(","):
    if not v: continue
    e, c, f, s = VUES[v]; cam.location = Bv(e); cam.rotation_euler = (Bv(c) - Bv(e)).to_track_quat("-Z", "Y").to_euler(); cd.lens = f; so_.rotation_euler = (-Bv(s)).to_track_quat("-Z", "Y").to_euler(); SC.render.resolution_x = W1; SC.render.resolution_y = int(W1 * .8); SC.render.filepath = os.path.abspath(A[0] + "_" + v + ".png"); bpy.ops.render.render(write_still=True)
print("rendu fini %.0f s" % (time.time() - T0), flush=True)
