# -*- coding: utf-8 -*-
"""cuire.py : cuisson de la forme haute vers la forme basse, 4096 x 4096, pensee pour le processeur (la carte graphique est prise par le simulateur).

Dans Blender :  import cuire; cuire.zone("plafond")      # apres atelier.range_textures() et avant atelier.finalise()
Chaque paire (noeud bas, ses formes <noeud>__...) est mise a l'ecart des autres le temps de la cuisson : aucune piece ne se projette sur sa voisine. Un noeud sans forme haute sert de forme haute a lui-meme.
Passes : numero de finition, couleur, rugosite et metal, masques (aretes, creux, bruits), normale, occlusion de la piece, occlusion de l'ensemble. L'usure des aretes et la salete des creux sont composees ensuite (Python de l'atelier).
Les resultats de chaque passe restent dans zones/<zone>/travail/cuisson : une cuisson arretee reprend ou elle en etait (reprise=True) tant que la forme n'a pas change.
Sortie : zones/<zone>/sortie/texture/<MATIERE>_ALBD.png, _COMP.png (R occlusion, V rugosite, B metal), _NORM.png (DirectX)."""
import hashlib, json, math, os, subprocess, sys, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(ICI)
if ICI not in sys.path: sys.path.insert(0, ICI)
import numpy as np
PY = os.path.join(os.path.dirname(D), "venv", "Scripts", "python.exe")
PASSES = dict(NUM=1, COULEUR=5, ORM=4, MASQUES=18, NORMALE=7, AO=32, ENSEMBLE=36)      # echantillons par pixel
DEMI = {"MASQUES", "AO", "ENSEMBLE"}                       # passes calculees a demi-taille (sans detail fin), marges comblees avant agrandissement


# ------------------------------------------------------------------ dans Blender
def _tableau(o, com, sans_communes=True):
    me = o.data; n, l, f = len(me.vertices), len(me.loops), len(me.polygons); co, vi, uv, no, st, tt, mi = np.zeros(n * 3, np.float32), np.zeros(l, np.int32), np.zeros(l * 2, np.float32), np.zeros(l * 3, np.float32), np.zeros(f, np.int32), np.zeros(f, np.int32), np.zeros(f, np.int32)
    me.vertices.foreach_get("co", co); me.loops.foreach_get("vertex_index", vi); me.corner_normals.foreach_get("vector", no); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); me.polygons.foreach_get("material_index", mi)
    if me.uv_layers: me.uv_layers[0].data.foreach_get("uv", uv)
    ms = [m.name if m else "" for m in me.materials] or [""]; mi = np.minimum(mi, len(ms) - 1); g = ~np.array([m in com for m in ms])[mi] if sans_communes else np.ones(f, bool); return co.reshape(-1, 3), vi, uv.reshape(-1, 2), no.reshape(-1, 3), st, tt, mi, g, ms


def _joint(objs, decal, nom, com=(), loc=False):
    """Une seule maille, deplacee de decal[i] (m), avec ses normales, ses matieres et, si loc, la position d'origine de chaque sommet (repere de la piece) pour les grains."""
    import bpy
    V, LV, UV, NO, ST, TT, MI, LO, nv, nl, noms = [], [], [], [], [], [], [], [], 0, 0, []
    for o, d in zip(objs, decal):
        co, vi, uv, no, st, tt, mi, g, ms = _tableau(o, com); W = np.array(o.matrix_world, np.float64); lg = np.repeat(g, tt); K = W[:3, :3]
        for m in ms:
            if m not in noms: noms.append(m)
        V.append((co @ K.T + W[:3, 3] + d).astype(np.float32)); LO.append(co); LV.append(vi[lg] + nv); UV.append(uv[lg]); NO.append(no[lg] @ np.linalg.inv(K)); t = tt[g]; TT.append(t); ST.append(np.r_[0, np.cumsum(t)[:-1]] + nl if len(t) else t); MI.append(np.array([noms.index(m) for m in ms], np.int32)[mi][g]); nv += len(co); nl += int(t.sum())
    V, LV, UV, NO, ST, TT, MI = np.vstack(V), np.concatenate(LV), np.vstack(UV), np.vstack(NO), np.concatenate(ST), np.concatenate(TT), np.concatenate(MI); me = bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(len(LV)); me.loops.foreach_set("vertex_index", LV.astype(np.int32)); me.polygons.add(len(ST)); me.polygons.foreach_set("loop_start", ST.astype(np.int32)); me.polygons.foreach_set("loop_total", TT.astype(np.int32)); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", UV.astype(np.float32).ravel())
    for m in noms: me.materials.append(bpy.data.materials.get(m) if m else None)
    me.polygons.foreach_set("material_index", MI.astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(ST), bool)); me.update(calc_edges=True); N = NO / np.maximum(np.linalg.norm(NO, axis=1), 1e-9)[:, None]; me.normals_split_custom_set(N.astype(np.float32).tolist())
    if loc: a = me.attributes.new("loc", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", np.vstack(LO).astype(np.float32).ravel())
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o, UV


def _ecarte(paires, vide=.03):
    """Place chaque paire dans une grille serree, loin des autres. Rend les decalages (m)."""
    from mathutils import Vector
    B = []
    for b, hs in paires: P = np.array([(o.matrix_world @ Vector(c))[:] for o in [b] + hs for c in o.bound_box]); B.append((P.min(0), P.max(0)))
    O = sorted(range(len(B)), key=lambda i: -(B[i][1] - B[i][0]).max()); D_ = [None] * len(B); x = y = z = 0.0; hy = hz = 0.0
    for i in O:
        a, b = B[i]; t = b - a + vide
        if x + t[0] > 2.4 and x: x = 0; y += hy; hy = 0
        if y + t[1] > 2.4 and y: y = 0; x = 0; z += hz; hz = hy = 0
        D_[i] = np.array([x, y, z]) - a; x += t[0]; hy = max(hy, t[1]); hz = max(hz, t[2])
    return D_


def _branche(mats, mode, im):
    for m in mats:
        nt = m.node_tree; N = nt.nodes; N["CIBLE"].image = im; nt.nodes.active = N["CIBLE"]; s = N["SORTIE"].inputs[0]
        for l in list(s.links): nt.links.remove(l)
        if mode in ("COULEUR", "ORM", "MASQUES"): nt.links.new(N[mode].outputs[0], N["EMISSION"].inputs[0]); nt.links.new(N["EMISSION"].outputs[0], s)
        elif mode == "NUM":
            for l in list(N["EMISSION"].inputs[0].links): nt.links.remove(l)
            N["EMISSION"].inputs[0].default_value = (m["num"] / 255, 0, 0, 1); nt.links.new(N["EMISSION"].outputs[0], s)
        elif mode in ("AO", "ENSEMBLE"):                  # matiere nue : les grains ne sont pas recalcules a chaque rayon
            if "NU" not in N: N.new("ShaderNodeBsdfDiffuse").name = "NU"
            nt.links.new(N["NU"].outputs[0], s)
        else: nt.links.new(N["PBR"].outputs[0], s)


def zone(nom, taille=4096, cage=.8, portee=4.0, passes=None, objs=None, sortie=None, matiere=None, contexte=(), ech=1.0, garde=True, reprise=True, dist_ao=12.0, dist_ens=45.0):
    """Cuit les cartes d'une zone. cage : distance (mm) d'ou partent les rayons devant la forme basse ; portee : longueur des rayons (mm). A augmenter (5, 15) pour les coussins.
    contexte : autres objets qui font de l'ombre (toles voisines). ech : facteur sur le nombre d'echantillons. dist_ao, dist_ens : portee de l'occlusion de la piece et de l'ensemble (mm). passes : liste a refaire de force ; sans elle, seules les passes dont la forme, la mise a plat ou la finition a change sont refaites."""
    import bpy, atelier as A, matieres as MA, rendu as RE
    T0 = time.time(); SC = bpy.context.scene; SC.render.engine = "CYCLES"; RE.gpu(); mat = matiere or A.ZONES[nom]; sortie = sortie or A.dossier(nom, "sortie", "texture"); trav = A.dossier(nom, "travail", "cuisson"); com = set(A.COMMUNES); objs = objs or [o for o in A.coll("BAS").objects if o.type == "MESH" and o.name.split("_")[-1] not in ("GRAV", "GRAVURES")]; vus, bas = set(), []
    nus = [o.name for o in objs if not o.data.materials or None in list(o.data.materials)]
    if nus: raise SystemExit("objets bas sans matiere (donnez-leur une finition) : %s" % nus[:12])
    for o in objs:
        if o.data.name in vus or o.get("miroir") or all(m and m.name in com for m in o.data.materials): continue
        vus.add(o.data.name); bas.append(o)
    H = {}
    for o in bpy.data.collections["HAUT"].objects if "HAUT" in bpy.data.collections else ():
        if o.type == "MESH" and not o.get("copie"): H.setdefault(o.name.split("__")[0], []).append(o)
    paires = [(b, H.get(b.name) or [b]) for b in bas]; seuls = sum(1 for b, h in paires if h[0] is b); MA.habille(fin="cuisson"); bpy.context.view_layer.update(); dec = _ecarte(paires); hs = [h for _, q in paires for h in q]; dh = [d for (_, q), d in zip(paires, dec) for _ in q]
    haut, _ = _joint(hs, dh, "SOURCE", com, True); mats = [m for m in haut.data.materials if m]; sans = [m.name for m in mats if not m.node_tree or "MASQUES" not in m.node_tree.nodes]
    if sans or any(m is None for m in haut.data.materials): raise SystemExit("matieres sans noeuds de cuisson : %s ; faces sans matiere : %s" % (sorted(sans), [h.name for h in hs if not h.data.materials or None in list(h.data.materials)][:8]))
    for i, m in enumerate(sorted(mats, key=lambda m: m.name)): m["num"] = i + 1
    act, UV = _joint([b for b, _ in paires], dec, "ACTIF", com); ens, UE = _joint([b for b, _ in paires], [np.zeros(3)] * len(paires), "ACTIF_ENSEMBLE", com); sig = hashlib.md5(); [sig.update(x) for x in (UV.astype(np.float32).tobytes(), _co(act.data).tobytes(), np.round(A.ecarts_normales(act.data)[1], 3).tobytes(), _co(haut.data).tobytes(), json.dumps([sorted((m.name, m["num"]) for m in mats), taille, cage, portee, ech]).encode())]; fs = os.path.join(trav, "signature.json"); ord_ = sorted(mats, key=lambda m: m.name); fin_ = {"COULEUR": (0, 3, 7), "ORM": (1, 2, 4, 7), "NORMALE": (7,)}      # une finition changee ne refait que les passes qu'elle touche
    neuf = {p: hashlib.md5((sig.hexdigest() + repr([[MA.F[m.name][k] for k in fin_.get(p, ())] for m in ord_ if m.name in MA.F]) + str(PASSES[p])).encode()).hexdigest() for p in PASSES}; vieux = json.load(open(fs)) if os.path.exists(fs) and reprise else {}
    for p in PASSES:
        if vieux.get(p) != neuf[p]:
            for f in os.listdir(trav):
                if f.startswith(p + "_") and f.endswith(".png"): os.remove(os.path.join(trav, f))
    json.dump(neuf, open(fs, "w"))
    print("cuisson %s : %d formes basses (%d sans forme haute), %d hautes, %d faces hautes, %d finitions, calcul sur %s" % (mat, len(paires), seuls, len(hs), len(haut.data.polygons), len(mats), SC.cycles.device), flush=True); tm = bpy.data.materials.new("cible_cuisson"); tm["num"] = 0; tA = MA.Arbre(tm); MA.sorties(tA, (.5, .5, .5), (1, 1, 0), None, .5, 0.0, (0, 0, 0))
    for o in (act, ens): o.data.materials.clear(); o.data.materials.append(tm); o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), np.int32))
    tout = [o for o in bpy.data.objects]; cache = {o: o.hide_render for o in tout}
    for o in tout: o.hide_render = True
    autres = [o for o in bpy.data.objects if o.type == "MESH" and o in set(A.coll("BAS").objects) and o not in {b for b, _ in paires} and not o.name.endswith(("_GRAV", "_GRAVURES")) and "_LUM" not in o.name] + list(contexte)      # voyants, vitres et textes ne font pas d'ombre
    B = SC.render.bake; B.use_clear = False; B.margin = 0; B.target = "IMAGE_TEXTURES"; B.normal_space = "TANGENT"; B.normal_r, B.normal_g, B.normal_b = "POS_X", "NEG_Y", "POS_Z"; B.use_cage = False; B.cage_extrusion = cage * .001; B.max_ray_distance = (cage + portee) * .001; SC.cycles.use_denoising = False; SC.cycles.use_adaptive_sampling = False; SC.cycles.max_bounces = 0; SC.world = SC.world or bpy.data.worlds.new("monde")
    for p in PASSES:
        t1 = time.time(); e = p == "ENSEMBLE"; o = ens if e else act; U = UE if e else UV; nq = 1 if p in DEMI else 2; t = taille // 2
        if passes is None or p not in passes:
            if all(os.path.exists(os.path.join(trav, "%s_%d.png" % (p, q))) for q in range(nq * nq)): print("  %-8s deja faite" % p, flush=True); continue
        act.hide_render = e; ens.hide_render = not e; haut.hide_render = e
        for h in autres: h.hide_render = not e
        SC.world.light_settings.distance = (dist_ens if e else dist_ao) * .001; SC.cycles.samples = max(1, int(PASSES[p] * ech)) if p != "NUM" else 1; B.use_selected_to_active = not e
        for x in bpy.context.view_layer.objects: x.select_set(False)
        if not e: haut.hide_set(False); haut.select_set(True)
        o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o
        for q in range(nq * nq):
            i, j = q % nq, q // nq; f = os.path.join(trav, "%s_%d.png" % (p, q))
            if (passes is None or p not in passes) and os.path.exists(f): continue
            im = bpy.data.images.new("c_%s_%d" % (p, q), t, t, alpha=False, float_buffer=False); im.colorspace_settings.name = "sRGB" if p == "COULEUR" else "Non-Color"; im.generated_color = (0, 0, 0, 1); o.data.uv_layers[0].data.foreach_set("uv", (U * nq - np.array([i, j], np.float32)).astype(np.float32).ravel()); o.data.update(); _branche(mats + [tm], p, im)
            bpy.ops.object.bake(type={"NORMALE": "NORMAL", "AO": "AO", "ENSEMBLE": "AO"}.get(p, "EMIT")); im.filepath_raw = f + ".neuf"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im); os.replace(f + ".neuf", f)
        print("  %-8s %5.0f s" % (p, time.time() - t1), flush=True)
    num = {m.name: int(m["num"]) for m in mats}
    for o, h in cache.items(): o.hide_render = h
    for o in (act, ens, haut): me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    bpy.data.materials.remove(tm); MA.habille(); json.dump(dict(taille=taille, matiere=mat, sortie=sortie, finitions=num, F={k: MA.F[k][:8] for k in num if k in MA.F}), open(os.path.join(trav, "cuisson.json"), "w")); finit(trav)
    if not garde:
        for f in os.listdir(trav):
            if f.endswith(".png"): os.remove(os.path.join(trav, f))
    print("cuisson %s terminee en %.0f s" % (mat, time.time() - T0), flush=True); return sortie


def _co(me): a = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); return a


def finit(trav):
    """Assemble les quarts, compose usure et salete, comble les marges et ecrit les trois cartes (Python de l'atelier). Relancable seul apres un changement de couleur : cuire.finit(dossier)."""
    e = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}; p = subprocess.run([PY, "-X", "utf8", os.path.join(ICI, "cuire.py"), "finit", trav], capture_output=True, text=True, encoding="utf-8", env=e); print(p.stdout.strip(), flush=True)
    if p.returncode: raise SystemExit("cuisson : " + p.stderr[-1500:])


# ------------------------------------------------------------------ dans le Python de l'atelier
def _lin(x): x = np.asarray(x, np.float32) / 255; return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32)


def _srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055) * 255


def _finit(trav):
    from PIL import Image
    from scipy import ndimage as ND
    Image.MAX_IMAGE_PIXELS = None; j = json.load(open(os.path.join(trav, "cuisson.json"))); t = j["taille"]; h = t // 2; T0 = time.time(); demi = {}

    def lit(p, c=None):
        """quarts -> image entiere ; c : un seul canal."""
        if p in DEMI:
            if p not in demi: a = np.asarray(Image.open(os.path.join(trav, p + "_0.png")).convert("RGB")); y, x = ND.distance_transform_edt(a.max(2) == 0, return_distances=False, return_indices=True).astype(np.int32); demi[p] = a[y, x]
            a = demi[p] if c is None else demi[p][..., c]; return np.asarray(Image.fromarray(a).resize((t, t), Image.BILINEAR))
        a = np.zeros((t, t) if c is not None else (t, t, 3), np.uint8)
        for q in range(4): i, k = q % 2, q // 2; z = np.asarray(Image.open(os.path.join(trav, "%s_%d.png" % (p, q))).convert("RGB")); a[t - (k + 1) * h:t - k * h, i * h:(i + 1) * h] = z if c is None else z[..., c]
        return a
    S = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1); num = lit("NUM", 0); plein = num > 0; idx = ND.distance_transform_edt(~plein, return_distances=False, return_indices=True).astype(np.int32); iy, ix = idx; comble = lambda a: a[iy, ix]; os.makedirs(j["sortie"], exist_ok=True)

    def ecrit(a, suf): p = os.path.join(j["sortie"], "%s_%s.png" % (j["matiere"], suf)); Image.fromarray(a).save(p + ".neuf", "PNG", compress_level=5); os.replace(p + ".neuf", p); return os.path.getsize(p) // 1024
    num = comble(num); ao = ND.gaussian_filter(ND.median_filter(comble(lit("AO", 0)), 3).astype(np.float32) / 255, .7); m0 = ND.gaussian_filter(comble(lit("MASQUES", 0)).astype(np.float32) / 255, .6); n2 = comble(lit("MASQUES", 1)).astype(np.float32) / 255; n1 = comble(lit("MASQUES", 2)).astype(np.float32) / 255
    fu, cr, met = [np.zeros(256, np.float32) for _ in range(3)]; cu, sa = np.zeros((256, 3), np.float32), np.zeros((256, 3), np.float32)
    for k, i in j["finitions"].items():
        c, r, m, _, _, (u, f), s, _ = j["F"][k]; fu[i], cr[i], met[i], cu[i], sa[i] = f, s, m, _lin(u), _lin(c) * .45 + .004
    us = S(m0, .06, .42) * S(ao, .5, .85) * S(n2, .50, .74) * fu[num]; sale = S(1 - ao, .10, .75) * (.5 + .5 * S(n1, .25, .7)) * cr[num]; c = _lin(comble(lit("COULEUR"))); c += (cu[num] - c) * us[..., None]; c += (sa[num] - c) * sale[..., None]; k = [ecrit((np.clip(_srgb(c), 18, 235) + .5).astype(np.uint8), "ALBD")]; del c
    en = ND.gaussian_filter(comble(lit("ENSEMBLE", 0)).astype(np.float32) / 255, 1.2); x = np.clip(ao ** .9 * en, .12, 1); o = comble(lit("ORM")).astype(np.float32); o[..., 0] = x * 255; o[..., 1] = np.clip(o[..., 1] - us * 15 + sale * 36, 12, 246); mm = (met[num] > .2) & (cu[num].max(-1) > .3) & (met[num] < 1); o[..., 2] = np.where(mm, np.maximum(o[..., 2], us * 204), o[..., 2]); k.append(ecrit((np.clip(o, 0, 255) + .5).astype(np.uint8), "COMP")); moy = float(x[plein].mean()); del o, en, x
    n = lit("NORMALE"); vide_ = n.astype(np.int16).sum(2) < 60; manque = float((vide_ & plein).sum() / max(1, plein.sum())); n[vide_] = (128, 128, 255); n = comble(n).astype(np.float32) / 127.5 - 1; n[..., 2] = np.maximum(n[..., 2], .05); n /= np.linalg.norm(n, axis=2)[..., None]; k.append(ecrit(np.clip((n + 1) * 127.5 + .5, 0, 255).astype(np.uint8), "NORM"))
    print("cartes ecrites dans %s : %s Ko ; surface occupee %.0f %% ; pixels sans forme haute en face %.2f %% ; occlusion moyenne %.2f ; usure moyenne %.3f ; %.0f s" % (j["sortie"], k, 100 * plein.mean(), 100 * manque, moy, float(us[plein].mean()), time.time() - T0))


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "finit": _finit(sys.argv[2])
