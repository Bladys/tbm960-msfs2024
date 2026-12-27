# -*- coding: utf-8 -*-
"""Vues de la zone peaux et vitrages, dans l'avion entier. bl vues_pv.py <fuselage fini.blend> <vues.json> <dossier images> [prefixe=avant_] [remplace=peau,vitrage,karman,immat] [ensemble=0] [passes=40] [seulement=nom,nom]
vues.json : {nom: {"cam": "user1" | "user2" | {"oeil": [x,y,a], "vise": [x,y,a], "focale": 35} | {"centre": .., "dir": .., "large": ..}, "mode": "jeu|gris|zebre|fil|jour", "etat": "cabine:1", "taille": "1600x900", "expo": 0}}   (repere H, pouces)
Reprend outils/regarde.py (ouverture, contexte, ouvrants, decalcomanies sur la peinture dessous) et y ajoute : l'avion entier (moteur, ailes, trains), la camera des photos du joueur, les rayures de reflet, le fil de fer, le contre-jour."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import suite; suite.passe(os.path.dirname(os.path.abspath(__file__)))
A0 = sys.argv[sys.argv.index("--") + 1:]; FB, VJ, DI = A0[:3]; OP = dict(a.split("=", 1) for a in A0[3:] if "=" in a); R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); J = os.path.join(R, "avion", "projet"); os.makedirs(DI, exist_ok=True)
FUS = os.path.join(J, "TBM960_FUSELAGE.blend"); memes = os.path.normcase(os.path.abspath(FB)) == os.path.normcase(os.path.abspath(FUS)); arg = [FB, os.path.join(DI, "_.png"), "passes=" + OP.get("passes", "40"), "ciel=" + OP.get("ciel", ".8")] + ([] if memes else ["contexte=" + OP.get("contexte", FUS), "remplace=" + OP.get("remplace", "peau,vitrage,karman,immat")])
arg.append("lampes=0,30,-135,10;0,31,-185,14;0,31,-240,14"); sys.argv = ["regarde.py", "--"] + arg; f = os.path.join(R, "outils", "regarde.py"); src = open(f, encoding="utf-8").read(); a = 'toles()\nif "etat" in O'; assert src.count(a) == 1; a2 = 'if "centre" in O or not ("photos" in O or "video" in O)'; assert src.count(a2) == 1
import bpy, numpy as np
from mathutils import Vector, Matrix
G = {"__file__": f, "__name__": "regarde_pv"}; avant, apres = src.split(a); a3 = "            for l in f.loop_indices: r = p[me.loops[l].vertex_index] - tri[0];"; assert avant.count(a3) == 1
avant = avant.replace(a3, "            if BORNE(o, me, f, p, I, A_, i, L, c): n_ += 1; continue\n" + a3)


def BORNE(o, me, f, p, I, A_, i, L, c):
    """couleur de la peau sous une bande, sans sortir de l'ilot : regarde.py prolonge le triangle du milieu jusqu'aux coins de la face, donc au-dela du bord d'une peau il lit le fond de la planche."""
    import numpy as np
    def bary(q, tri, serre):
        e1, e2, r = tri[1] - tri[0], tri[2] - tri[0], q - tri[0]; a, b, d = e1 @ e1, e1 @ e2, e2 @ e2; k = max(a * d - b * b, 1e-18); s, t = (d * (r @ e1) - b * (r @ e2)) / k, (a * (r @ e2) - b * (r @ e1)) / k
        if serre: s, t = max(s, 0), max(t, 0); z = max(s + t, 1); s, t = s / z, t / z
        return s, t
    m, tri, uv = I[i]; F_ = lambda u, st: u[0] + st[0] * (u[1] - u[0]) + st[1] * (u[2] - u[0]); T_ = []
    for l in f.loop_indices:
        q = p[me.loops[l].vertex_index]; loin = F_(uv, bary(q, tri, False)); x, _, j, _ = A_.find_nearest(Vector(q)); w = None
        if j is not None and I[j][0] is m:
            w = F_(I[j][2], bary(np.array(x), I[j][1], True))
            if np.abs(w - loin).max() > .004: w = None
        w = F_(uv, bary(q, tri, True)) if w is None else w; L.data[l].uv = w; T_.append((loin, w))
    if abs(c[1] / IN - 170.5) < .3: SUSPECTS.append((o.name, m, c.copy(), T_))
    return True


from mathutils import Vector
SUSPECTS = []; G["BORNE"] = BORNE; IN = .0254; exec(compile(avant, f, "exec"), G); SC = bpy.context.scene; base = G["base"]; B = G["B"]; IN = .0254
if OP.get("ensemble", "1") == "1":                                                # le reste de l'avion : moteur, helice, ailes, trains (sans le groupe de parc ni les cales)
    deja = {base(o.name) for o in bpy.data.objects}
    with bpy.data.libraries.load(os.path.join(J, "TBM960_ENSEMBLE.blend"), link=False) as (x, y): y.objects = x.objects
    N = [o for o in y.objects if o is not None and o.type not in ("LIGHT", "CAMERA")]; GPU = ("blocs", "caisse", "chassis", "interieur", "pupitre", "cable", "marquages", "roue_princ_gpu")
    for o in N:
        SC.collection.objects.link(o); n = base(o.name)
        if o.type == "MESH" and (n in deja or o.get("module") in GPU or n.startswith(("GPU", "CALE", "CHAINE", "CAISSE", "CHASSIS", "PUPITRE", "ARCEAU", "INT_", "CABLE", "MARQUAGE", "ETIQUETTE_GPU"))): o.hide_render = True
    print("ensemble : %d objets" % len(N))
    for o in N:
        if o.type == "ARMATURE" or (o.type == "MESH" and o.find_armature()): pass
    if "sans" in OP:
        for o in N:
            if o.type == "MESH" and base(o.name).startswith(tuple(OP["sans"].split(","))): o.hide_render = True
for v in [x for x in OP.get("voisins", "").split(";") if x]:                       # essais finis des autres auteurs : voisins=<fichier.blend>@<modules>;...   leurs pieces remplacent celles du contexte
    fic, mods = v.rsplit("@", 1); mods = set(mods.split(",")); im0 = set(bpy.data.images); avant_ = [o for o in SC.objects if o.type == "MESH"]
    with bpy.data.libraries.load(fic, link=False) as (x, y): y.objects = x.objects
    N = [o for o in y.objects if o is not None and o.type not in ("LIGHT", "CAMERA")]; k = 0
    for o in avant_:
        if o.get("module") in mods: o.hide_render = True
    for o in N:
        SC.collection.objects.link(o)
        if o.type == "MESH":
            if o.get("module") in mods: k += 1
            else: o.hide_render = True
    G["groupe"](N); tx = os.path.join(os.path.dirname(os.path.abspath(fic)), "texture")
    for im in set(bpy.data.images) - im0:
        t = os.path.join(tx, os.path.basename(im.filepath.replace("\\", "/")))
        if im.filepath and os.path.exists(t): im.filepath = t; im.reload()
    print("voisins %s : %d pieces de %s" % (os.path.basename(os.path.dirname(os.path.dirname(fic))), k, ",".join(sorted(mods))))
for im in bpy.data.images:                                                       # images de l'avion assemble : reprises dans projet/texture quand leur ancien dossier n'existe plus
    if im.filepath and not os.path.exists(bpy.path.abspath(im.filepath)):
        t = os.path.join(J, "texture", os.path.basename(im.filepath.replace("\\", "/")))
        if os.path.exists(t): im.filepath = t; im.reload()
if "ajoute" in OP:                                                               # apercu d'un module juste construit (essai_module_peau.py), sans cuisson : une couleur unie par finition ; bandes, verres et reliefs avec leurs vraies matieres
    SF = os.path.join(R, "avion", "src", "fuselage"); sys.path[:0] = [SF, os.path.dirname(SF)]; import msfs, jeux_fus as JF, finitions as FI
    msfs.active(); TX = os.path.join(os.path.dirname(os.path.abspath(FB)), "texture"); M = msfs.materiaux_fuselage(TX if os.path.isdir(TX) else os.path.join(J, "texture")); UNIS = {}
    for fic in OP["ajoute"].split(","):
        with bpy.data.libraries.load(fic, link=False) as (x, y): y.objects = x.objects
        neufs = [o for o in y.objects if o is not None and o.type == "MESH"]; noms = {base(o.name) for o in neufs}
        for o in [o for o in bpy.data.objects if o.type == "MESH" and o not in neufs and (base(o.name) in noms or base(o.name).startswith(tuple(OP.get("oter", "~").split(","))))]: bpy.data.objects.remove(o)
        for o in neufs:
            SC.collection.objects.link(o); me = o.data; l = o["atlas"]; fins = [m.name.split(".")[0] if m else "" for m in me.materials]
            if l == "V" or l in "HNURE": q = M[fins[0] if l == "V" else l]; me.materials.clear(); me.materials.append(q); me.polygons.foreach_set("material_index", [0] * len(me.polygons)); msfs.couleur_blanche(me); continue
            for i, fi in enumerate(fins):
                if fi not in UNIS:
                    m = bpy.data.materials.new("UNI_" + fi); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); c = FI.F.get(fi, ((.5, .5, .5), .4, 0)); peint = fi.startswith("peinture_ext") or fi in ("capot_ext",); p.inputs["Base Color"].default_value = (*(float(v) for v in ((.62, .63, .64) if peint else c[0])), 1); p.inputs["Roughness"].default_value = float(c[1]); p.inputs["Metallic"].default_value = float(c[2]); UNIS[fi] = m
                me.materials[i] = UNIS[fi]
        print("ajoutes :", len(neufs), "finitions", sorted(UNIS))
if OP.get("hublots", "").endswith(".png"):                                        # essai d'une image de verre, a l'echelle que verres_uv.py donne au jeu : 1 = 40 pouces
    neuve = bpy.data.images.load(OP["hublots"]); nb = 0
    for m in bpy.data.materials:
        for x in [x for x in (m.node_tree.nodes if m.node_tree else []) if x.type == "TEX_IMAGE" and x.image and "HUBLOTS_ALBD" in x.image.name + x.image.filepath]:
            x.image = neuve; u = m.node_tree.nodes.new("ShaderNodeUVMap"); u.uv_map = "UVMap"; g = m.node_tree.nodes.new("ShaderNodeMapping"); g.inputs["Scale"].default_value = (1 / 40, 1 / 40, 1); m.node_tree.links.new(u.outputs[0], g.inputs[0]); m.node_tree.links.new(g.outputs[0], x.inputs[0]); nb += 1
    print("image de verre posee dans", nb, "noeuds")
elif "hublots" in OP:                                                              # essai de teinte des hublots : r,v,b,a de 0 a 255 (sRGB)
    c = [int(x) / 255 for x in OP["hublots"].split(",")]
    for im in list(bpy.data.images):
        if "HUBLOTS_ALBD" in im.name or "HUBLOTS_ALBD" in im.filepath: im.source = "GENERATED"; im.generated_width = im.generated_height = 64; im.generated_color = [x if i == 3 else ((x + .055) / 1.055) ** 2.4 for i, x in enumerate(c)]; im.pixels = c * 4096; im.update(); print("teinte des hublots", im.name, c)
LAMPES = [o for o in SC.objects if o.type == "LIGHT" and o.name.startswith("APPOINT")]
G["toles"]()
def bilan_bord():
    import numpy as np
    C = {}; n = pire = 0
    for nom, m, c, T_ in SUSPECTS:
        if m.name not in C:
            x = next((x for x in m.node_tree.nodes if x.type == "TEX_IMAGE" and x.image and "ALBD" in x.image.name + x.image.filepath), None); im = x and x.image; C[m.name] = im and np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], -1)
        A = C[m.name]
        if A is None: continue
        g = lambda u: float(A[int(u[1] % 1 * A.shape[0]) % A.shape[0], int(u[0] % 1 * A.shape[1]) % A.shape[1], :3].mean()); e = max(g(w) - g(l) for l, w in T_); n += 1
        if e > .15:
            pire += 1
            if pire < 9: print("bord -170.5 :", nom, m.name, "x %.1f y %.1f" % (c[0] / IN, c[2] / IN), "prolonge", [round(g(l), 2) for l, _ in T_], "borne", [round(g(w), 2) for _, w in T_])
    print("bord -170.5 : %d faces, %d lisaient le fond de la planche" % (n, pire), flush=True)
bilan_bord() if SUSPECTS else None
cam = G["cam"]; SC.view_layers[0].material_override = None


def emission(nom, faire):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(e.outputs[0], o.inputs[0]); faire(nt, e); return m


def zebre(nt, e):
    t = nt.nodes.new("ShaderNodeTexCoord"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(t.outputs["Reflection"], s.inputs[0])
    def M(op, a, b=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    h = M("SQRT", M("ADD", M("MULTIPLY", s.outputs[0], s.outputs[0]), M("MULTIPLY", s.outputs[1], s.outputs[1]))); x = M("MULTIPLY", M("ARCTAN2", s.outputs[2], h), 14 * 2 * math.pi / 1.6); y = M("GREATER_THAN", M("SINE", x), 0); z = M("ADD", M("MULTIPLY", y, .80), .06); c = nt.nodes.new("ShaderNodeCombineColor"); [nt.links.new(z, c.inputs[i]) for i in range(3)]; nt.links.new(c.outputs[0], e.inputs[0])


def fil(nt, e):
    w = nt.nodes.new("ShaderNodeWireframe"); w.use_pixel_size = True; w.inputs[0].default_value = 1.1; g = nt.nodes.new("ShaderNodeNewGeometry"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Normal"], s.inputs[0]); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .3; r = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(lw.outputs["Facing"], r.inputs[0]); r.inputs[3].default_value = .78; r.inputs[4].default_value = .30
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; en = [x for x in m.inputs if x.type == "RGBA"]; nt.links.new(w.outputs[0], m.inputs[0]); cc = nt.nodes.new("ShaderNodeCombineColor"); [nt.links.new(r.outputs[0], cc.inputs[i]) for i in range(3)]; nt.links.new(cc.outputs[0], en[0]); en[1].default_value = (.02, .05, .25, 1); nt.links.new(next(x for x in m.outputs if x.type == "RGBA"), e.inputs[0])


def gris_():
    m = bpy.data.materials.new("GRIS"); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (.42, .42, .42, 1); p.inputs["Roughness"].default_value = .28; return m


MODES = dict(zebre=emission("ZEBRE", zebre), fil=emission("FIL", fil), gris=gris_(), jour=emission("NOIR", lambda nt, e: e.inputs[0].__setattr__("default_value", (0, 0, 0, 1)))); fond = SC.world.node_tree.nodes; bg = next(x for x in fond if x.type == "BACKGROUND"); f0 = float(bg.inputs[1].default_value); vis0 = {o.name: o.hide_render for o in SC.objects}


PH = json.load(open(os.path.join(R, "avion", "src", "fuselage", "photos_fus.json"), encoding="utf-8"))["cameras"]; CADRES, NOM = {}, [""]


def pose_cam(c):
    d = cam.data; d.sensor_fit = "HORIZONTAL"; d.sensor_width = 36; d.shift_x = d.shift_y = 0
    if isinstance(c, dict) and "photo" in c:                                        # camera d'une photo calee, cadre autour d'un point de l'avion ; a mettre a cote de la photo avec cote_photo.py
        q = PH[c["photo"]]; R3 = np.array(q["R"]); e = R3 @ (np.array(c["centre"], float) - q["pos"]); z = abs(e[2]); w = float(c["large"]) * q["f"] / z; W, H = c.get("px", [1200, 900]); k = w / W; cx, cy = q["w"] / 2, q["h"] / 2; x0, y0 = cx + q["f"] * e[0] / z - w / 2, cy + q["f"] * e[1] / z - H * k / 2
        VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); M = (VB3 @ Matrix(q["R"]).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ Vector(q["pos"])) * IN; cam.matrix_world = M; d.lens = q["f"] / w * 36; d.shift_x = .5 - (cx - x0) / w; d.shift_y = ((cy - y0) - H * k / 2) / w
        CADRES[NOM[0]] = dict(photo=c["photo"], x0=x0, y0=y0, k=k, W=W, H=H); json.dump(CADRES, open(os.path.join(DI, OP.get("prefixe", "") + "cadres.json"), "w")); return (W, H)
    if isinstance(c, str):                                                          # camera calee sur une photo du joueur
        p = np.load("H:/TBM 980/TBM 960/TBM projet tempo/" + ("pause_2412/retour_2512/cam1.npy" if c == "user1" else "refonte/exterieur/travail/cam2c.npy")); W, H = (2000, 879) if c == "user1" else (619, 786); k = 1.0; cy, cp, ro = p[3], p[4], p[5]
        a = np.array([math.sin(cy) * math.cos(cp), math.sin(cp), math.cos(cy) * math.cos(cp)]); r = np.cross(a, (0, 1.0, 0)); r /= np.linalg.norm(r); h = np.cross(r, a); r, h = math.cos(ro) * r + math.sin(ro) * h, -math.sin(ro) * r + math.cos(ro) * h
        g = lambda v: Vector((v[0], -v[2], v[1])); M = Matrix((g(r), g(h), -g(a))).transposed().to_4x4(); M.translation = g(p[:3] * k); cam.matrix_world = M; d.lens = p[6] / W * 36; d.shift_x = .5 - p[7] / W; d.shift_y = (p[8] - H / 2) / W; return (W, H)
    if "oeil" in c:
        p = B(c["oeil"]) * IN; z = (p - B(c["vise"]) * IN).normalized(); d.lens = c.get("focale", 35)
    else:
        z = B(c["dir"]).normalized(); d.lens = c.get("focale", 70); p = B(c["centre"]) * IN + z * float(c["large"]) * IN * d.lens / 36
    h = Vector((0, 0, 1)) if abs(z.z) < .98 else Vector((0, 1, 0)); x = h.cross(z).normalized(); y = z.cross(x); cam.matrix_world = Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4(); return None


def monde_raye():
    """mode miroir : vrai miroir dans un monde raye (celui du juge) ; les pieces s'y refletent l'une dans l'autre, ce que le jeu ne fait pas."""
    w = bpy.data.worlds.new("RAYE"); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeBackground"); o = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(e.outputs[0], o.inputs[0]); zebre(nt, e); t = next(n for n in nt.nodes if n.type == "TEX_COORD"); s = next(n for n in nt.nodes if n.type == "SEPXYZ"); nt.links.new(t.outputs["Generated"], s.inputs[0]); return w


def miroir_(): m = bpy.data.materials.new("MIROIR"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); g = nt.nodes.new("ShaderNodeBsdfAnisotropic"); g.inputs["Roughness"].default_value = 0; o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(g.outputs[0], o.inputs[0]); return m


MODES["miroir"] = miroir_(); MONDES = dict(miroir=monde_raye()); W0 = SC.world
V = json.load(open(VJ, encoding="utf-8")); pre = OP.get("prefixe", ""); etat = None; seuls = OP.get("seulement", "").split(",") if "seulement" in OP else None
for nom, v in V.items():
    if nom.startswith("_") or (seuls and nom not in seuls): continue
    e = v.get("etat", "")
    if e != etat: G["pose_etat"](G["lit"](e)); etat = e
    NOM[0] = nom; t = pose_cam(v["cam"]); W, H = (int(x) for x in v["taille"].split("x")) if "taille" in v else (t or (1500, 940)); SC.render.resolution_x, SC.render.resolution_y = W, H; m = v.get("mode", "jeu"); SC.view_layers[0].material_override = MODES.get(m); SC.cycles.samples = int(OP.get("passes", 40)) if m in ("jeu", "gris") else 6; SC.cycles.use_denoising = m in ("jeu", "gris")
    SC.view_settings.view_transform = "AgX" if m in ("jeu", "gris") else "Standard"; SC.view_settings.look = "AgX - Medium High Contrast" if m in ("jeu", "gris") else "None"; SC.view_settings.exposure = float(v.get("expo", 0)); bg.inputs[1].default_value = 30.0 if m == "jour" else f0
    for o in LAMPES: o.hide_render = not v.get("dedans")
    for o in SC.objects:                                                            # sans matiere propre, une decalcomanie cache la peau ; un verre aussi
        if o.type != "MESH": continue
        q = next((x for x in o.data.materials if x), None); q = q.name if q else ""; o.hide_render = vis0.get(o.name, False) or (m != "jeu" and (q.startswith("TOLE_SUR_") or "TOLE" in q or "ETIQUETTES" in q or "COUTURES" in q or "Registration" in q or (m == "jour" and any(k in q for k in ("PARE_BRISE", "HUBLOTS", "VITRE", "LIGHT")))))
    SC.world = MONDES.get(m, W0)
    if "garde" in v:
        for o in SC.objects:
            if o.type == "MESH" and not base(o.name).startswith(tuple(v["garde"].split(","))): o.hide_render = True
    if "cache" in v:
        for o in SC.objects:
            if o.type == "MESH" and base(o.name).startswith(tuple(v["cache"].split(","))): o.hide_render = True
    SC.render.filepath = os.path.join(DI, pre + nom + ".png"); bpy.ops.render.render(write_still=True); print("image", SC.render.filepath, flush=True)
