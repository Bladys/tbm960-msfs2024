# -*- coding: utf-8 -*-
"""Images de controle du train avant : memes vues avant et apres, cameras calees sur les photos, contexte facultatif (capot, ventre).
blender --background --python voir.py -- <fichier fini.blend> <dossier> [cle=valeur ...]
  vues=jante_g,phare,...   vues fixes de la table VUES (bas du fichier) ; vues=tout : toutes ; plusieurs separees par des virgules
  photos=gar_haut,28kemb   cameras des photos calees (T/train/cameras.json) : r_<nom>.png
  libre="nom;x,y,a;dx,dy,da;large;focale[;T]"  vue libre (T : centre et direction donnes dans le repere de la jambe) ; plusieurs separees par |
  etat=sortie,compression,braquage,roue        1,0,0,0 = pose ; compression "air" = detendu ; 0,air,0,0 = rentre
  contexte=fichier.blend;prefixe,prefixe|fichier2.blend;...    pieces d'autres fichiers finis (tout si pas de prefixe)
  seul=... cache=...       debuts de noms, groupes ou modules
  niveau=1                 le fichier est TBM960_TRAIN_EXPORT.blend : montre ce niveau de detail, train pose
  loin=8,10,13             a ces distances (m), exactement a l'echelle de l'ecran du joueur (1440 points de haut), 3/4 avant gauche puis droit ; loin_large=640
  gris=1  taille=1200  ech=48  prefixe=avant_   lumiere=jeu (soleil et ciel, comme le jeu) ou studio ; soleil=dx,dy,da ; force=3.2 ; ciel=.9 ; expo=0"""
import sys, os, math, json, time
sys.dont_write_bytecode = True
MOI = os.path.dirname(os.path.abspath(__file__)); T_ = os.path.dirname(os.path.dirname(os.path.dirname(MOI))); SRC = os.path.join(T_, "refonte", "avion", "src"); sys.path.insert(0, SRC)
import bpy, numpy as np
from mathutils import Matrix, Vector
import cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; BL, OUT = A[0], A[1]; Q = dict(a.split("=", 1) for a in A[2:]); IN = .0254; TR = os.path.join(T_, "train"); os.makedirs(OUT, exist_ok=True); PRE = Q.get("prefixe", "")
bpy.ops.wm.open_mainfile(filepath=BL); SC = bpy.context.scene; VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); VB = np.array(VB3)
for o in SC.objects:
    if o.type == "LIGHT": o.hide_render = True
PIECES = [o for o in SC.objects if o.type == "MESH" and "os" in o] if "niveau" not in Q else []
if "niveau" in Q:                                                                   # un niveau du fichier d'export : poses lues dans ses animations, avion pose et roue droite
    import mouvement_train as MV
    garde = {o.name for c in bpy.data.collections if c.name.startswith("TBM960_TRAIN_LOD" + Q["niveau"]) for o in c.all_objects}
    for o in SC.objects:
        if o.type == "MESH": o.hide_render = o.name not in garde or o.name.startswith(("ROUE_FLOUE", "ROUE_COLLISION"))
        an = o.animation_data
        if o.name in garde and an and an.action:
            im = MV.STATIQUE if an.action.name == "TRAIN_AVANT" else 0;
            SC.frame_set(int(round(im))); m = (o.location.copy(), o.rotation_quaternion.copy()); o["pose"] = [*m[0], *m[1]]
    for o in SC.objects:
        if "pose" in o: p = list(o["pose"]); o.animation_data_clear(); o.location = p[:3]; o.rotation_quaternion = p[3:]
    n = sum(len(o.data.loop_triangles) for o in SC.objects if o.type == "MESH" and not o.hide_render and (o.data.calc_loop_triangles() or 1)); print("niveau %s : %d triangles montres" % (Q["niveau"], n), flush=True)
for o in PIECES:                                                                    # les poses sont posees ici, pas par la ligne de temps
    if o.parent is not None: m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m
REPOS = {o.name: Matrix() for o in PIECES}


def pose(etat):
    M = K.etat(*etat)
    if bpy.data.objects.get("SOL_CTRL"): bpy.data.objects["SOL_CTRL"].location.z = 0 if etat[0] > .5 else -3.0                 # en vol, le sol est loin sous l'avion
    for o in PIECES:
        m = M[o["os"]]; B = np.eye(4); B[:3, :3] = VB @ m[:3, :3] @ VB.T; B[:3, 3] = VB @ m[:3, 3] * IN; o.matrix_world = Matrix(B.tolist())


def choisi(o, L): return any(o.name.startswith(n) or o["os"] == n or o.get("module", "") == n for n in L)


def lit_etat(t):
    E = t.split(","); return (float(E[0]), None if E[1] == "air" else float(E[1]), float(E[2]) if len(E) > 2 else 0., float(E[3]) if len(E) > 3 else 0.)


ETAT = lit_etat(Q.get("etat", "1,0,0,0"))
for o in PIECES:
    o.hide_render = ("seul" in Q and not choisi(o, Q["seul"].split(","))) or ("cache" in Q and choisi(o, Q["cache"].split(",")))
for bloc in Q.get("contexte", "").split("|"):
    if not bloc: continue
    f, _, p = bloc.partition(";"); p = tuple(x for x in p.split(",") if x)
    with bpy.data.libraries.load(f, link=False) as (a, b): b.objects = [n for n in a.objects if not p or n.startswith(p)]
    n = 0
    for o in b.objects:
        if o is None or o.type not in ("MESH", "EMPTY", "ARMATURE"): continue
        SC.collection.objects.link(o); n += o.type == "MESH"
    print("contexte %s : %d maillages" % (os.path.basename(f), n), flush=True)
if Q.get("gris"):
    g = bpy.data.materials.new("GRIS"); g.use_nodes = True; b = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.42, .42, .42, 1); b.inputs["Roughness"].default_value = .38
    for o in PIECES:
        for s in o.material_slots: s.material = g
TEX = [os.path.join(os.path.dirname(os.path.abspath(BL)), "texture"), os.path.join(T_, "refonte", "avion", "projet", "texture")]; perdues = []
for im in bpy.data.images:                                                              # un fichier fini garde les chemins du dossier ou il a ete fait : on les remet sur le dossier voisin
    if im.source != "FILE" or im.packed_file: continue
    f = bpy.path.abspath(im.filepath)
    if Q.get("texture") or not os.path.exists(f):
        g = next((os.path.join(d, os.path.basename(f.replace("\\", "/"))) for d in ([Q["texture"]] if Q.get("texture") else []) + TEX if os.path.exists(os.path.join(d, os.path.basename(f.replace("\\", "/"))))), None)
        if g: im.filepath = g; im.reload()
        else: perdues.append(f)
print("images introuvables : %s" % (perdues or "aucune"), flush=True)
SC.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type != "CPU"
    SC.cycles.device = "GPU"
except Exception as e: print(e)
SC.cycles.samples = int(Q.get("ech", 48)); SC.cycles.use_denoising = True; SC.cycles.use_adaptive_sampling = True; SC.cycles.max_bounces = 8; SC.render.image_settings.file_format = "PNG"; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; SC.view_settings.exposure = float(Q.get("expo", 0)); SC.render.use_persistent_data = True
JEU = Q.get("lumiere", "jeu") == "jeu"
w = bpy.data.worlds.new("CTRL"); SC.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1; nt.links.new(sx.outputs["Z"], mr.inputs[0])
rp = nt.nodes.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements
if JEU: e[0].position, e[0].color = 0, (.20, .19, .18, 1); e[1].position, e[1].color = 1, (.30, .46, .78, 1); q = e.new(.485); q.color = (.27, .26, .245, 1); q = e.new(.52); q.color = (.88, .92, .97, 1); q = e.new(.70); q.color = (.45, .62, .90, 1)
else: e[0].position, e[0].color = 0, (.17, .165, .16, 1); e[1].position, e[1].color = 1, (1.1, 1.14, 1.2, 1); q = e.new(.47); q.color = (.24, .23, .22, 1); q = e.new(.54); q.color = (.52, .55, .58, 1)
nt.links.new(mr.outputs[0], rp.inputs[0]); bg = nt.nodes.new("ShaderNodeBackground"); ow = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(rp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], ow.inputs[0]); bg.inputs[1].default_value = float(Q.get("ciel", .9 if JEU else .8))
cam = bpy.data.objects.new("CAM_CTRL", bpy.data.cameras.new("CAM_CTRL")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .005; cam.data.clip_end = 200
LU = [bpy.data.objects.new("L%d" % i, bpy.data.lights.new("L%d" % i, "AREA")) for i in range(3)] if not JEU else []
for l in LU: SC.collection.objects.link(l)
if JEU:
    s = bpy.data.lights.new("SOLEIL_CTRL", "SUN"); s.energy = float(Q.get("force", 3.4)); s.angle = math.radians(.8); s.color = (1, .96, .90); so = bpy.data.objects.new("SOLEIL_CTRL", s); SC.collection.objects.link(so)
    if Q.get("sol", "1") != "0":                                                    # un tarmac clair sous l'avion : il eclaire le ventre par en dessous, comme dans le jeu
        me = bpy.data.meshes.new("SOL_CTRL"); r = 12.0; y = K.SOL * IN; me.from_pydata([(-r, -r, y), (r, -r, y), (r, r, y), (-r, r, y)], [], [(0, 1, 2, 3)]); sol = bpy.data.objects.new("SOL_CTRL", me); SC.collection.objects.link(sol); m = bpy.data.materials.new("SOL_CTRL"); m.use_nodes = True; n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); n.inputs["Base Color"].default_value = (.24, .235, .225, 1); n.inputs["Roughness"].default_value = .9; me.materials.append(m)


def lumiere(centre, d, large, soleil=None):
    if JEU: v = VB3 @ Vector([float(x) for x in Q["soleil"].split(",")] if "soleil" in Q else soleil or (.9, 1.15, .75)); so.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); return
    c = VB3 @ Vector(centre) * IN; z = (VB3 @ Vector(d)).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x); R = max(large, 6) * IN * 2.0
    for l, (px, py, pz, en, t) in zip(LU, ((-.9, 1.0, 1.1, 1.0, .9), (1.2, -.35, .9, .35, .7), (.3, 1.1, -1.0, .8, .8))): v = x * px + y * py + z * pz; l.location = c + v * R; l.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); l.data.size = t * R; l.data.energy = 26 * en * R * R


def rend(f, W, H):
    SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.resolution_percentage = 100; SC.render.filepath = f; t0 = time.time()
    try: bpy.ops.render.render(write_still=True)
    except RuntimeError as e: print("carte graphique indisponible, processeur :", str(e)[:120]); SC.cycles.device = "CPU"; bpy.ops.render.render(write_still=True)
    print("RENDU %s %.0f s" % (f, time.time() - t0), flush=True)


def place(pos, cible, focale):
    """camera en pos (H, pouces) qui regarde cible."""
    p = VB3 @ Vector(pos) * IN; c = VB3 @ Vector(cible) * IN; z = (p - c).normalized(); up = Vector((0, 0, 1)); x = up.cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x); cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = focale; cam.data.shift_x = cam.data.shift_y = 0; cam.matrix_world = Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4()


W0 = int(Q.get("taille", 1200))


def vue(nom, centre, d, large, focale=85, ratio=.75, soleil=None):
    d = np.asarray(d, float) / np.linalg.norm(d); pos = np.asarray(centre, float) + d * large * focale / 36; place(pos, centre, focale); lumiere(centre, d, large, soleil); rend(os.path.join(OUT, PRE + nom + ".png"), W0, int(W0 * ratio))


SOL = K.SOL; t, dt = K.t, K.dt
# nom : (centre H, direction de l'objet vers l'oeil H, largeur vue en pouces, focale, etat ou None, soleil ou None)
VUES = dict(
    # joueur : debout a 1,5 m (oeil a 1,68 m du sol) puis accroupi (oeil a 0,85 m)
    joueur_g=("pos", (42., SOL + 66, -4.), (0, -36, -49), 35, None), joueur_d=("pos", (-42., SOL + 66, -4.), (0, -36, -49), 35, None),
    accroupi_g=("pos", (42., SOL + 33, -10.), (0, -36, -50), 35, None), accroupi_d=("pos", (-42., SOL + 33, -10.), (0, -36, -50), 35, None),
    face=("pos", (4., SOL + 30, 12.), (0, -36, -49), 42, None), dessous=("pos", (22., SOL + 10, -30.), (0, -26, -62), 26, None),
    # gros plans a 30 cm environ
    jante_g=((2.0, -47.6, -46.3), (1, .10, .22), 8.6, 50, None), jante_d=((-2.0, -47.6, -46.3), (-1, .12, .25), 8.6, 50, None),
    jante_g_pres=((2.4, -45.6, -45.0), (1, .25, .30), 4.2, 85, None), pneu=((0, -44, -41.5), (.35, .25, 1), 8, 50, None),
    phare=(t(1.82, 19.23, 4.62), dt(.12, .02, 1), 7.0, 60, None), phare_biais=(t(1.82, 19.23, 4.62), dt(.75, .25, 1), 6.5, 60, None),
    collier_face=(t(0, 15.2, 2.5), dt(.10, .05, 1), 8.5, 60, None), collier_g=(t(1.8, 13.8, .2), dt(1, .08, .25), 6.5, 60, None), collier_d=(t(-1.8, 13.8, .2), dt(-1, .08, .35), 6.5, 60, None),
    galet=(t(.8, 16.2, -3.4), dt(1, .10, -.15), 6.5, 60, None), compas=(t(0, 10.9, 4.6), dt(.9, .35, .9), 8, 60, None), fourche=(t(2.0, 7.2, .8), dt(.8, .25, 1), 8.5, 60, None),
    trappe_dehors=((7.2, -30.6, -66), (1, .10, .30), 46, 50, None), trappe_dedans=("pos", (21., -41., -58.), (-6.4, -28.5, -66), 32, None), trappe_dedans_ar=("pos", (16., -40., -98.), (-6.2, -28.5, -80), 32, None), trappe_dedans_g=("pos", (-21., -41., -58.), (6.4, -28.5, -66), 32, None),
    charniere=((6.6, -26.2, -65.), (-.75, -.55, .30), 9, 50, None), bielle=((4.0, -26.6, -69.8), (-.9, -.45, .35), 9, 50, None),
    plafond=((0, -11, -82), (.05, -1, .32), 17, 26, None), puits_ar=((0, -20, -88), (.12, -.55, 1), 18, 28, None), puits_av=("pos", (2., -37., -93.), (0, -16.5, -76), 35, None),
    verin=((-4.0, -18.5, -69), (.55, -.75, .25), 14, 40, None), direction=("pos", (5., -45., -78.), (0, -18, -58), 35, None),
    ferme=((0, -25.2, -66), (.55, -1, .25), 52, 60, (0., None, 0., 0.)), ferme_pres=((6.1, -25.2, -64), (.45, -1, .2), 9, 60, (0., None, 0., 0.)), ferme_ar=((2.5, -25.2, -84), (.30, -1, -.25), 20, 60, (0., None, 0., 0.)), ferme_loin=((0, -25.2, -66), (.9, -.45, .7), 70, 60, (0., None, 0., 0.)), mi_course=((0, -34, -66), (.9, -.10, .7), 64, 60, (.5, None, 0., 0.)),
)
if Q.get("vues"):
    for v in (VUES if Q["vues"] == "tout" else Q["vues"].split(",")):
        d = VUES[v]
        if d[0] == "pos":
            _, pos, cible, f, e = d; pose(ETAT if "etat" in Q or e is None else e); place(pos, cible, f); lumiere(cible, np.subtract(pos, cible), 30); rend(os.path.join(OUT, PRE + v + ".png"), W0, int(W0 * .85))
        else: c, di, large, f, e = d; pose(ETAT if "etat" in Q or e is None else e); vue(v, c, di, large, f)
for l in Q.get("libre", "").split("|"):
    if l:
        q = l.split(";"); c, d = ([float(x) for x in q[i].split(",")] for i in (1, 2)); c, d = (t(*c), dt(*d)) if len(q) > 5 and q[5] == "T" else (c, d); pose(ETAT); vue(q[0], c, d, float(q[3]), float(q[4]) if len(q) > 4 else 60)
for d in Q.get("loin", "").split(","):
    if d:
        pose(ETAT); L = int(Q.get("loin_large", 640)); F = 1590.0                        # un pixel a la distance d vaut d / F metres (champ de vision du joueur, mesure sur sa capture)
        for cote, s in (("g", 1), ("d", -1)):
            c = np.array([0, -36., -52.]); v = np.array([s * .62, .19, .76]); v /= np.linalg.norm(v); place(c + v * float(d) / IN, c, 36 * F / L); lumiere(c, v, 60); rend(os.path.join(OUT, PRE + "loin%s_%s.png" % (d, cote)), L, int(L * .8))
if "photos" in Q:
    cams, vues = (json.load(open(os.path.join(TR, f))) for f in ("cameras.json", "vues.json"))
    if os.path.exists(os.path.join(MOI, "cameras_moi.json")): x = json.load(open(os.path.join(MOI, "cameras_moi.json"))); cams.update(x["cameras"]); vues.update(x["vues"])
    for v in Q["photos"].split(","):
        q = vues[v]; c = cams[q["photo"]]; pose(ETAT if "etat" in Q else (ETAT[0], c.get("compression", 0.), c.get("braquage", 0.), 0.)); W, H = 1172, 938; k = q["w"] / W; f = c["f"]; cx, cy = c["c"]
        R = Matrix(c["R"]); t0 = Vector(c["t"]); pos = -(R.transposed() @ t0); M = (VB3 @ R.transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ pos) * IN; cam.matrix_world = M
        cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = f / q["w"] * 36; cam.data.shift_x = .5 - (cx - q["x0"]) / q["w"]; cam.data.shift_y = ((cy - q["y0"]) - H * k / 2) / q["w"]; ce = Vector((0, -34, -50)); lumiere(ce, (pos - ce).normalized(), 34); rend(os.path.join(OUT, PRE + "r_%s.png" % v), W, H)
