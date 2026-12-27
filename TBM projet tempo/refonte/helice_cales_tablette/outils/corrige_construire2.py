# -*- coding: utf-8 -*-
import sys; O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils/"; sys.path.insert(0, O)
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/"; bloc = open(O + "allege_bloc.py", encoding="utf-8").read()
pieces = '''

# ecart permis a l'allegement, en mm ; (piece, matiere) l'emporte sur (piece). Ce qui se voit a 30 cm dans une decoupe est tenu a moins de 0,2 mm, le fond a 0,4
TOLERANCE = {"PIED": .15, "CONTREPOIDS": .22, "FAISCEAUX_DEGIVRAGE": .18, "MOYEU_AV_295": .30, "MOYEU_AR_295": .30, "BOULONS_430": .30, "GRAISSEURS_470": .25, "ENTRETOISES": .35, "BOULONS_412": .40, "CLOISON_AR": .40, ("CLOISON_AR", "alu_poli"): .12,
             "BAGUE_DEGIVRAGE": .45, "ANNEAU_BETA_620": .35, "ECROUS_530": .35, "RESSORTS_590": .35, "MASSES_EQUILIBRAGE": .25, "TIGE_270": .40, "ANNEAU_630": .45, "TIGES_550": .40, "MANCHONS_540": .45, "CYLINDRE_40": .45, "VIS_CONE": .09, "CLOISON_AV": .50}


def maille(o):
    """Sommets (mm), triangles, coins (UV, normale), matiere, face d'origine, et poids de l'os fixe si la piece est souple."""
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); X = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", X); v, l, f = np.zeros(n * 3, np.int32), np.zeros(n * 3, np.int32), np.zeros(n, np.int32); me.loop_triangles.foreach_get("vertices", v); me.loop_triangles.foreach_get("loops", l); me.loop_triangles.foreach_get("polygon_index", f)
    uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); N = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", N); m = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", m); A = np.c_[uv.reshape(-1, 2), N.reshape(-1, 3)].astype(np.float64)[l].reshape(-1, 3, 5); P = None
    if len(o.vertex_groups) > 1:
        i = o.vertex_groups["FIXE"].index; P = np.array([next((g.weight for g in s.groups if g.group == i), 0.0) for s in me.vertices])
    return X.reshape(-1, 3) * 1000, v.reshape(-1, 3), A, m[f], f, P


def allege_piece(o):
    """Remplace le maillage d'une piece par sa version allegee ; le resultat est garde dans <travail>/allege et relu tant que la piece et la tolerance ne changent pas."""
    nom = o.data.name.split(".")[0]; X, T, A, m, _, P = maille(o); me = o.data; mats = [x.name for x in me.materials]; tol = np.array([TOLERANCE.get((nom, mats[k]), TOLERANCE.get(nom, .3)) for k in range(len(mats))])[m]; poids = {g.name: np.zeros(len(X)) for g in o.vertex_groups}
    for s in me.vertices:
        for g in s.groups: poids[o.vertex_groups[g.group].name][s.index] = g.weight
    h = hashlib.md5(repr((nom, len(X), len(T))).encode()); [h.update(np.round(x, 4).astype(np.float32).tobytes()) for x in (X, A, T, m, tol, np.zeros(1) if P is None else P)]; f = os.path.join(SORTIE, "allege", "%s_%s.npz" % (nom, h.hexdigest()[:12])); os.makedirs(os.path.dirname(f), exist_ok=True)
    if os.environ.get("VUES") == "pieces":
        np.savez_compressed(f[:-4] + ".a_faire.npz", X=X, T=T, A=A, m=m, tol=tol, P=np.zeros(0) if P is None else P); return len(T), len(T)
    if os.path.exists(f): Z = np.load(f); g, t, a, m2 = Z["g"], Z["t"], Z["a"], Z["m"]
    else: g, t, a, m2 = allege(X, T, A, m, tol, P=P); m2 = np.array(m2); np.savez_compressed(f, g=g, t=t, a=a, m=m2)
    me.clear_geometry(); me.from_pydata((X[g] / 1000).tolist(), [], t.tolist()); me.polygons.foreach_set("use_smooth", [True] * len(t)); me.polygons.foreach_set("material_index", m2.astype(np.int32)); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", a[..., :2].astype(np.float32).ravel()); me.update(); assert len(me.polygons) == len(t); me.normals_split_custom_set(a[..., 2:].reshape(-1, 3).tolist()); me.update()
    for n, w in poids.items():
        for i, x in enumerate(w[g]):
            if x > 1e-4: o.vertex_groups[n].add([i], float(x), "REPLACE")
    return len(T), len(t)
'''
remplace(S + "construire.py", [
 ('''def retire(o, garde):
    """Retire les faces cachees''', bloc.rstrip("\n") + pieces + '''

def retire(o, garde):
    """Retire les faces cachees'''),
 ('''        o.data.calc_loop_triangles(); bil[n] = (TN[n], len(o.data.loop_triangles))''', '''        o.data.calc_loop_triangles(); reste = len(o.data.loop_triangles); bil[n] = (TN[n], reste, allege_piece(o)[1] if reste else 0)'''),
 ('''    print("faces cachees retirees en %.0f s :" % (time.time() - T0_), {k: "%d -> %d" % v for k, v in sorted(bil.items(), key=lambda e: -e[1][0])});''', '''    if os.environ.get("VUES") == "pieces":
        print("pieces a alleger ecrites"); sys.stdout.flush(); os._exit(0)
    print("faces cachees retirees et pieces allegees en %.0f s :" % (time.time() - T0_), {k: "%d -> %d -> %d" % v for k, v in sorted(bil.items(), key=lambda e: -e[1][0])}); print("     mecanisme et cone : %d triangles, %d vus, %d apres allegement" % tuple(sum(v[i] * (5 if k.split(".")[0] in ("PIED", "CONTREPOIDS") else 1) for k, v in bil.items()) for i in (0, 1, 2)));'''),
 ('''    """Une face est gardee si, a l'un des calages, au moins SEUIL_VU des rayons partis d'elle sortent par une decoupe du cone ou derriere lui, nez du capot en place ; puis on regarde avec des centaines de cameras et on rend toute face dont le manque se verrait.
    Le resultat est garde dans <travail>/faces_vues.npz : une construction dont la forme n'a pas change le relit au lieu de refaire le calcul (10 a 30 minutes).
    VUES=ecrit dans l'environnement : ecrit seulement la scene (vus_scene.npz) et s'arrete ; helice_cales_tablette/outils/voir_faces.py fait alors le calcul sans tenir Blender ouvert, puis on relance."""''',
  '''    """Une face est gardee si elle couvre au moins PIXELS_VUS pixels dans la somme des vues de cameras() aux six calages (240 millions de pixels), nez du capot en place ; ensuite les autres sont retirees pour de bon, on regarde de nouveau, et on rend toute face dont le manque se verrait.
    Le resultat est garde dans <travail>/faces_vues.npz : une construction dont la forme n'a pas change le relit au lieu de refaire le calcul (10 a 30 minutes).
    VUES dans l'environnement : ecrit = ecrit la scene (vus_scene.npz) et s'arrete, helice_cales_tablette/outils/voir_faces.py fait alors le calcul sans tenir Blender ouvert ; pieces = ecrit les pieces a alleger et s'arrete, helice_cales_tablette/outils/allege_pieces.py les allege de meme."""'''),
 ('''SEUIL_VU = .012                                                # une face vue depuis moins de 1,2 % des directions disparait : au fond d'une fente, devant le noir du cone''', '''PIXELS_VUS = 60                                                # une face qui couvre moins de 60 pixels sur 240 millions disparait : au fond d'une fente, devant le noir du cone'''),
 ('''h = hashlib.md5(repr((CALAGES, SEUIL_VU, len(NEZ))).encode())''', '''h = hashlib.md5(repr((CALAGES, len(NEZ))).encode())'''),
 ('''    for b, (T, P, Q) in zip(CALAGES, S):
        cible = ~np.concatenate([VU[cles[k]][Q[P == k]] for k in range(len(PIECES))] + [np.ones((P < 0).sum(), bool)]) & ~np.isin(P, pales_); r, txt = rayons("fuite", T, cible * 4, n, 0, fils); v = cible & (r.reshape(-1, 2).max(1) >= SEUIL_VU * n)
        for k in np.unique(P[v]):
            VU[cles[k]][Q[v & (P == k)]] = True
        print("     calage %5.1f :" % b, txt, flush=True)
''', '''    px = {n: np.zeros(len(v), np.int64) for n, v in VU.items()}; K = cameras(); open(os.path.join(SORTIE, "rayons_tmp.cam"), "wb").write(np.int32(len(K)).tobytes() + K.tobytes())
    for b, (T, P, Q) in zip(CALAGES, S):
        r, txt = rayons("vues", T, np.zeros(len(T), np.uint8), os.path.join(SORTIE, "rayons_tmp.cam"), 190, fils)
        for k in range(len(PIECES)):
            np.add.at(px[cles[k]], Q[P == k], r[P == k])
        print("     calage %5.1f :" % b, txt, flush=True)
    if S:
        VU = {n: v >= PIXELS_VUS for n, v in px.items()}
'''),
 ('''        rendu = 0
        for b, (T, P, Q) in zip(CALAGES, S):
            ote = np.concatenate([~VU[cles[k]][Q[P == k]] if k not in fige else np.zeros((P == k).sum(), bool) for k in range(len(PIECES))] + [np.zeros((P < 0).sum(), bool)]); K = cameras(); open(os.path.join(SORTIE, "rayons_tmp.cam"), "wb").write(np.int32(len(K)).tobytes() + K.tobytes())
            r, txt = rayons("vues", T, ote * 8, os.path.join(SORTIE, "rayons_tmp.cam"), 190, fils); v = ote & (r > 2); rendu += int(v.sum())
            for k in np.unique(P[v]):
                VU[cles[k]][Q[v & (P == k)]] = True
''', '''        rendu = 0; manque = {n: np.zeros(len(v), np.int64) for n, v in VU.items()}
        for b, (T, P, Q) in zip(CALAGES, S):
            ote = np.concatenate([~VU[cles[k]][Q[P == k]] if k not in fige else np.zeros((P == k).sum(), bool) for k in range(len(PIECES))] + [np.zeros((P < 0).sum(), bool)])
            r, txt = rayons("vues", T, ote * 8, os.path.join(SORTIE, "rayons_tmp.cam"), 190, fils)
            for k in range(len(PIECES)):
                q = (P == k) & ote; np.add.at(manque[cles[k]], Q[q], r[q])
        for n_, v in manque.items():
            rendu += int((v >= PIXELS_VUS).sum()); VU[n_] |= v >= PIXELS_VUS
'''),
])
