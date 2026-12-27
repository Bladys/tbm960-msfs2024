# -*- coding: utf-8 -*-
"""Vues du train principal : memes cameras avant et apres (photo officielle calee, joueur debout a 1,5 m, gros plans a 30 cm, train rentre), ciel, soleil et sol.
bl vues_tp.py <fichier.blend> <dossier> prefixe=avant_ vues=photo_b,devant,... [taille=1400] [ech=48] [gris=1] [livree=NOIR_INTEGRAL] [contexte=<autre .blend> : tout ce qui n'est pas d'un module present dans le premier fichier] [sans=module,module] [seul=NOM,NOM] [cache=NOM,NOM]
Positions en metres, repere du modele : x vers la gauche de l'avion, y vers le haut, z vers le nez. Vue libre : libre=nom;x,y,z;x,y,z;champ;cle:valeur,cle:valeur (champ : tangente du demi-champ vertical)."""
import sys, os, math, time
sys.dont_write_bytecode = True
CO = os.environ["CO"]; sys.path.insert(0, CO)
import chemin, famille as FA, file_attente
import bpy, numpy as np, mouvement as K
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; BL, OUT = A[0], A[1]; Q = dict(a.split("=", 1) for a in A[2:] if not a.startswith("libre=")); LIBRES = [a[6:] for a in A[2:] if a.startswith("libre=")]; IN = .0254; os.makedirs(OUT, exist_ok=True); T0 = time.time()
VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); VB = np.array(VB3); W0 = int(Q.get("taille", 1400)); ECH = int(Q.get("ech", 48))
CAMB = dict(pos=(.15916478, -.60715144, -.75914146), R=((.89631305, -.00258689, .44341428), (.03634683, .99704654, -.06765431), (.44192966, -.07675614, -.89375985)), f=3449.47, w=1500, h=1001)      # calage de l'examen, ecart 1,3 pixel
POSE = .69                                                                       # enfoncement de l'amortisseur sur la photo Daher b
D = lambda **k: k
VUES = dict(
    photo_b=D(photo=CAMB, etat=dict(amorti=POSE), soleil=None),
    photo_e=D(pos=(2.93, -.35, -2.95), vise=(1.93, -.80, -4.06), champ=.52, etat=dict(amorti=.45), soleil=(-.5, .75, .1), ratio=1.25),
    devant=D(pos=(1.72, .278, -2.62), vise=(1.93, -.93, -4.05), champ=.42, etat=dict(amorti=.75), soleil=(.35, .8, .75)),
    derriere=D(pos=(1.75, .278, -5.55), vise=(1.93, -.93, -4.10), champ=.42, etat=dict(amorti=.75, volet=0.), soleil=(.4, .75, -.65)),
    dedans=D(pos=(.72, .05, -3.05), vise=(1.93, -.88, -4.06), champ=.42, etat=dict(amorti=.75), soleil=(-.35, .8, .65)),
    accroupi_devant=D(pos=(1.62, -.55, -2.62), vise=(1.95, -.88, -4.05), champ=.42, etat=dict(amorti=.75), soleil=(.35, .55, .75)),
    accroupi_derriere=D(pos=(1.72, -.72, -5.50), vise=(1.95, -.92, -4.10), champ=.40, etat=dict(amorti=.75), soleil=(.35, .5, -.75)),
    accroupi_dedans=D(pos=(.55, -.75, -3.70), vise=(1.93, -.88, -4.07), champ=.42, etat=dict(amorti=.75), soleil=(-.75, .5, .35)),
    gp_frein=D(pos=(2.02, -1.02, -3.76), vise=(2.005, -1.17, -4.05), champ=.42, etat=dict(amorti=.75), soleil=(.35, .7, .65)),
    gp_frein_ar=D(pos=(2.06, -1.02, -4.46), vise=(2.00, -1.17, -4.12), champ=.42, etat=dict(amorti=.75), soleil=(.35, .7, -.65)),
    gp_jante=D(pos=(1.50, -1.08, -3.92), vise=(1.885, -1.174, -4.091), champ=.36, etat=dict(amorti=.75), soleil=(-.7, .5, .45)),
    gp_compas=D(pos=(1.70, -.80, -3.62), vise=(1.905, -.80, -3.985), champ=.42, etat=dict(amorti=.69), soleil=(-.3, .65, .7)),
    gp_compas_ext=D(pos=(2.02, -.66, -3.60), vise=(1.90, -.80, -4.00), champ=.42, etat=dict(amorti=.69), soleil=(.4, .65, .7)),
    gp_porte=D(pos=(1.86, -.72, -3.72), vise=(2.12, -.72, -3.99), champ=.62, etat=dict(amorti=.69), soleil=(-.55, .6, .5)),
    gp_porte_bas=D(pos=(1.98, -1.05, -3.62), vise=(2.10, -1.13, -3.93), champ=.50, etat=dict(amorti=.69), soleil=(-.55, .6, .5)),
    gp_contrefiche=D(pos=(1.62, -.52, -3.62), vise=(1.92, -.56, -3.97), champ=.45, etat=dict(amorti=.69), soleil=(-.3, .45, .8)),
    gp_porte_trou=D(pos=(1.90, -.80, -4.33), vise=(2.107, -.833, -4.124), champ=.40, etat=dict(amorti=.0), soleil=(-.5, .6, -.6)),
    gp_plafond=D(pos=(1.55, -.86, -3.88), vise=(1.52, -.42, -4.07), champ=.55, etat=dict(amorti=.69), soleil=(.1, -.6, .4)),
    gp_plafond2=D(pos=(1.05, -.86, -3.80), vise=(1.12, -.40, -4.04), champ=.60, etat=dict(amorti=.69), soleil=(.1, -.6, .4)),
    puits=D(pos=(1.35, -1.55, -3.55), vise=(1.25, -.42, -3.98), champ=.50, etat=dict(amorti=.0), soleil=(.2, -.8, .5)),
    rentre=D(pos=(1.45, -2.6, -3.0), vise=(1.35, -.4, -4.0), champ=.45, etat=dict(train=1.), soleil=(.6, -.35, .5)),
    rentre_loin=D(pos=(5.1, -2.35, 3.9), vise=(1.40, -.545, -4.12), champ=.048, etat=dict(train=1.), soleil=(.6, -.3, .5)),
    rentre_joint=D(pos=(1.62, -.92, -3.70), vise=(1.55, -.50, -3.95), champ=.42, etat=dict(train=1.), soleil=(.6, -.35, .5)),
    mi_course=D(pos=(1.0, -1.45, -2.75), vise=(1.5, -.75, -4.05), champ=.48, etat=dict(train=.5), soleil=(.3, .4, .7)),
    debout3_devant=D(pos=(1.35, .30, -1.05), vise=(1.95, -.98, -4.05), champ=.26, etat=dict(amorti=.75), soleil=(.35, .75, .75)),
    debout3_derriere=D(pos=(1.35, .30, -7.10), vise=(1.95, -.98, -4.10), champ=.26, etat=dict(amorti=.75), soleil=(.4, .75, -.65)),
    debout3_dehors=D(pos=(3.55, .28, -1.25), vise=(1.95, -.98, -4.05), champ=.26, etat=dict(amorti=.75), soleil=(.75, .7, .35)),
    debout3_dedans=D(pos=(.62, .10, -2.05), vise=(1.93, -.98, -4.05), champ=.30, etat=dict(amorti=.75), soleil=(-.35, .8, .65)),
    ensemble=D(pos=(.95, -.70, -2.35), vise=(1.85, -.80, -4.05), champ=.42, etat=dict(amorti=.75), soleil=(-.3, .6, .75)))
for t in LIBRES:
    n, p, v, c, *r = t.split(";"); e = {k: float(x) for k, x in (z.split(":") for z in (r[0].split(",") if r and r[0] else []))}; s = tuple(float(x) for x in r[1].split(",")) if len(r) > 1 and r[1] else (.3, .7, .6); VUES[n] = D(pos=tuple(float(x) for x in p.split(",")), vise=tuple(float(x) for x in v.split(",")), champ=float(c), etat=e, soleil=s, ratio=float(r[2]) if len(r) > 2 and r[2] else None); Q["vues"] = (Q["vues"] + "," if Q.get("vues") else "") + n
bpy.ops.wm.open_mainfile(filepath=BL); SC = bpy.context.scene; MODS = {o.get("module") for o in SC.objects if o.type == "MESH"} | set(q for q in Q.get("sans", "").split(",") if q)
for o in SC.objects:
    if o.type == "LIGHT": o.hide_render = True
if "contexte" in Q:
    with bpy.data.libraries.load(Q["contexte"], link=False) as (src, dst): dst.objects = [n for n in src.objects]
    k = 0
    for o in dst.objects:
        if o and o.type == "MESH" and "os" in o and o.get("module") not in MODS and not o.name.startswith("ETIQUETTE_JAMBE") and o["os"] not in ("JAMBE", "COULISSE", "ROUE", "PORTE_JAMBE", "VERIN_CORPS", "VERIN_TIGE"): SC.collection.objects.link(o); k += 1
        elif o: bpy.data.objects.remove(o)
    print("contexte :", k, "pieces", flush=True)
if "livree" in Q:                                                               # images de la variante, a cote du dossier texture
    n = 0
    for im in bpy.data.images:
        f = bpy.path.abspath(im.filepath).replace("\\", "/"); g = f.replace("/texture/", "/texture.%s/" % Q["livree"])
        if g != f and os.path.exists(g): im.filepath = g; im.reload(); n += 1
    print("livree", Q["livree"], ":", n, "images", flush=True)
PIECES = [o for o in SC.objects if o.type == "MESH" and "os" in o]; REPOS = {o.name: o.matrix_world.copy() for o in PIECES}; SOUPLES = {}; choisi = lambda o, L: any(o.name.startswith(n) or o["os"] == n or o.get("module", "") == n for n in L)
for o in PIECES: o.hide_render = ("seul" in Q and not choisi(o, Q["seul"].split(","))) or ("cache" in Q and choisi(o, Q["cache"].split(","))) or o.get("cote", "") not in ("", "g"); o["vu"] = 0 if o.hide_render else 1


def pose(etat):
    M = K.etat(**etat); e = {**K.CLES, **etat}; cache = {g for g, f in FA.CACHES.items() if f(e)}
    for o in PIECES:
        if o["os"] in cache or o.name in cache: o.hide_render = True
        elif o.get("vu", 1): o.hide_render = False
        chaine = o["os"] in K.CHAINES
        if not chaine: m = M[o["os"]]; B = np.eye(4); B[:3, :3] = VB @ m[:3, :3] @ VB.T; B[:3, 3] = VB @ m[:3, 3] * IN
        if chaine or np.abs(m[:3, :3] @ m[:3, :3].T - np.eye(3)).max() > 1e-6 or o.name in SOUPLES:
            c = SOUPLES.get(o.name)
            if c is None: c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = SOUPLES[o.name] = c.reshape(-1, 3)
            if chaine: H = K.deforme(o["os"], e[K.CHAINES[o["os"]]["cle"]], np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN, M); q = np.stack([H[:, 0], -H[:, 2], H[:, 1]], 1) * IN
            else: q = c @ B[:3, :3].T + B[:3, 3]
            o.data.vertices.foreach_set("co", q.ravel()); o.data.update(); continue
        o.matrix_world = Matrix(B.tolist()) @ REPOS[o.name]


if Q.get("gris"):
    g = bpy.data.materials.new("GRIS"); g.use_nodes = True; b = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.42, .42, .42, 1); b.inputs["Roughness"].default_value = float(Q.get("rug", .32))
    for o in PIECES:
        for s in o.material_slots: s.material = g
SC.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type != "CPU"
    SC.cycles.device = "GPU"
except Exception as e: print(e)
SC.cycles.samples = ECH; SC.cycles.use_denoising = True; SC.cycles.max_bounces = 6; SC.render.image_settings.file_format = "PNG"; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; SC.view_settings.exposure = float(Q.get("expo", 0)); SC.render.film_transparent = False
w = bpy.data.worlds.new("CTRL"); SC.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(os.path.dirname(bpy.app.binary_path), "%d.%d" % bpy.app.version[:2], "datafiles", "studiolights", "world", Q.get("ciel", "courtyard") + ".exr")); mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value[2] = math.radians(float(Q.get("tour", 200))); nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0]); bg = nt.nodes.new("ShaderNodeBackground"); ow = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(env.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], ow.inputs[0]); bg.inputs[1].default_value = float(Q.get("force", .85))
cam = bpy.data.objects.new("CAM_CTRL", bpy.data.cameras.new("CAM_CTRL")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .004; cam.data.clip_end = 400
SO = bpy.data.objects.new("SOLEIL", bpy.data.lights.new("SOLEIL", "SUN")); SC.collection.objects.link(SO); SO.data.energy = 3.2; SO.data.angle = math.radians(.6); SO.data.color = (1.0, .965, .91)
me = bpy.data.meshes.new("SOL"); s = 9.0; me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); SOL = bpy.data.objects.new("SOL", me); SC.collection.objects.link(SOL); ms = bpy.data.materials.new("SOL"); ms.use_nodes = True; b = next(n for n in ms.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); g_ = float(Q.get("sol", .20)); b.inputs["Base Color"].default_value = (g_, g_ * .975, g_ * .925, 1); b.inputs["Roughness"].default_value = .8; me.materials.append(ms)      # sol= : clarte du sol (.65 pour le hangar de la photo Daher b)


def rend(f, W, H):
    SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.resolution_percentage = 100; SC.render.filepath = f; verrou = None; t0 = time.time()
    while verrou is None:                                                       # deux rendus a la fois au plus sur la carte graphique, tous agents confondus
        for i in range(2):
            v = os.path.join(chemin.ATELIER, "places", ".rendu%d" % i)
            try:
                if os.path.exists(v) and time.time() - os.path.getmtime(v) > 240: os.remove(v)
                os.close(os.open(v, os.O_CREAT | os.O_EXCL)); verrou = v; break
            except OSError: pass
        else:
            time.sleep(1.5)
            if time.time() - t0 > 400: break
    try: bpy.ops.render.render(write_still=True)
    except RuntimeError as e: print("carte graphique indisponible, rendu par le processeur :", str(e)[:120]); SC.cycles.device = "CPU"; bpy.ops.render.render(write_still=True)
    finally:
        if verrou and os.path.exists(verrou): os.remove(verrou)
    print("RENDU", f, "%.0f s" % (time.time() - T0), flush=True)


for v in Q.get("vues", "").split(","):
    if not v: continue
    q = VUES[v]; e = {**K.CLES, **q["etat"]}; pose(q["etat"]); cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; rentre = e["train"] > .3
    SOL.location = (0, 4.0, -1.2976 + .1651 * e["amorti"] - .2235); SOL.hide_render = v.startswith(("rentre", "puits", "gp_plafond", "mi_course"))
    if "photo" in q: c = q["photo"]; R = np.array(c["R"]); pos = np.array(c["pos"]); X, Y, Z = VB @ R[0], VB @ R[1], -(VB @ R[2]); cam.data.lens = c["f"] / c["w"] * 36; ratio = c["h"] / c["w"]
    else:
        pos = np.array(q["pos"], float); f = np.array(q["vise"], float) - pos; f /= np.linalg.norm(f); r = np.cross(f, (0, 1., 0)); r /= np.linalg.norm(r); X, Y, Z = VB @ r, VB @ np.cross(r, f), -(VB @ f); ratio = q.get("ratio") or .78; cam.data.lens = 18 * ratio / q["champ"]
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, Y, Z, VB @ pos; cam.matrix_world = Matrix(M.tolist())
    if q.get("soleil") and not Q.get("sans_soleil"): SO.hide_render = False; SO.rotation_euler = Vector((VB @ np.array(q["soleil"], float)).tolist()).to_track_quat("Z", "Y").to_euler()
    else: SO.hide_render = True
    rend(os.path.join(OUT, Q.get("prefixe", "") + v + ".png"), W0, int(W0 * ratio))
print("FIN %.0f s" % (time.time() - T0))
