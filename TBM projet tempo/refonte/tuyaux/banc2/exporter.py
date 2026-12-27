# -*- coding: utf-8 -*-
"""Niveaux de detail et export glTF pour MSFS 2024, avec l'exporteur officiel du SDK.
blender --background --python exporter.py -- <dossier du projet>"""
import sys, os, math, json, time, shutil
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree
from signes import signes_continus
import msfs, cotes as C, squelette as SQ
from geo import *
import pieces_pale as PP, pieces_cone as PC

PROJET = sys.argv[-1]; T0 = time.time(); TA = C.TAILLE_ATLAS
msfs.active()
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_HELICE.blend"))
SC = bpy.context.scene; RIG = bpy.data.objects["SQUELETTE_HELICE"]; MAT = msfs.materiaux(os.path.join(PROJET, "texture"))
SRC = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
S_IN = np.diag([IN, IN, IN, 1.0])

# part de triangles gardee aux niveaux 1, 2 et 3 (0 = piece absente)
PART = {"MOYEU_AV_295": (.70, .14, 0), "MOYEU_AR_295": (.65, .14, 0), "CYLINDRE_40": (.70, .25, 0), "BOULONS_430": (.55, 0, 0), "BOULONS_412": (.50, 0, 0),
        "VIS_90": (.32, 0, 0), "VIS_70": (.32, 0, 0), "BUTEE_60": (.5, .2, 0), "PLAQUE_50": (.5, 0, 0), "GRAISSEURS_470": (0, 0, 0), "ENTRETOISES": (.55, 0, 0),
        "CLOISON_AR": (.70, .22, 0), "BAGUE_DEGIVRAGE": (.70, .22, 0), "FAISCEAUX_DEGIVRAGE": (.55, 0, 0), "TIGE_270": (.55, 0, 0), "ECROUS_10_20": (.6, 0, 0), "TIGES_550": (.6, 0, 0),
        "MANCHONS_540": (.5, 0, 0), "ECROUS_530": (.5, 0, 0), "ANNEAU_630": (.6, .25, 0), "ANNEAU_BETA_620": (.65, .25, 0), "RESSORTS_590": (0, 0, 0),
        "ETIQUETTE": (1, 0, 0), "PIED": (.75, .30, 0), "CONTREPOIDS": (.70, .30, 0), "MASSES_EQUILIBRAGE": (.5, 0, 0)}      # pieces deja allegees par construire.py : les parts sont plus grandes qu'avant pour un meme dessin
SEUILS = (60, 25, 8, 2, 0)                            # minSize : hauteur a l'ecran en % (0 : toujours visible)


def racine(n):
    return n[:-2] if n[-2] == "_" and n[-1] in "12345" else n


# ------------------------------------------------------------------ pose de repos (les faces que personne ne voit ont ete retirees par construire.py, avant le rangement des planches)
def pose(repos=True, b=None):
    RIG.data.pose_position = "REST" if repos else "POSE"
    if b is not None:
        SC.frame_set(int(90 - b), subframe=(90 - b) % 1)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); return dg


pose(); REPOS = {n: o.matrix_world.copy() for n, o in SRC.items()}
EXT = [o for o in SRC.values() if o["groupe"] in ("MECANISME", "PALES")]

# ------------------------------------------------------------------ masque des ilots UV, pour controler les pieces simplifiees
MASQUE = np.zeros((TA // 4, TA // 4), bool)


def triangles(me):
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("loops", t); return t.reshape(-1, 3)


def uvs(me):
    u = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", u); return u.reshape(-1, 2)


for o in EXT:
    if racine(o.name) != o.name and not o.name.endswith("_1"):
        continue
    U = uvs(o.data) * (TA // 4)
    for a, b, d in U[triangles(o.data)]:
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), d)).astype(int) - 1; x1, y1 = np.ceil(np.maximum(np.maximum(a, b), d)).astype(int) + 1
        x0, y0 = max(x0, 0), max(y0, 0); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); det = (b[0] - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9:
            continue
        u = ((b[0] - X) * (d[1] - Y) - (d[0] - X) * (b[1] - Y)) / det; v = ((d[0] - X) * (a[1] - Y) - (a[0] - X) * (d[1] - Y)) / det
        MASQUE[y0:y1, x0:x1] |= ((u >= -.35) & (v >= -.35) & (u + v <= 1.35))[:MASQUE.shape[0] - y0, :MASQUE.shape[1] - x0]


def repare_uv(me, px_in):
    """Une simplification peut tendre un triangle entre deux ilots : il prend alors la teinte d'un seul point."""
    U = uvs(me); T = triangles(me); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) / IN
    vi = np.zeros(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", vi); q = TA // 4; mauvais = 0
    W = np.array([(1/3, 1/3, 1/3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)])
    for t in T:
        p = np.clip((W @ U[t] * q).astype(int), 0, q - 1); hors = ~MASQUE[p[:, 1], p[:, 0]]
        l3 = [np.linalg.norm(co[vi[t[i]]] - co[vi[t[i - 1]]]) for i in range(3)]; l2 = [np.linalg.norm(U[t[i]] - U[t[i - 1]]) * TA for i in range(3)]
        if hors.any() or max(a / max(b, 1e-3) for a, b in zip(l2, l3)) > 2.6 * px_in:
            c = [i for i in range(3) if MASQUE[min(int(U[t[i], 1] * q), q - 1), min(int(U[t[i], 0] * q), q - 1)]]; z = U[t[c[0] if c else 0]].copy()
            U[t] = z + np.array([(0, 0), (.8, 0), (0, .8)]) / TA; mauvais += 1
    if mauvais:
        me.uv_layers.active.data.foreach_set("uv", U.ravel()); me.update()
    return mauvais


# ------------------------------------------------------------------ fabrication des morceaux
TMP = bpy.data.collections.new("TMP"); SC.collection.children.link(TMP)


def adoucit(me, angle=42):
    if "custom_normal" in me.attributes:
        me.attributes.remove(me.attributes["custom_normal"])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=angle * RAD); me.update()


def applique(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); v = o.data; o.data = me
    if v.users == 0:
        bpy.data.meshes.remove(v)


def morceau(o, part=1.0, mat=None, os_=None):
    """Copie d'une piece du fichier maitre, en pose de repos, simplifiee si part < 1."""
    me = o.data.copy(); me.transform(REPOS[o.name]); n = bpy.data.objects.new("t_" + o.name, me); TMP.objects.link(n)
    if o.vertex_groups and os_ is None:
        for g in o.vertex_groups:
            n.vertex_groups.new(name=g.name)
    else:
        n.vertex_groups.clear(); g = n.vertex_groups.new(name=os_ or o["os"]); g.add(range(len(me.vertices)), 1.0, "REPLACE")
    if part < 1:
        d = n.modifiers.new("d", "DECIMATE"); d.decimate_type = "COLLAPSE"; d.ratio = part; d.use_collapse_triangulate = True; applique(n); me = n.data
        adoucit(me); w = n.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True; applique(n); me = n.data
        if o["groupe"] in ("MECANISME", "PALES"):
            n["uv"] = repare_uv(me, 34 if o["atlas"] == "A" else 50)
    if mat:
        me = n.data; me.materials.clear(); me.materials.append(mat)
    return n


def pales(q, mat):
    out = []; me0 = en_maillage(PP.pale(q).T(S_IN), "pale_q", vers_blender=False, souder=2e-7); me0.materials.clear(); me0.materials.append(mat)
    if sum(p.center.dot(p.normal) * p.area for p in me0.polygons) < 0:
        me0.flip_normals()                            # derniere pale, ouverte au bord de fuite : le recalcul des normales la retournait
    for k in range(5):
        me = me0.copy(); me.transform(Matrix((VERS_BLENDER @ PP.mat_pale(k, SQ.B0)).tolist())); o = bpy.data.objects.new("t_pale", me); TMP.objects.link(o)
        g = o.vertex_groups.new(name="PALE_%d" % (k + 1)); g.add(range(len(me.vertices)), 1.0, "REPLACE"); out.append(o)
    return out


UV_CONE = PC.uv_range(json.loads(SC["UV_CONE"]))      # place de chaque morceau de la coque dans la planche, releve par construire.py


def coque(q, mat, teinte=False, rentre=0.0):
    f = UV_CONE
    if teinte:                                        # version haute vitesse : pastille du cone dans l'atlas des pales
        x0, y0, w, h = C.TEINTE_CONE; f = lambda k, x, y: ((x0 + 20 + (x + 7) / 14 * (w - 40)) / TA, (y0 + 20 + (y / PC.M_TOTAL) * (h - 40)) / TA)
    o = PC.coque(q, nom="t_coque", uv=f); me = o.data; me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set("material_index", [0] * len(me.polygons))
    if rentre:
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); r = np.hypot(co[:, 0], co[:, 2]); f = np.maximum(r - rentre * IN, 0) / np.maximum(r, 1e-9)
        co[:, 0] *= f; co[:, 2] *= f; co[:, 1] = np.maximum(co[:, 1], -(C.A_CONE_AV - rentre * 1.5) * IN); me.vertices.foreach_set("co", co.ravel()); me.update()
    for c in list(o.users_collection):
        c.objects.unlink(o)
    TMP.objects.link(o); o.vertex_groups.clear(); g = o.vertex_groups.new(name="FIXE"); g.add(range(len(me.vertices)), 1.0, "REPLACE")
    return o


def cloison_legere(n, mat):
    """Cloison arriere des niveaux lointains et de la version haute vitesse : jante et face arriere seulement."""
    src = SRC["CLOISON_AR"]; rc = lambda a: float(C.rayon_cone(a)) - C.E_CONE - .012
    prof = [(-3.12, rc(-3.12)), (-4.22, rc(-4.22)), (-4.34, rc(-4.34) - .24), (-4.08, 8.80), (-3.06, 8.10), (-2.92, 6.74), (-2.70, 6.32), (-2.70, 5.62)]
    me = en_maillage(revolution(prof, n, "alu_brut"), "cloison_q", recalcul=False); me.materials.clear(); me.materials.append(mat)
    f = me.polygons[int(np.argmax([math.hypot(p.center.x, p.center.z) for p in me.polygons]))]
    if f.normal.x * f.center.x + f.normal.z * f.center.z < 0:
        me.flip_normals()                             # la jante regarde vers l'exterieur
    o = bpy.data.objects.new("t_cloison", me); TMP.objects.link(o); g = o.vertex_groups.new(name="FIXE"); g.add(range(len(me.vertices)), 1.0, "REPLACE")
    M = REPOS["CLOISON_AR"]; kd = KDTree(len(src.data.polygons)); U0 = uvs(src.data); U = uvs(me)
    for p in src.data.polygons:
        kd.insert(M @ p.center, p.index)
    kd.balance()
    for p in me.polygons:                             # chaque face prend la teinte du point correspondant de la piece complete
        k = next((i for _, i, _ in kd.find_n(p.center, 12) if (M.to_3x3() @ src.data.polygons[i].normal).dot(p.normal) > .6), kd.find(p.center)[1])
        z = U0[list(src.data.polygons[k].loop_indices)].mean(0); c = U[list(p.loop_indices)]; U[list(p.loop_indices)] = z + (c - c.mean(0)) / max(np.ptp(c), 1e-6) / TA
    me.uv_layers.active.data.foreach_set("uv", U.ravel()); adoucit(me); return o


def cone_lointain(mat, n=8):
    """Cone du tout dernier niveau : une trentaine de triangles, teinte de la pastille du cone dans l'atlas des pales."""
    prof = [(a, float(C.rayon_cone(a))) for a in (C.A_CONE_AV - 6.5, C.A_CONE_AR)]; V = [(0, -C.A_CONE_AV * IN, 0)]; F = []
    for a, r in prof:
        V += [(r * math.cos(2 * math.pi * k / n) * IN, -a * IN, r * math.sin(2 * math.pi * k / n) * IN) for k in range(n)]
    for k in range(n):
        s = (k + 1) % n; F += [(0, 1 + k, 1 + s), (1 + k, 1 + n + k, 1 + n + s, 1 + s)]
    F.append(tuple(1 + n + k for k in range(n))); me = bpy.data.meshes.new("cone_loin"); me.from_pydata(V, [], F); me.update()
    if (me.polygons[0].normal @ me.polygons[0].center) < 0 or me.polygons[0].normal.y > 0:
        me.flip_normals()
    x0, y0, w, h = C.TEINTE_CONE; u = np.zeros((len(me.loops), 2), np.float32); u[:] = ((x0 + w / 2) / TA, (y0 + h / 2) / TA); u += np.random.default_rng(3).random(u.shape).astype(np.float32) / TA
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", u.ravel()); me.materials.append(mat); adoucit(me)
    o = bpy.data.objects.new("t_cone_loin", me); TMP.objects.link(o); g = o.vertex_groups.new(name="FIXE"); g.add(range(len(me.vertices)), 1.0, "REPLACE"); return o


# Noeuds tournants SANS rotation : leur axe Z dans le fichier glTF (axe Y de 3ds Max, -Y de Blender) pointe alors vers le nez.
# Le materiau Propeller fait tourner la piece autour de cet axe ; vers l'avant = sens horaire (page Propellers, Turbines And Blades du SDK).


def assemble(morceaux, nom, coll, parent, prefixe=None):
    """Fusionne les morceaux en un seul maillage, dans le repere du noeud parent."""
    for o in morceaux:
        msfs.couleur_blanche(o.data)
        while len(o.data.uv_layers) > 1:
            o.data.uv_layers.remove(o.data.uv_layers[-1])
        o.data.uv_layers[0].name = "UVMap"
    bpy.ops.object.select_all(action="DESELECT")
    for o in morceaux:
        o.select_set(True)
    bpy.context.view_layer.objects.active = morceaux[0]
    if len(morceaux) > 1:
        bpy.ops.object.join()
    for x in (bpy.data.objects.get(nom), bpy.data.meshes.get(nom)):
        if x:
            x.name = "SRC_" + nom                     # la piece source garde sa place, le noeud exporte prend le nom
    o = morceaux[0]; me = o.data; o.name = nom; me.name = nom; TMP.objects.unlink(o); coll.objects.link(o)
    o.matrix_world = Matrix(); o.parent = parent; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix()
    if prefixe is None:
        o.vertex_groups.clear()
    else:
        for g in o.vertex_groups:
            g.name = prefixe + g.name
        m = o.modifiers.new("Squelette", "ARMATURE"); m.object = parent
    msfs.couleur_blanche(me); me.calc_loop_triangles(); return len(me.loop_triangles)


ACT = bpy.data.actions.new("PROPELLER_PITCH_X")
IDS = {}


def noeud_tournant(nom, suf, coll, racine_, prefixe, os_=SQ.OS):
    r = SQ.cree(nom + suf, coll, prefixe, os_); r.parent = racine_; SQ.anime(r, ACT, prefixe); IDS[r.name] = nom
    r.data.pose_position = "REST"; return r


def vide(nom, suf, coll):
    e = bpy.data.objects.new(nom + suf, None); e.empty_display_size = .3; e.empty_display_type = "ARROWS"; coll.objects.link(e); IDS[e.name] = nom; return e      # modele droit : dans le simulateur, l'inclinaison de l'axe vient du noeud TBM960_AXE_HELICE du modele commun, ou l'helice est accrochee


bilan = {}
for q in range(4):
    suf = "" if q == 0 else "_L%d" % q; coll = bpy.data.collections.new("TBM960_HELICE_LOD%d" % q); SC.collection.children.link(coll); R = vide("TBM960_HELICE", suf, coll)
    # version detaillee : mecanisme et pales articulees, cone sur son propre noeud
    det = noeud_tournant("PROP_DETAIL", suf, coll, R, "HEL_"); L = pales(q, MAT["helice"]); abimes = 0
    for o in EXT:
        n = racine(o.name)
        if n == "PALE_86DB01B":
            continue
        p = 1.0 if q == 0 else PART[n][q - 1]
        if p > 0:
            L.append(morceau(o, p, MAT["helice"])); abimes += L[-1].get("uv", 0)
    if q > 1:
        L.append(cloison_legere((0, 0, 30, 14)[q], MAT["helice"]))
    n1 = assemble(L, "PROP_DETAIL_MESH" + suf, coll, det, "HEL_"); IDS["PROP_DETAIL_MESH" + suf] = "PROP_DETAIL_MESH"
    L = [coque(q, MAT["cone"])]
    if q < 2:
        L += [morceau(SRC["VIS_CONE"], (1, .55)[q], MAT["cone"], "FIXE"), morceau(SRC["CLOISON_AV"], 1.0, MAT["cone"], "FIXE")]
    n2 = assemble(L, "CONE_HELICE" + suf, coll, det); IDS["CONE_HELICE" + suf] = "CONE_HELICE"
    # version haute vitesse : un seul maillage, un seul materiau Propeller
    rot_ = noeud_tournant("PROP_ROTATION", suf, coll, R, "HELR_", SQ.OS[:6]); z = min(q + 1, 3); L = pales(z, MAT["rotation"]) + [coque(z, MAT["rotation"], teinte=True)]
    L.append(cloison_legere((64, 40, 24, 14)[q], MAT["rotation"]))
    if q == 0:
        L += [morceau(SRC["PIED_%d" % (k + 1)], .18, MAT["rotation"]) for k in range(5)]
    n3 = assemble(L, "PROP_ROTATION_MESH" + suf, coll, rot_, "HELR_"); IDS["PROP_ROTATION_MESH" + suf] = "PROP_ROTATION_MESH"
    # cone d'ombre : materiau Standard, legerement rentre, enfant de la version haute vitesse (regle du SDK)
    n4 = assemble([coque(min(q + 2, 3), MAT["ombre"], rentre=.16)], "CONE_OMBRE" + suf, coll, rot_); IDS["CONE_OMBRE" + suf] = "CONE_OMBRE"
    bilan["LOD%d" % q] = dict(PROP_DETAIL=n1, CONE_HELICE=n2, PROP_ROTATION=n3, CONE_OMBRE=n4); print("LOD%d" % q, bilan["LOD%d" % q], "triangles UV repares :", abimes, "%.0f s" % (time.time() - T0), flush=True)

# tout dernier niveau : pour chaque version un seul maillage, un seul materiau et moins de cent triangles, comme le demande la documentation
suf = "_L4"; coll = bpy.data.collections.new("TBM960_HELICE_LOD4"); SC.collection.children.link(coll); R = vide("TBM960_HELICE", suf, coll); bilan["LOD4"] = {}
for nom, pre, mat in (("PROP_DETAIL", "HEL_", MAT["helice"]), ("PROP_ROTATION", "HELR_", MAT["rotation"])):
    r4 = noeud_tournant(nom, suf, coll, R, pre, SQ.OS[:6]); bilan["LOD4"][nom] = assemble(pales(4, mat) + [cone_lointain(mat)], nom + "_MESH" + suf, coll, r4, pre); IDS[nom + "_MESH" + suf] = nom + "_MESH"
print("LOD4", bilan["LOD4"])

# ------------------------------------------------------------------ fichier d'export propre
for o in list(SRC.values()) + [RIG]:
    bpy.data.objects.remove(o)
for n in ("MECANISME", "PALES", "CONE", "SQUELETTE", "TMP", "PRESENTATION"):
    c = bpy.data.collections.get(n)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o)
        bpy.data.collections.remove(c)
for a in list(bpy.data.actions):
    if a != ACT:
        bpy.data.actions.remove(a)
ACT.name = "PROPELLER_PITCH"
for o in bpy.data.objects:
    if o.type == "ARMATURE":
        o.data.pose_position = "POSE"
        for b in o.data.bones:
            b.msfs_override_unique_id = True; b.msfs_unique_id = b.name
    o.msfs_override_unique_id = True; o.msfs_unique_id = IDS[o.name]
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
SC.frame_start, SC.frame_end = 0, 360; SC.frame_set(int(90 - C.BETA_PETIT_PAS))
MODEL = os.path.join(PROJET, "model"); os.makedirs(MODEL, exist_ok=True)

from io_scene_gltf2_msfs_2024.io.exp import lod_groups as LG, export_settings as ES, pre_export, multi_export_mode
ES.init_setting_presets(SC); SC.msfs_export_mode = "COLLECTIONS"; LG.reload_lod_groups(SC)
for g in LG.get_scene_lod_groups(SC):
    ok = g.name.startswith("TBM960_HELICE"); g.enabled = ok
    if ok:
        g.folder_path = MODEL; g.generate_xml = True
        for i, l in enumerate(g.lods):
            l.enabled = True; l.lod_value = SEUILS[i]
    print("groupe", g.name, ok, [l.name for l in g.lods])
f = os.path.join(PROJET, "TBM960_HELICE_EXPORT.blend"); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
# l'exporteur du SDK simplifie les materiaux en memoire : le fichier est donc enregistre avant l'export, jamais apres
try:
    mode = next((m for m in multi_export_mode.ExportMode if "COLLECTION" in str(m).upper()), None); print("controle avant export :", pre_export.pre_export_check(mode, None))
except Exception as e:
    print("controle avant export impossible :", repr(e))
import fiches_textures
with fiches_textures.garde(PROJET): print("export", bpy.ops.msfs2024.multi_export_gltf(export_mode="COLLECTIONS", called_in_subprocess=True))
json.dump(bilan, open(os.path.join(MODEL, "bilan_triangles.json"), "w"), indent=1)

# memes noms de noeuds dans tous les niveaux de detail
for n in sorted(os.listdir(MODEL)):
    if n.endswith(".gltf") and n.startswith("TBM960_HELICE_LOD"):      # seulement les modeles de cet export : reecrire les autres changerait leur empreinte
        p = os.path.join(MODEL, n); g = json.load(open(p, encoding="utf-8"))
        for k in g["nodes"]:
            k["name"] = k.get("extensions", {}).get("ASOBO_unique_id", {}).get("id", k.get("name"))
        json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko, %d rotations remises en signe continu" % signes_continus(p))
# la variante de livree reprend les reglages de compression du SDK et retombe sur le dossier texture pour le reste
TEX = os.path.join(PROJET, "texture"); NOIR = TEX + ".CONE_NOIR"
if os.path.isdir(NOIR):
    for n in os.listdir(NOIR):
        if n.endswith(".png") and os.path.exists(os.path.join(TEX, n + ".xml")) and not os.path.exists(os.path.join(NOIR, n + ".xml")):
            shutil.copyfile(os.path.join(TEX, n + ".xml"), os.path.join(NOIR, n + ".xml"))
    open(os.path.join(NOIR, "texture.cfg"), "w", encoding="utf-8").write("[fltsim]\nfallback.1=..\\texture\n")
import comportements; comportements.inscrit(MODEL, ("TBM960_HELICE",))
print("export termine en %.0f s" % (time.time() - T0))
