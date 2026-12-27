# -*- coding: utf-8 -*-
"""ensemble.py : lumiere d'ensemble du poste. Pour chaque zone, la lumiere du ciel qui arrive vraiment sur chaque point : par les vitres, apres trois rebonds, avec toutes les autres zones et la peau de l'avion comme ecrans.

Dans le jeu, une piece ne sait qu'elle est a l'ombre que par sa carte d'occlusion : sans cela, plancher, palonniers et rails refletent le bleu du ciel. Le rapport entre cette lumiere et celle de la planche multiplie l'occlusion (rouge de _COMP) des cartes EXPORTEES ; les fichiers des zones ne changent pas.

blender -b --factory-startup -t 4 --python ensemble.py -- [zones=a,b] [taille=2048] [ech=20]      -> socle/ensemble/<zone>.npy et <zone>.json
python ensemble.py bilan                                                       -> chiffres par zone
python ensemble.py applique <carte _COMP.png de la zone> <zone> <sortie.png>    -> carte exportee
"""
import hashlib, json, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(ICI); SORT = os.path.join(ICI, "ensemble")
if ICI not in sys.path: sys.path.insert(0, ICI)
import numpy as np
REF = ("planche_centre", "planche_cotes"); MINI, GAMMA = .16, .75; LISSAGE = float(os.environ.get("TBM_LISSAGE", 2.5)); SOL = 2e-4; EXT = os.path.join(D, "zones", "coque", "travail", "ext_mesh.npz")
SANS = ("CABINE_", "PP_ACC", "PP_BAGUE", "PP_BORDS", "PP_BOUCHE", "PP_BOUTON", "PP_COUT", "PP_FERR", "PP_GACH", "PP_GARN", "PP_HAB", "PP_LEV", "PP_PLAC", "PP_PLAQUE", "PP_TIR", "PP_VOY", "VITRE_DROITE_AER", "VITRE_DROITE_CADRE_INT", "VITRE_PB_CADRE_INT", "VITRE_PB_DEG", "VITRE_PB_MONTANT_INT", "VITRE_PILOTE_AER", "VITRE_PILOTE_CADRE_INT", "ETIQUETTE_PP", "EQ_", "MP_"); VITRES = ("VITRE_DROITE", "VITRE_PILOTE", "VITRE_PB_D", "VITRE_PB_G", "PARE_BRISE_D", "PARE_BRISE_G")


# ------------------------------------------------------------------ dans Blender
def simple(m, c, emet=0.0, clair=False):
    """Matiere mate toute simple (ou transparente), avec une image cible pour la cuisson."""
    if not m.node_tree: m.use_nodes = True
    n = m.node_tree; n.nodes.clear(); s = n.nodes.new("ShaderNodeOutputMaterial")
    if clair: b = n.nodes.new("ShaderNodeBsdfTransparent")
    elif emet: b = n.nodes.new("ShaderNodeEmission"); b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = emet
    else: b = n.nodes.new("ShaderNodeBsdfDiffuse"); b.inputs[0].default_value = (*c, 1)
    n.links.new(b.outputs[0], s.inputs[0]); i = n.nodes.new("ShaderNodeTexImage"); i.name = "CIBLE"; n.nodes.active = i


FIXES_PORTE = ("PP_CADRE", "PP_SEUIL", "PP_POCHES")            # pieces PP_ qui restent sur le fuselage quand la porte pilote s'ouvre
ECRANS6 = os.environ.get("TBM_ECRANS") or os.path.join(os.path.dirname(D), "refonte", "porte6", "montage", "ecrans6.npz")            # pieces interieures ACTUELLES du fuselage, portes fermees (refonte/porte6/src/ensemble_fus.py ecrans)


def _objet(nom, V, F, c=(.45, .45, .43)):
    import bpy
    me = bpy.data.meshes.new(nom); me.from_pydata(np.vstack(V).tolist() if V else [], [], F); m = bpy.data.materials.new(nom); simple(m, c); me.materials.append(m); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o


def peau(sauf=()):
    """Peau de l'avion autour du poste, vitres ouvertes, en deux objets : fuselage, porte pilote. sauf : pieces fournies autrement (jamais deux fois la meme)."""
    import repere as R
    z = np.load(EXT); L = ([], [], [0]), ([], [], [0])
    for n in sorted({x[:-2] for x in z.files if x.endswith("|v")}):
        if n.startswith(SANS) or n in VITRES or n.startswith(("VITRE_HUBLOT_F", "VITRE_HUBLOT_R")) or n in sauf: continue
        V, F, k = L[n.startswith(("PP_", "VITRE_PILOTE")) and not n.startswith(FIXES_PORTE)]; v = z[n + "|v"]; V.append(R.h_vers_blender(v)); F += (z[n + "|t"] + k[0]).tolist(); k[0] += len(v)
    return _objet("PEAU", *L[0][:2]), _objet("PEAU_PORTE", *L[1][:2])


def fond():
    """Fond de cabine faiblement eclaire a a = -170."""
    import bpy, repere as R
    q = bpy.data.meshes.new("FOND"); q.from_pydata([tuple(x) for x in R.h_vers_blender(np.array([(27, -28, -170), (-27, -28, -170), (-27, 37, -170), (27, 37, -170)], float))], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new("FOND"); simple(m, (1, .98, .94), emet=.12); q.materials.append(m); f = bpy.data.objects.new("FOND", q); bpy.context.scene.collection.objects.link(f); return f


def exterieur():
    """Ce qui entoure les zones du poste : peau, interieur du fuselage, fond de cabine."""
    import repere as R
    if os.path.exists(ECRANS6):
        z = np.load(ECRANS6); N = sorted({x[:-2] for x in z.files if x.endswith("|v")}); C = {}
        for n in N: V, F, k = C.setdefault(tuple(np.round(z[n + "|c"], 3).tolist()), ([], [], [0])); v = z[n + "|v"]; V.append(R.h_vers_blender(v)); F += (z[n + "|t"] + k[0]).tolist(); k[0] += len(v)
        print("  ecrans du fuselage : %d pieces de %s (%s)" % (len({n.split("#")[0] for n in N}), os.path.basename(ECRANS6), time.strftime("%d/%m %H:%M", time.localtime(os.path.getmtime(ECRANS6)))), flush=True); return [*peau({n.split("#")[0] for n in N}), *(_objet("PEAU_%02d" % i, V, F, c) for i, (c, (V, F, _)) in enumerate(C.items())), fond()]
    V, F, k = [], [], 0; s6 = os.path.join(os.path.dirname(D), "refonte", "porte6", "montage", "semis6.npz")            # ancien chemin : garde pour refaire la lumiere de la copie 6
    if os.path.exists(s6):
        z = np.load(s6)
        for n in sorted({x[:-2] for x in z.files if x.endswith("|v")}):
            if not n.startswith(("PP6_MONTANT", "PP6_PAROI", "PP6_PARE", "PP6_ACCOU", "CABINE_GARNI", "CABINE_MUR", "CABINE_PLAFOND")) or n == "CABINE_PLAFONNIERS": continue
            v = z[n + "|v"]; V.append(R.h_vers_blender(v)); F += (z[n + "|t"] + k).tolist(); k += len(v)
    return [*peau(), _objet("PEAU_INT", V, F), fond()]


def ciel():
    """Ciel blanc uniforme, sol a 30 %."""
    import bpy
    S = bpy.context.scene; w = S.world or bpy.data.worlds.new("monde"); S.world = w
    if not w.node_tree: w.use_nodes = True
    n = w.node_tree; n.nodes.clear(); o = n.nodes.new("ShaderNodeOutputWorld"); b = n.nodes.new("ShaderNodeBackground"); g = n.nodes.new("ShaderNodeTexCoord"); s = n.nodes.new("ShaderNodeSeparateXYZ"); r = n.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = -.06; r.inputs[2].default_value = .06; r.inputs[3].default_value = .3; r.inputs[4].default_value = 1.0; n.links.new(g.outputs["Generated"], s.inputs[0]); n.links.new(s.outputs[2], r.inputs[0]); n.links.new(r.outputs[0], b.inputs[1]); b.inputs[0].default_value = (1, 1, 1, 1); n.links.new(b.outputs[0], o.inputs[0])


def matieres_simples(Z):
    """Toutes les matieres deviennent des couleurs mates, vitres et gravures transparentes."""
    import bpy, atelier as A, matieres as MA
    defaut = dict(coque=(150, 143, 128), planche_centre=(38, 39, 42), planche_cotes=(38, 39, 42), console=(120, 120, 118), volants=(32, 32, 34), plafond=(60, 60, 62), sieges=(150, 128, 100))
    for m in list(bpy.data.materials):
        n = m.name.split(".")[0].split("__")[0]
        if n == "FOND" or n.startswith("PEAU"): continue
        z = next((z for z, v in A.ZONES.items() if v == n), None); c = MA.F[n][0] if n in MA.F else defaut[z] if z else (12, 12, 13) if n.startswith(("TBM960_ECRAN", "CKP_VOYANTS")) else (110, 105, 98); simple(m, MA.lin(c), clair=n in ("CKP_VERRE", "CKP_GRAVURES"))


def cache_annexes(Z, autour=()):
    """Formes hautes, lampes, camera, voyants et textes ne font pas d'ombre."""
    import bpy
    dedans = {o.name for O in Z.values() for o in O} | {o.name for o in autour}
    for o in bpy.data.objects:
        if o.name not in dedans: o.hide_render = True
    for O in Z.values():
        for o in O: o.hide_render = "LUM_" in o.name or o.name.endswith(("_LUM", "_GRAV", "_GRAVURES")) or o.name == "COQ_ARRIERE_PROVISOIRE"


def choisit(a, b, ech):
    """Reunit deux cuissons de faces ecrites dans les deux ordres : meme face, la moyenne (le plus grand des deux remonterait le bruit) ; deux faces differentes, la plus eclairee."""
    from math import sqrt
    m = (a + b) / 2; G = lambda x, k=2: sum(np.roll(x, (i, j), (0, 1)) for i in range(-k, k + 1) for j in range(-k, k + 1)) / (2 * k + 1) ** 2; w = G((a > 0).astype(np.float32)); da, db = G(a) / np.maximum(w, 1e-6), G(b) / np.maximum(w, 1e-6)
    return np.where(np.abs(da - db) > np.maximum(.35 * np.maximum(da, db), .15 * .0558 / sqrt(ech / 20)), np.where(da > db, a, b), m)


def renverse(e):
    """La meme maille, faces ecrites dans l'ordre inverse. Quand deux faces partagent les memes pixels (dessus et dessous d'une sangle), la cuisson garde la derniere ecrite : une fois sur deux le dessous, colle au siege et noir. Cuire dans les deux ordres et garder le plus clair rend la face qui se voit."""
    import bpy
    me = e.data; n, l = len(me.polygons), len(me.loops); st, tt, mi, vi, uv, no = np.zeros(n, np.int32), np.zeros(n, np.int32), np.zeros(n, np.int32), np.zeros(l, np.int32), np.zeros(l * 2, np.float32), np.zeros(l * 3, np.float32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); me.polygons.foreach_get("material_index", mi); me.loops.foreach_get("vertex_index", vi); me.uv_layers[0].data.foreach_get("uv", uv); me.corner_normals.foreach_get("vector", no); V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V)
    st, tt, mi = st[::-1], tt[::-1], mi[::-1]; k = np.r_[0, np.cumsum(tt)[:-1]].astype(np.int32); g = np.repeat(st - k, tt) + np.arange(l); m = bpy.data.meshes.new(e.name + "_INV"); m.vertices.add(len(V) // 3); m.vertices.foreach_set("co", V); m.loops.add(l); m.loops.foreach_set("vertex_index", vi[g].astype(np.int32)); m.polygons.add(n); m.polygons.foreach_set("loop_start", k); m.polygons.foreach_set("loop_total", tt.astype(np.int32)); u = m.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", uv.reshape(-1, 2)[g].ravel())
    for x in me.materials: m.materials.append(x)
    m.polygons.foreach_set("material_index", mi.astype(np.int32)); m.polygons.foreach_set("use_smooth", np.ones(n, bool)); m.update(calc_edges=True); m.normals_split_custom_set(no.reshape(-1, 3)[g].tolist()); o = bpy.data.objects.new(m.name, m); bpy.context.scene.collection.objects.link(o); return o


def cuit(Z, zones, taille=2048, ech=20):
    import bpy, atelier as A, cuire as CU, matieres as MA, assemble as AS, rendu as RE
    S = bpy.context.scene; S.render.engine = "CYCLES"; RE.gpu(); com = set(A.COMMUNES); AS.finitions(Z, True); ciel(); matieres_simples(Z); autour = exterieur() if "PEAU" not in bpy.data.objects else [o for o in bpy.data.objects if o.name.startswith("PEAU") or o.name == "FOND"]; os.makedirs(SORT, exist_ok=True); cache_annexes(Z, autour)
    B = S.render.bake; B.use_clear = False; B.margin = 0; B.target = "IMAGE_TEXTURES"; B.use_cage = False; B.use_selected_to_active = False; B.use_pass_direct = B.use_pass_indirect = True; B.use_pass_color = False; S.cycles.samples = ech; S.cycles.use_denoising = False; S.cycles.use_adaptive_sampling = False; S.cycles.max_bounces = S.cycles.diffuse_bounces = 3; S.cycles.transparent_max_bounces = 8; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False
    for z in zones:
        t = time.time(); vus, bas = set(), []
        for o in Z[z]:
            if o.hide_render or o.data.name in vus or o.get("miroir") or not o.data.uv_layers or all(m and m.name in com for m in o.data.materials): continue
            vus.add(o.data.name); bas.append(o)
        if not bas: print("  %s : rien a cuire" % z, flush=True); continue
        e, U = CU._joint(bas, [np.zeros(3)] * len(bas), "ENSEMBLE_" + z, com)
        if U.min() < -.01 or U.max() > 1.01: print("  %s : coordonnees de texture provisoires, passee" % z, flush=True); me = e.data; bpy.data.objects.remove(e); bpy.data.meshes.remove(me); continue
        for i, m in enumerate(e.data.materials):
            if m is None: e.data.materials[i] = bpy.data.materials["PEAU"]
        for o in bas: o.hide_render = True
        for tour in range(2):
            if tour: x = renverse(e); me = e.data; bpy.data.objects.remove(e); bpy.data.meshes.remove(me); e = x
            im = bpy.data.images.new("L_" + z, taille, taille, alpha=True, float_buffer=True); im.generated_color = (0, 0, 0, 0)
            for m in e.data.materials: m.node_tree.nodes["CIBLE"].image = im; m.node_tree.nodes.active = m.node_tree.nodes["CIBLE"]
            for x in bpy.context.view_layer.objects: x.select_set(False)
            e.select_set(True); bpy.context.view_layer.objects.active = e; bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}); q = np.empty(taille * taille * 4, np.float32); im.pixels.foreach_get(q); bpy.data.images.remove(im); q = q.reshape(taille, taille, 4)[::-1]; q = np.where(q[..., 3] > 0, np.maximum(q[..., :3].mean(2), SOL), 0); a = choisit(a, q, ech) if tour else q
        f = os.path.join(SORT, z + ".npy"); np.save(f + ".neuf.npy", a.astype(np.float16)); os.replace(f + ".neuf.npy", f); v = a[a > SOL]
        json.dump(dict(zone=z, heure=time.strftime("%H:%M"), uv=empreinte(Z[z]), taille=taille, ech=ech, mediane=float(np.median(v)), quantiles=[float(x) for x in np.quantile(v, (.05, .25, .5, .75, .95))], pieces=par_piece(bas, a)), open(os.path.join(SORT, z + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for o in bas: o.hide_render = False
        me = e.data; bpy.data.objects.remove(e); bpy.data.meshes.remove(me); print("  lumiere d'ensemble %-15s : %3.0f s, mediane %.3f" % (z, time.time() - t, float(np.median(v))), flush=True)


def arriere(o):
    """Faces du volume arriere provisoire de la coque (derriere a = -152,35) : elles ne partent pas dans le jeu (jeu.sans_arriere, integration)."""
    me = o.data; n = len(me.polygons)
    if "finitions" not in me or "fin" not in me.attributes or not n: return np.zeros(n, bool)
    L = [str(v or "") for v, _ in json.loads(me["finitions"])]; f = np.zeros(n, np.int32); me.attributes["fin"].data.foreach_get("value", f); V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); M = np.array(o.matrix_world); a = -(V.reshape(-1, 3) @ M[1, :3] + M[1, 3]) / .0254
    li, st = np.zeros(len(me.loops), np.int32), np.zeros(n, np.int32); me.loops.foreach_get("vertex_index", li); me.polygons.foreach_get("loop_start", st); a = np.maximum.reduceat(a[li], st); ok = (f >= 0) & (f < len(L)); f = np.clip(f, 0, len(L) - 1)
    return ok & (np.array([s == "coque_provisoire" for s in L])[f] | (np.array([s.startswith("moquette") for s in L])[f] & (a <= -152.35)))


def empreinte(O):
    """Mise a plat de la zone : si elle change, la carte de lumiere ne va plus dessus."""
    import atelier as A, cuire as CU
    h = hashlib.md5(); com = set(A.COMMUNES)
    for o in sorted(O, key=lambda o: o.name):
        if "LUM_" in o.name or o.name.endswith(("_LUM", "_GRAV", "_GRAVURES")) or not o.data.uv_layers or not len(o.data.polygons): continue
        _, _, uv, _, _, tt, _, g, _ = CU._tableau(o, com); u = uv[np.repeat(g & ~arriere(o), tt)]
        if len(u): h.update(o.name.encode()); h.update((np.round(u * 8192) + 0.0).astype(np.int32).tobytes())
    return h.hexdigest()


def par_piece(bas, a):
    """Lumiere moyenne de chaque piece (au centre de ses faces)."""
    r = {}; t = a.shape[0]
    for o in bas:
        me = o.data; n = len(me.polygons); st, tt, ar, uv = np.zeros(n, np.int32), np.zeros(n, np.int32), np.zeros(n, np.float32), np.zeros(len(me.loops) * 2, np.float32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); me.polygons.foreach_get("area", ar); me.uv_layers[0].data.foreach_get("uv", uv); c = np.add.reduceat(uv.reshape(-1, 2), st) / tt[:, None]; v = a[np.clip(((1 - c[:, 1]) * t).astype(int), 0, t - 1), np.clip((c[:, 0] * t).astype(int), 0, t - 1)]; g = v > 0
        if g.any(): r[o.name] = round(float((v[g] * ar[g]).sum() / ar[g].sum()), 4)
    return dict(sorted(r.items(), key=lambda e: e[1]))


def pose(z, O, comp, sortie):
    """Appelee par l'export : ecrit la carte _COMP exportee avec la lumiere d'ensemble, si elle existe et correspond a la mise a plat livree. Rend vrai si c'est fait."""
    import subprocess
    f = os.path.join(SORT, z + ".json")
    if not os.path.exists(f) or reference() is None: print("  %s : pas de lumiere d'ensemble" % z); return False
    if json.load(open(f, encoding="utf-8"))["uv"] != empreinte(O): print("  %s : lumiere d'ensemble perimee (la mise a plat a change), a recuire" % z); return False
    p = subprocess.run([os.path.join(os.path.dirname(D), "venv", "Scripts", "python.exe"), "-X", "utf8", os.path.abspath(__file__), "applique", comp, z, sortie], capture_output=True, text=True, encoding="utf-8", env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}); print(p.stdout.rstrip() or p.stderr[-600:], flush=True); return p.returncode == 0


# ------------------------------------------------------------------ dans le Python de l'atelier
def reference():
    """Lumiere de la planche, qui sert d'unite."""
    q = [json.load(open(os.path.join(SORT, z + ".json"), encoding="utf-8"))["quantiles"][2] for z in REF if os.path.exists(os.path.join(SORT, z + ".json"))]; return float(np.mean(q)) if q else None


def lisse(a, m, s):
    """Adoucit ilot par ilot : le bruit du calcul disparait sans que deux ilots voisins se melangent."""
    from scipy import ndimage as ND
    l, n = ND.label(m > 0, np.ones((3, 3))); g = np.zeros_like(a); b = int(3 * s) + 1
    for i, q in enumerate(ND.find_objects(l), 1):
        q = tuple(slice(max(0, x.start - b), x.stop + b) for x in q); k = (l[q] == i).astype(np.float32); v = ND.gaussian_filter(a[q] * k, s, mode="constant") / np.maximum(ND.gaussian_filter(k, s, mode="constant"), 1e-6); g[q] = np.where(k > 0, v, g[q])
    return g


def lisse_lumiere(a, m, s, tau=.45, etroit=3):
    """Comme lisse, pour la lumiere d'ensemble : un pixel cache (bord d'un panneau glisse sous son voisin, presque noir) ne deteint plus sur le bord eclaire d'a cote. Avant, il tirait le bord visible vers le bas (0,72 au lieu de 0,93 au haut du pare-brise) et le joint se lisait comme une marche.
    Moyenne reservee aux pixels de lumiere voisine (echelle logarithmique, tau), puis un lisere sombre de moins de `etroit` pixels au bord d'une zone eclairee prend la valeur de celle-ci ; une vraie zone cachee, plus large, reste sombre."""
    from scipy import ndimage as ND
    l, n = ND.label(m > 0, np.ones((3, 3))); g = np.zeros_like(a); b = int(3 * s) + 1
    for i, q in enumerate(ND.find_objects(l), 1):
        q = tuple(slice(max(0, x.start - b), x.stop + b) for x in q); k = (l[q] == i).astype(np.float32); x = a[q] * k; G = lambda v, s: ND.gaussian_filter(v, s, mode="constant", truncate=3); e = np.log(np.maximum(G(x, 1.) / np.maximum(G(k, 1.), 1e-6), SOL)); r = k > 0
        lo, hi = float(e[r].min()), float(e[r].max()); N = max(1, int(np.ceil((hi - lo) / tau)) + 1); c = np.linspace(lo, hi, N) if N > 1 else np.array([(lo + hi) / 2]); h = (hi - lo) / (N - 1) if N > 1 else 1.; v, p = np.zeros_like(x), np.zeros_like(x)
        for j in range(N):
            w = k * np.exp(-.5 * ((e - c[j]) / tau) ** 2).astype(np.float32); u = G(x * w, s) / np.maximum(G(w, s), 1e-9); t = np.clip(1 - np.abs(e - c[j]) / h, 0, 1) if N > 1 else np.ones_like(x); v += u * t; p += t
        v = v / np.maximum(p, 1e-6); d = r & (v < .4 * ND.maximum_filter(v * r, 2 * etroit + 3)); d &= ~ND.binary_opening(d, np.ones((etroit + 1, etroit + 1)))
        if d.any() and (r & ~d).any(): y_, x_ = ND.distance_transform_edt(~(r & ~d), return_distances=False, return_indices=True); v = np.where(d, v[y_, x_], v)
        v = G(v * k, .8) / np.maximum(G(k, .8), 1e-6)            # passage d'une moyenne a l'autre sans escalier
        g[q] = np.where(r, v, g[q])
    return g


def carte_raccord(f, carte):
    """Ajustement aux joints poste / fuselage (refonte/porte6/src/raccord_lumiere.py), s'il va avec la carte de lumiere en place ; sinon None."""
    if not os.path.exists(f): return None
    d = np.load(f)
    if str(d["md5"]) != hashlib.md5(open(carte, "rb").read()).hexdigest(): print("  raccord perime, ignore : " + os.path.basename(f), flush=True); return None
    return d["R"].astype(np.float32)


def facteur(z, taille=4096, raccord=True):
    from PIL import Image
    from scipy import ndimage as ND
    a = np.load(os.path.join(SORT, z + ".npy")).astype(np.float32); m = (a > 0).astype(np.float32); s = 3.0 * a.shape[0] / 2048; g = lisse_lumiere(a, m, LISSAGE * s); y, x = ND.distance_transform_edt(m == 0, return_distances=False, return_indices=True); g = g[y, x]; f = np.clip(g / reference(), 0, 1) ** GAMMA; f = np.clip(f, MINI, 1); f = np.asarray(Image.fromarray(f).resize((taille, taille), Image.BILINEAR)); q = carte_raccord(os.path.join(SORT, z + "_raccord.npz"), os.path.join(SORT, z + ".npy")) if raccord else None; return f if q is None else np.clip(f * np.asarray(Image.fromarray(q).resize((taille, taille), Image.BILINEAR)), 0, 1)


def applique(comp, z, sortie):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; a = np.array(Image.open(comp).convert("RGB")); f = facteur(z, a.shape[0]); avant = a[..., 0].mean(); a[..., 0] = np.clip(a[..., 0] * f + .5, 8, 255); Image.fromarray(a).save(sortie + ".neuf", "PNG", compress_level=5); os.replace(sortie + ".neuf", sortie); print("  occlusion d'ensemble %-15s : %.0f -> %.0f sur 255" % (z, avant, a[..., 0].mean()), flush=True)


def bilan():
    print("reference (planche) : %.4f" % reference())
    for z in sorted(f[:-5] for f in os.listdir(SORT) if f.endswith(".json")):
        j = json.load(open(os.path.join(SORT, z + ".json"), encoding="utf-8")); r = reference(); k = lambda v: max(MINI, min(1, v / r) ** GAMMA); print("%-15s %s quantiles %s -> occlusion %s" % (z, j["heure"], ["%.3f" % q for q in j["quantiles"]], ["%.2f" % k(q) for q in j["quantiles"]])); L = list(j["pieces"].items()); print("    sombres :", ", ".join("%s %.2f" % (n, k(v)) for n, v in L[:12])); print("    claires :", ", ".join("%s %.2f" % (n, k(v)) for n, v in L[-8:]))


if __name__ == "__main__":
    if "--" in sys.argv or "bpy" in sys.modules:
        from atelier import *
        import assemble as AS
        a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; opt = dict(x.split("=", 1) for x in a if "=" in x); vide(); Z, d = AS.reunit(); t = time.time(); cuit(Z, opt["zones"].split(",") if "zones" in opt else list(Z), int(opt.get("taille", 2048)), int(opt.get("ech", 20))); print("lumiere d'ensemble terminee en %.0f s" % (time.time() - t), flush=True)
    elif len(sys.argv) > 1 and sys.argv[1] == "bilan": bilan()
    elif len(sys.argv) > 4 and sys.argv[1] == "applique": applique(*sys.argv[2:5])
