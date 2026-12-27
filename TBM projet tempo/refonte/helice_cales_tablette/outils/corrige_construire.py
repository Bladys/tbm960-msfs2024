# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/"
t = open(S + "construire.py", encoding="utf-8").read().replace("\r\n", "\n")
a0 = t.index("BILAN = {}\n\n\ndef range_atlas("); a1 = t.index('# ================================================================== 6. squelette et animation du pas\n'); a2 = t.index("SC.frame_set(int(round(90 - C.BETA_PETIT_PAS)))\n\n# ================================================================== 7. bilan et sauvegarde")
planches, squelette = t[a0:a1], t[a1:a2]
planches2 = planches.replace('# ================================================================== 6.', '# ================================================================== 7.').rstrip("\n").replace('range_atlas("C", 1330, 700, 712, 2048, 4)', '''uv0 = np.zeros(len(cone.data.loops) * 2, np.float32); cone.data.uv_layers[0].data.foreach_get("uv", uv0); uv0 = uv0.reshape(-1, 2).astype(np.float64).copy()
range_atlas("C", 6, 6, 2036, 2048, 6)
uv1 = np.zeros(len(cone.data.loops) * 2, np.float32); cone.data.uv_layers[0].data.foreach_get("uv", uv1); A = PC.releve_uv(uv0, uv1.reshape(-1, 2)); SC["UV_CONE"] = json.dumps(A)      # l'exporteur y place la coque de chaque niveau de detail
print("     cone : px par pouce", {k: round(math.sqrt(abs(v[0] * v[4] - v[1] * v[3])) * 2048, 1) for k, v in A.items()})''')
assert planches2 != planches
cull = '''# ================================================================== 6 bis. triangles que personne ne voit : retires a la source, avant le rangement des planches
VUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "outils", "vus.exe")
CALAGES = (C.BETA_DRAPEAU, 62.0, B0, C.BETA_PETIT_PAS, 5.0, C.BETA_REVERSE)      # drapeau, a mi-course, petit pas, inversion


def triangle_scene(b):
    """Toutes les pieces au calage b, cone pose : triangles en metres, et pour chacun la piece et la face. Une face vue de dos est transparente, comme dans le jeu."""
    SC.frame_set(int(90 - b), subframe=(90 - b) % 1); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); T, P, Q = [], [], []
    for k, o in enumerate(PIECES):
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); M = np.array(e.matrix_world); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        v, f = np.zeros(len(me.loop_triangles) * 3, np.int32), np.zeros(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("vertices", v); me.loop_triangles.foreach_get("polygon_index", f)
        T.append(co[v.reshape(-1, 3)]); P.append(np.full(len(f), k)); Q.append(f); e.to_mesh_clear()
    return np.concatenate(T).astype(np.float32), np.concatenate(P), np.concatenate(Q)


def rayons(mode, T, drap, *reste):
    f = os.path.join(SORTIE, "rayons_tmp"); open(f + ".tri", "wb").write(np.int32(len(T)).tobytes() + T.tobytes()); np.asarray(drap, np.uint8).tofile(f + ".drap")
    r = subprocess.run([VUS, mode, f + ".tri", f + ".drap", f + ".oct"] + [str(x) for x in reste], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr
    return np.fromfile(f + ".oct", np.uint16 if mode == "fuite" else np.int32), r.stdout.strip().splitlines()[-1]


def cameras():
    """Un oeil a 25, 45 et 90 cm de chaque decoupe et de l'arriere de la cloison, dans toutes les directions."""
    K = []; n = 46; i = np.arange(n) + .5; ph = math.pi * (1 + 5 ** .5) * i; z = 1 - 2 * i / n; D = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1)
    buts = [np.array([*polaire(8.4, t), -.8]) for t in C.THETA_PALES] + [np.array([*polaire(6.0, t), -4.2]) for t in (90, 210, 330)] + [np.array([0, 0, -4.0])]
    for but in buts:
        for d in D:
            for r in (10.0, 18.0, 36.0):
                o = but + d * r
                if np.hypot(o[0], o[1]) < float(C.rayon_cone(o[2])) + .5 and C.A_CONE_AR < o[2] < C.A_CONE_AV:
                    continue                                       # dans le cone
                x = np.cross(d, (0, 1, 0)); x /= np.linalg.norm(x) + 1e-9; B = VERS_BLENDER[:3, :3]; K.append(np.r_[B @ o * IN, B @ -d, B @ x, .30 if r < 40 else .2])
    return np.array(K, np.float32)


def retire(o, garde):
    """Retire les faces cachees sans changer les normales de celles qui restent."""
    me = o.data; N = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", N); me.attributes.new("n0", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", N)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[int(i)] for i in np.nonzero(~garde)[0]], context="FACES"); bm.to_mesh(me); bm.free()
    N = np.zeros(len(me.loops) * 3, np.float32); me.attributes["n0"].data.foreach_get("vector", N); me.attributes.remove(me.attributes["n0"]); me.normals_split_custom_set(N.reshape(-1, 3).tolist()); me.update()


def retire_caches(n1=160, n2=1100, fils=6):
    """Une face est gardee si, a l'un des calages, un rayon parti d'elle sort par une decoupe du cone ou par l'arriere ; puis on regarde avec des centaines de cameras et on rend toute face dont le manque se verrait."""
    cles = [o.data.name for o in PIECES]; VU = {}; TN = {}; EX = {}
    for o in PIECES:
        if o.data.name not in VU:
            VU[o.data.name] = np.zeros(len(o.data.polygons), bool); o.data.calc_loop_triangles(); TN[o.data.name] = len(o.data.loop_triangles)
    fige = {k for k, o in enumerate(PIECES) if o["groupe"] == "PALES" and o.name.startswith("PALE_") or o.name == "CONE_HELICE"}      # la pale et la coque ne sont pas entamees
    S = [triangle_scene(b) for b in CALAGES]; T0_ = time.time()
    for n1_, n2_ in ((n1, 0), (0, n2)):                            # d'abord un tour rapide, puis beaucoup de rayons pour les faces encore jamais vues
        for b, (T, P, Q) in zip(CALAGES, S):
            deja = np.concatenate([VU[cles[k]][Q[P == k]] for k in range(len(PIECES))]); cible = ~deja & (~np.isin(P, list(fige - {k for k in fige if PIECES[k].name == "CONE_HELICE"})) if n1_ else ~np.isin(P, list(fige)))
            r, txt = rayons("fuite", T, cible * 4, n1_ + 0 or 1, n2_, fils); v = r.reshape(-1, 2).max(1) > 0
            for k in np.unique(P[v]):
                VU[cles[k]][Q[v & (P == k)]] = True
            print("     calage %5.1f :" % b, txt, flush=True)
    k = next(i for i, o in enumerate(PIECES) if o.name == "CONE_HELICE"); me = PIECES[k].data; mat = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mat); ce = np.zeros(len(me.polygons) * 3); me.polygons.foreach_get("center", ce)
    a = -ce.reshape(-1, 3)[:, 1] / IN; print("     dedans du cone : vu jusqu'a a = %.2f po (arc %.1f ; la face interieure commence a l'arc %.1f)" % (a[(mat == 1) & VU["CONE_HELICE"]].max(), PC.arc_de(a[(mat == 1) & VU["CONE_HELICE"]].max()), PC.M_DEDANS))
    for tour in range(3):                                          # verification par l'image : aucun trou visible
        rendu = 0
        for b, (T, P, Q) in zip(CALAGES, S):
            ote = np.concatenate([~VU[cles[k]][Q[P == k]] if k not in fige else np.zeros((P == k).sum(), bool) for k in range(len(PIECES))]); K = cameras(); open(os.path.join(SORTIE, "rayons_tmp.cam"), "wb").write(np.int32(len(K)).tobytes() + K.tobytes())
            r, txt = rayons("vues", T, ote * 8, os.path.join(SORTIE, "rayons_tmp.cam"), 190, fils); v = ote & (r > 0); rendu += int(v.sum())
            for k in np.unique(P[v]):
                VU[cles[k]][Q[v & (P == k)]] = True
        print("     cameras, tour %d : %d triangles a rendre ; %s" % (tour + 1, rendu, txt), flush=True)
        if not rendu:
            break
    bil = {}
    for o in PIECES:
        n = o.data.name
        if n in bil or PIECES.index(o) in fige:
            continue
        g = VU[n]
        if not g.all():
            retire(o, g)
        o.data.calc_loop_triangles(); bil[n] = (TN[n], len(o.data.loop_triangles))
    for f in ("tri", "drap", "oct", "cam", "oct.cam", "oct.trou"):
        f = os.path.join(SORTIE, "rayons_tmp." + f)
        if os.path.exists(f):
            os.remove(f)
    for o in [o for o in PIECES if not len(o.data.polygons)]:      # piece entierement cachee
        print("     jamais vue, retiree :", o.name); PIECES.remove(o); bpy.data.objects.remove(o)
    print("faces cachees retirees en %.0f s :" % (time.time() - T0_), {k: "%d -> %d" % v for k, v in sorted(bil.items(), key=lambda e: -e[1][0])}); json.dump(bil, open(os.path.join(SORTIE, "faces_cachees.json"), "w"), indent=1); return bil


os.makedirs(SORTIE, exist_ok=True); retire_caches()

'''
neuf = squelette.rstrip("\n") + "\n\n" + cull + "# ================================================================== 7. rangement des planches\n" + planches2 + "\n\n"
remplace(S + "construire.py", [
    ("import sys, os, math, json, time\n", "import sys, os, math, json, time, subprocess\n"),
    ('E = "MECANISME"; I = "INTERNE"\n', 'E = "MECANISME"\n'),
    ('''vis, bague, butee, p50, v50 = PM.accessoires_cylindre()
pose(vis, "VIS_90", E, "FIXE", "Vis de fixation du cylindre", "90-95", 21.5)
pose(bague, "BAGUE_43", I, "FIXE", "Bague de guidage de la tige et circlip", "41-43", 16.0, atlas="B", densite=.7)
''', '''vis, butee, p50, v50 = PM.accessoires_cylindre()
pose(vis, "VIS_90", E, "FIXE", "Vis de fixation du cylindre", "90-95", 21.5)
'''),
    ('''res, siege = PM.ressort_drapeau()
pose(lisse(res, 62), "RESSORT_110", I, "RESSORT", "Ressort de mise en drapeau", 110, 11.0, atlas="B", densite=.7)
pose(siege, "SIEGE_100", I, "FIXE", "Siège du ressort", 100, 12.8, atlas="B", densite=.7)
pose(PM.tiges_guides(), "GUIDES_250", I, "FIXE", "Tiges anti-rotation de la fourche", 250, 0.0, atlas="B", densite=.7)
''', ''),
    ('''"Faisceaux du dégivrage des pales et barrettes à bornes", "", -12.0, atlas="B", densite=.5)
''', '''"Faisceaux du dégivrage des pales, colliers et barrettes à bornes", "", -12.0, atlas="B", densite=.8)
pose(PM.masses_equilibrage(), "MASSES_EQUILIBRAGE", E, "FIXE", "Masses d'équilibrage sur la cloison", "", -11.0, atlas="B", densite=.8)
'''),
    ('''pose(PM.piston(), "PISTON_210", I, "FOURCHE", "Piston : l'huile le pousse vers le petit pas", "210-240", 25.0, atlas="B", coupe=True)
''', ''),
    ('''pose(PM.ecrou_piston(), "ECROU_200", I, "FOURCHE", "Écrou de piston : butée inversion", 200, 27.5, atlas="B", densite=.7)
pose(PM.coupelle(), "COUPELLE_120", I, "FOURCHE", "Coupelle du ressort et demi-clavettes", "120-275", 9.5, atlas="B", densite=.7, coupe=True)
f = PM.fourche()
pose(f, "FOURCHE_500", I, "FOURCHE", "Fourche : entraîne les cinq galets de pale", 500, 0.0, atlas="B")
p510, v520 = PM.plaque_510()
pose(p510, "PLAQUE_510", I, "FOURCHE", "Plaque en étoile : pousse les manchons bêta", 510, 2.2, atlas="B")
pose(v520, "VIS_520", I, "FOURCHE", "Vis de la plaque en étoile", 520, 3.6, atlas="B", densite=.7)
''', ''),
    ('ch_p, ch_m, bil, jnt = PP.roulement()\n', ''),
    ('''"Contrepoids en acier : rappelle la pale vers le drapeau", "", (0, 5, 14), "A", 1.0),
            ("EQUERRE_950", PP.equerre(), I, "Équerre du tourillon de pale", "920-960", (0, 0, 9.0), "B", 1.0),
            ("GALET_970", lisse(PP.galet(), 40), I, "Galet : glisse dans la gorge de la fourche", "970-1000", (0, 0, 7.2), "B", 1.0),
            ("CHEMIN_PALE_1070", ch_p, I, "Chemin de roulement côté pale", 1070, (0, 0, 15.2), "B", .6),
            ("BILLES_1080", lisse(bil, 90), I, "33 billes de 3/8 in", 1080, (0, 0, 16.2), "B", .6),
            ("CHEMIN_MOYEU_1090", ch_m, I, "Chemin de roulement côté moyeu", 1090, (0, 0, 17.2), "B", .6),
            ("JOINT_1050", lisse(jnt, 70), I, "Joint du pied de pale", "1030-1050", (0, 0, 17.6), "B", .5)]
''', '''"Contrepoids en acier : rappelle la pale vers le drapeau", "", (0, 5, 14), "A", 1.0)]
'''),
    ('''        fixe = nom in ("CHEMIN_MOYEU_1090", "JOINT_1050")
        enregistre(o, "%s_%d" % (nom, k + 1), gr, "FIXE" if fixe else "PALE_%d" % (k + 1), lib''', '''        enregistre(o, "%s_%d" % (nom, k + 1), gr, "PALE_%d" % (k + 1), lib'''),
    ('cone = PC.coque(0, **PC.UV_CONE)\nenregistre(cone, "CONE_HELICE", "CONE", "CONE", "Cône d\'hélice en aluminium, séparé", "", 62.0, atlas="CONE", coupe=True)', 'cone = PC.coque(0)\nenregistre(cone, "CONE_HELICE", "CONE", "CONE", "Cône d\'hélice en aluminium, séparé", "", 62.0, atlas="C", coupe=True)'),
    ('SMART = {"MOYEU_AV_295", "MOYEU_AR_295", "CYLINDRE_40", "BUTEE_60", "FOURCHE_500"}', 'SMART = {"MOYEU_AV_295", "MOYEU_AR_295", "CYLINDRE_40", "BUTEE_60"}'),
    (planches + squelette, neuf),
    ("# ================================================================== 7. bilan et sauvegarde", "# ================================================================== 8. bilan et sauvegarde"),
])
t = open(S + "construire.py", encoding="utf-8").read().replace("\r\n", "\n")
remplace(S + "construire.py", [
    ('''    if o["os"] == "RESSORT":
        a = -co[:, 1] / IN; w = np.clip((C.RESSORT["avant"] - a) / (C.RESSORT["avant"] - C.A_COUPELLE), 0, 1); paires = (("FOURCHE", w), ("FIXE", 1 - w))
    elif o["os"] == "RESSORT_BETA":''', '''    if o["os"] == "RESSORT_BETA":'''),
    ('''        w = np.clip((-co[:, 1] / IN + 2.60) / (2.60 - 1.76), 0, 1); w = w * w * (3 - 2 * w)''', '''        w = np.clip((-co[:, 1] / IN + 2.42) / (2.42 - 1.76), 0, 1); w = w * w * (3 - 2 * w)'''),
])
