# -*- coding: utf-8 -*-
"""ensemble_fus.py : lumiere d'ensemble (ciel par les vitres, 3 rebonds) des pieces du FUSELAGE situees dans le poste (planches C, P, G). C'est le pendant de cockpit_d/socle/ensemble.py, qui ne traite que les pieces du poste :
meme ciel, meme fond, meme reference, meme formule. Sans lui, une paroi de la cabine reste blanche a cote d'un creux des pieds assombri (retour de la copie 6).

1. Dans Blender (carte graphique, donc simulateur ferme) :
   ... --python ensemble_fus.py -- ecrans fus=<dossier de fus1.blend> [sortie_ecrans=<fichier npz>]      -> pieces interieures actuelles, lues ensuite comme ecrans par socle/ensemble.py
   ... --python ensemble_fus.py -- cuit fus=<dossier de fus1.blend> dans=<dossier des cartes> [zones=<dossier de copies des *_bas.blend>] [lettres=CPG] [taille=2048] [ech=128]
2. Dans le Python de l'atelier :
   python ensemble_fus.py applique fus=<dossier de travail> dans=<dossier des cartes> texture=<dossier des COMP peints> [sortie=<autre dossier : essai>] [lettres=CPG]
   Multiplie le rouge de COMP, APRES la peinture (la patine lit l'occlusion : la changer avant salirait la couleur). La carte non multipliee est gardee dans <dans>/brut : relancer ne multiplie jamais deux fois. Le fichier est remplace, jamais ecrit en place (liens physiques avec le paquet installe).

Ouvrants : tout est calcule porte pilote fermee. Un point dont la portee immediate (3 cm) est bouchee par la porte ne se voit que porte ouverte : il garde son ombre propre seule (facteur 1). De meme pour les tranches de la porte, bouchees par son cadre.
Leviers et boutons de porte (LEVIERS de cuire_fus.py) : ils ne font pas d'ombre. Pieces depliees (SEULS) : facteur 1."""
import hashlib, json, os, sys, time
sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; SOCLE = T + "cockpit_d/socle"; FUS = T + "refonte/avion/src/fuselage"
import numpy as np
PLEIN, RIEN = -135.0, -165.0                       # a (pouces) : facteur entier devant, aucun derriere ; entre les deux, passage doux
SOL = 2e-4                                          # pixel couvert mais sans lumiere : 0 veut dire « vide »
SEULS = ("ESC_MARCHE", "ESC_BARRES", "MP_", "RAMPE", "VERIN_CAB", "SOUTE_VERIN", "CABLE_CAB")
FIN_LEVIERS = ("PC_LEVIER", "PC_BOUTON", "PP_LEVIER", "PP_BOUTON", "PP_CORDON", "SOUTE_LOQUET", "SOUTE_GACHETTE", "GPU_LOQUET", "GPU_GACHETTE", "ISSUE_POIGNEE", "ISSUE_CACHE")
ECRAN_LETTRES = "CPGSM"                              # planches de fus1 qui font ecran dans le poste (T : marchepied deplie ; K : ancien poste ; V : vitres ; R, U, H, N : filets et coutures)
ECRANS = T + "refonte/porte6/montage/ecrans6.npz"
GARDEES = T + "refonte/porte6/montage/semis6_entieres.json"      # pieces de la cabine que l'integration garde devant a = -150 (cockpit_d/integration/outils/cabine.py) ; les autres (VITRE_PB_*, ..._POSTE) sont doublees par le poste et ne partent pas dans le jeu : comptees, elles noirciraient la piece qui les remplace
opt = {}


def pieces_fus(fus):
    """Charge fus1.blend dans le fichier ouvert et rend [(objet, planche, groupe, ouvrant)] des pieces interieures proches du poste ; les autres sont retirees."""
    import bpy, importlib.util
    sys.path.append(FUS); import mouvement_fus as K
    avant, mats = set(bpy.data.objects), set(bpy.data.materials)
    with bpy.data.libraries.load(os.path.join(fus, "fus1.blend"), link=False) as (src, dst): dst.objects = list(src.objects)
    s = importlib.util.spec_from_file_location("finitions_fus", os.path.join(FUS, "finitions.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); R = []

    def ouvrant(g):
        if g.startswith(SEULS): return g
        while g in K.GROUPES and K.GROUPES[g]["parent"] not in (None, "FUSELAGE"): g = K.GROUPES[g]["parent"]
        return g
    gardees = set(json.load(open(GARDEES, encoding="utf-8")))
    for o in [o for o in bpy.data.objects if o not in avant]:
        ok = o.type == "MESH" and len(o.data.polygons) and o.get("atlas") in tuple(ECRAN_LETTRES) and not o["os"].startswith(SEULS) and not o.name.endswith("_POSTE")
        if ok:
            c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", c); W = np.array(o.matrix_basis); c = c.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; avant_ = float((-c[:, 1]).max() / .0254); ok = avant_ > -172
            if ok and avant_ > -150 and o["atlas"] in "CGSM" and o.name.split(".")[0] not in gardees: ok = False; print("  piece remplacee par le poste, ignoree :", o.name, flush=True)
        if not ok: bpy.data.objects.remove(o); continue
        bpy.context.scene.collection.objects.link(o); o.hide_render = False; R.append((o, o["atlas"], o["os"], ouvrant(o["os"])))
        for u in [u.name for u in o.data.uv_layers if u.name != "UVMap"]: o.data.uv_layers.remove(o.data.uv_layers[u])
    bpy.context.view_layer.update(); return R, [m for m in bpy.data.materials if m not in mats], m.F


def fus_h(o):
    """Sommets (pouces, repere H) et triangles d'une piece."""
    me = o.data; c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", c); M = np.array(o.matrix_world); w = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); return (np.c_[w[:, 0], w[:, 2], -w[:, 1]] / .0254).astype(np.float32), t.reshape(-1, 3)


def ecrans(fus, sortie):
    """Pieces interieures actuelles, portes fermees, sans leviers : socle/ensemble.py les lit a la place de semis6.npz."""
    from atelier import vide
    vide(); P, _, F = pieces_fus(fus); D = {}
    for o, l, g, e in P:
        if g.startswith(FIN_LEVIERS): continue
        v, t = fus_h(o); mi = np.empty(len(o.data.loop_triangles), np.int32); o.data.loop_triangles.foreach_get("material_index", mi)
        for k in np.unique(mi):                      # une entree par matiere : la couleur rebondit (piece#0, piece#1...)
            m = o.data.materials[k] if k < len(o.data.materials) else None; n = "" if m is None else m.name.rsplit(".", 1)[0] if m.name[-3:].isdigit() else m.name; g_ = "%s#%d" % (o.name, k); u, i = np.unique(t[mi == k], return_inverse=True); D[g_ + "|v"], D[g_ + "|t"], D[g_ + "|c"] = v[u], i.reshape(-1, 3).astype(np.int32), np.array(F[n][0] if n in F else (.45, .45, .43), np.float32)[:3]
    np.savez_compressed(sortie + ".neuf.npz", **D); os.replace(sortie + ".neuf.npz", sortie); print("ecrans : %d pieces, %d triangles -> %s" % (len(D) // 3, sum(len(v) for k, v in D.items() if k.endswith("|t")), sortie), flush=True)


def cuit(fus, dans, zones, lettres, taille, ech):
    import bpy, atelier as A, assemble as AS, ensemble as EN, cuire as CU, matieres as MA, rendu as RE
    t0 = time.time(); A.vide()
    if zones:
        q = AS.fichier; AS.fichier = lambda z: os.path.join(zones, z + "_bas.blend") if os.path.exists(os.path.join(zones, z + "_bas.blend")) else q(z)
    Z, _ = AS.reunit(); S = bpy.context.scene; S.render.engine = "CYCLES"; RE.gpu(); AS.finitions(Z, True); EN.ciel(); EN.matieres_simples(Z); EN.cache_annexes(Z); P, MF, F = pieces_fus(fus)
    for m in MF: n = m.name.rsplit(".", 1)[0] if m.name[-3:].isdigit() else m.name; EN.simple(m, F[n][0][:3] if n in F else (.45, .45, .43))
    noms = {o.name.split(".")[0] for o, *_ in P}; fixe, porte = EN.peau(noms); fond = EN.fond(); print("scene prete : %d pieces du fuselage, %d du poste, calcul sur %s, %.0f s" % (len(P), sum(map(len, Z.values())), S.cycles.device, time.time() - t0), flush=True)
    levier = {o for o, l, g, e in P if g.startswith(FIN_LEVIERS)}; B = S.render.bake; B.use_clear = False; B.margin = 0; B.target = "IMAGE_TEXTURES"; B.use_cage = B.use_selected_to_active = False; B.use_pass_direct = B.use_pass_indirect = True; B.use_pass_color = False; S.cycles.use_denoising = S.cycles.use_adaptive_sampling = False; S.cycles.max_bounces = S.cycles.diffuse_bounces = 3; S.cycles.transparent_max_bounces = 8; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False; os.makedirs(dans, exist_ok=True)
    poste = [o for O in Z.values() for o in O if not o.hide_render]; bouge = {"POR_013", "GAU_034"}      # la garniture de porte du poste ne part pas dans le jeu
    for z in Z:
        m = SOCLE + "/../zones/%s/sortie/mouvements.json" % z; bouge |= {q["noeud"] for q in json.load(open(m, encoding="utf-8"))} if os.path.exists(m) else set()

    def fixe_(o):
        while o:
            if o.name.split(".")[0] in bouge: return False
            o = o.parent
        return True
    fixes_poste = [o for z, O in Z.items() if z not in ("volants", "sieges") for o in O if o in poste and fixe_(o)]; print("pieces fixes du poste : %d sur %d" % (len(fixes_poste), len(poste)), flush=True)

    def image(n): im = bpy.data.images.new(n, taille, taille, alpha=True, float_buffer=True); im.generated_color = (0, 0, 0, 0); return im

    def tire(im): a = np.empty(taille * taille * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); a = a.reshape(taille, taille, 4)[::-1]; return a[..., :3].mean(2), a[..., 3] > 0

    def bake(e, im, genre, ech):
        for m in e.data.materials: n = m.node_tree; n.nodes["CIBLE"].image = im; n.nodes.active = n.nodes["CIBLE"]
        for x in bpy.context.view_layer.objects: x.select_set(False)
        e.select_set(True); bpy.context.view_layer.objects.active = e; S.cycles.samples = ech
        bpy.ops.object.bake(type="AO") if genre == "AO" else bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"})
    for l in lettres:
        t = time.time(); V, W, C = np.zeros((taille, taille), np.float32), np.zeros((taille, taille), np.float32), np.zeros((taille, taille), bool); Q, J = np.ones((taille, taille), np.float32), {}
        lots = [("fixes", [o for o, k, g, e in P if k == l and e == "FUSELAGE" and o not in levier]), ("porte", [o for o, k, g, e in P if k == l and e == "PORTE_PILOTE" and o not in levier]), ("leviers", [o for o, k, g, e in P if k == l and o in levier])]
        for nom, bas in lots:
            bas = [o for o in bas if not o.get("jumeau")]
            if not bas: continue
            e, U = CU._joint(bas, [np.zeros(3)] * len(bas), "LOT_" + l + nom); assert U.min() > -.02 and U.max() < 1.02, (l, nom, U.min(), U.max())
            for o, *_ in P: o.hide_render = o in levier or o in bas
            for o in poste + [fixe, porte, fond]: o.hide_render = False
            im = image("L_%s_%s" % (l, nom)); bake(e, im, "LUMIERE", ech); a, c = tire(im); x = EN.renverse(e); me = e.data; bpy.data.objects.remove(e); bpy.data.meshes.remove(me); e = x; im = image("L2"); bake(e, im, "LUMIERE", ech); b, c2 = tire(im); a = EN.choisit(np.where(c, a, 0), np.where(c2, b, 0), ech); c = c | c2; V[c], C = np.maximum(a[c], SOL), C | c
            if nom != "leviers":                     # bouche de pres par l'autre cote de l'embrasure : ne se voit que porte ouverte. Deux cuissons, sans et avec cet autre cote : le propre creux de la piece ne compte pas
                S.world.light_settings.distance = .03; vus = [o for o, k, g, x in P if (x == "PORTE_PILOTE") == (nom == "fixes") and o not in levier] + [porte if nom == "fixes" else fixe]
                for o in [o for o, *_ in P] + poste + [fixe, porte, fond]: o.hide_render = True
                im = image("W0"); bake(e, im, "AO", 64); a0, c0 = tire(im)
                for o in vus: o.hide_render = False
                im = image("W1"); bake(e, im, "AO", 64); a1, c1 = tire(im); W[c1] = np.clip(1 - a1 / np.maximum(a0, .1), 0, 1)[c1]
            if nom == "fixes":                       # contact des pieces FIXES du poste : cuire_fus.py ne les connait pas, la piece voisine du poste, elle, a son ombre de contact. Rapport des deux ombres, sans et avec elles, a la meme portee (4 pouces)
                S.world.light_settings.distance = .1016
                for o in [o for o, *_ in P] + poste + [fixe, porte, fond]: o.hide_render = True
                for o, k, g, x in P: o.hide_render = x != "FUSELAGE" or o in levier or o in bas
                im = image("Q0"); bake(e, im, "AO", 256); a0, c0 = tire(im)
                for o in fixes_poste: o.hide_render = False
                im = image("Q1"); bake(e, im, "AO", 256); a1, c1 = tire(im); Q[c1] = np.clip((.12 + .88 * a1) / (.12 + .88 * a0), 0, 1)[c1]
            for o in bas: J[o.name] = nom
            J.update({k: v for k, v in EN.par_piece(bas, V).items()}); me = e.data; bpy.data.objects.remove(e); bpy.data.meshes.remove(me); print("  %s %-8s %3d pieces, %.0f s" % (l, nom, len(bas), time.time() - t), flush=True)
        f = os.path.join(dans, "fus_%s" % l); np.savez_compressed(f + ".neuf.npz", V=V.astype(np.float16), W=W.astype(np.float16), Q=Q.astype(np.float16), C=C); os.replace(f + ".neuf.npz", f + ".npz"); json.dump(dict(lettre=l, heure=time.strftime("%d/%m %H:%M"), taille=taille, ech=ech, fus=os.path.getmtime(os.path.join(fus, "fus1.blend")), pieces={k: v for k, v in J.items() if not isinstance(v, str)}), open(f + ".json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("lumiere du fuselage %s : couvert %.1f %%, sans lumiere %.2f %%, %.0f s" % (l, 100 * C.mean(), 100 * (V[C] <= SOL).mean(), time.time() - t), flush=True)
    print("lumiere du fuselage terminee en %.0f s" % (time.time() - t0), flush=True)


# ------------------------------------------------------------------ dans le Python de l'atelier
def md5(f): return hashlib.md5(open(f, "rb").read()).hexdigest()


def fondu(a): x = np.clip((a - RIEN) / (PLEIN - RIEN), 0, 1); return x * x * (3 - 2 * x)


def facteur(l, nom, fus, dans, taille, raccord=True):
    """Facteur (0..1) de la planche l, image taille x taille, ligne 0 en haut."""
    sys.path.insert(0, SOCLE); import ensemble as EN
    from PIL import Image
    from scipy import ndimage as ND
    d = np.load(os.path.join(dans, "fus_%s.npz" % l)); V, W, C = d["V"].astype(np.float32), d["W"].astype(np.float32), d["C"]; n = V.shape[0]; s = 2.0 * n / 2048; V = EN.lisse_lumiere(np.where(C, V, 0), C.astype(np.float32), s); W = EN.lisse(np.where(C, W, 0), C.astype(np.float32), s / 2)
    f = np.clip(np.clip(V / EN.reference(), 0, 1) ** EN.GAMMA, EN.MINI, 1); Q = EN.lisse(np.where(C, d["Q"].astype(np.float32), 0), C.astype(np.float32), .7 * s); w = np.clip((W - .45) / .30, 0, 1); f = f * Q * (1 - w) + w
    P = np.load(os.path.join(fus, nom + "_position.npy"), mmap_mode="r"); k = P.shape[0] // n; a = -np.asarray(P[::-1][k // 2::k, k // 2::k, 1])
    y, x = ND.distance_transform_edt(~C, return_distances=False, return_indices=True); d_ = np.hypot(y - np.arange(n)[:, None], x - np.arange(n)[None]); ilot = a < 149.9          # 150 : pixel hors de tout ilot (carte des positions)
    y_, x_ = ND.distance_transform_edt(~ilot, return_distances=False, return_indices=True); a = a[y_, x_]
    f = np.where(C, f, np.where(d_ <= 2, f[y, x], 1)); f = 1 - np.where(ilot | C, fondu(a), 0) * (1 - f)          # la planche P porte aussi la porte de cabine, que cette lumiere ne regarde pas et ne doit pas assombrir
    y, x = ND.distance_transform_edt(~(ilot | C), return_distances=False, return_indices=True); f = f[y, x].astype(np.float32)          # debord : la valeur du pixel d'ilot le plus proche
    f = np.asarray(Image.fromarray(f).resize((taille, taille), Image.BILINEAR)); q = EN.carte_raccord(os.path.join(dans, "raccord_%s.npz" % l), os.path.join(dans, "fus_%s.npz" % l)) if raccord else None; return f if q is None else np.clip(f * np.asarray(Image.fromarray(q).resize((taille, taille), Image.BILINEAR)), 0, 1)


def peinte(l, dans, texture):
    """COMP sortie de la peinture, avant toute multiplication : la carte gardee si celle de texture est deja notre resultat."""
    sys.path.insert(0, FUS); import jeux_fus as JF
    n = JF.JEUX[l]["mat"] + "_COMP.png"; s, b, fn = os.path.join(texture, n), os.path.join(dans, "brut", n), os.path.join(dans, "brut", "note.json"); note = json.load(open(fn)) if os.path.exists(fn) else {}; return b if note.get(n) == md5(s) and os.path.exists(b) else s


def applique(fus, dans, texture, sortie, lettres):
    sys.path.insert(0, FUS); import jeux_fus as JF
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; brut = os.path.join(dans, "brut"); os.makedirs(brut, exist_ok=True); sortie = sortie or texture; os.makedirs(sortie, exist_ok=True); fn = os.path.join(brut, "note.json"); note = json.load(open(fn)) if os.path.exists(fn) else {}
    for l in lettres:
        j = JF.JEUX[l]; n = j["mat"] + "_COMP.png"; s = os.path.join(texture, n); b = os.path.join(brut, n)
        if note.get(n) != md5(s) or not os.path.exists(b): open(b + ".neuf", "wb").write(open(s, "rb").read()); os.replace(b + ".neuf", b)      # carte neuve (sortie de la peinture) ; sinon c'est deja notre resultat : on repart de la carte gardee
        a = np.array(Image.open(b).convert("RGB")); f = facteur(l, j["nom"], fus, dans, a.shape[0]); avant = a[..., 0].mean(); a[..., 0] = np.clip(a[..., 0] * f + .5, 8, 255); o = os.path.join(sortie, n); Image.fromarray(a).save(o + ".neuf", "PNG", compress_level=6); os.replace(o + ".neuf", o); note[n] = md5(o); json.dump(note, open(fn, "w")); print("lumiere d'ensemble %s %-32s rouge moyen %.0f -> %.0f, facteur median des pixels touches %.2f" % (l, n, avant, a[..., 0].mean(), np.median(f[f < .995]) if (f < .995).any() else 1), flush=True)
    print("lumiere du fuselage appliquee", flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; opt = dict(x.split("=", 1) for x in a if "=" in x); sys.path.insert(0, SOCLE); l = opt.get("lettres", "CPG")
    if a[0] == "ecrans": ecrans(opt["fus"], opt.get("sortie_ecrans", ECRANS))
    elif a[0] == "cuit": cuit(opt["fus"], opt["dans"], opt.get("zones"), l, int(opt.get("taille", 2048)), int(opt.get("ech", 128)))
    elif a[0] == "applique": applique(opt["fus"], opt["dans"], opt["texture"], opt.get("sortie"), l)
