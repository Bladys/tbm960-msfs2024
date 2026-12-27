# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, __file__.replace("\\", "/").rsplit("ed_", 1)[0])
from edite import edite
edite("construire_train.py", [
    ('blender --background --python construire_train.py -- <dossier de travail> [brut] [modules=corps,phare,...] [nom=train0.blend]\n'
     'brut : pas de rangement des UV ; matieres d\'apercu, pour les controles de forme."""\n'
     'import sys, os, math, json, time, importlib\n',
     'blender --background --python construire_train.py -- <dossier de travail> [brut] [modules=corps,phare,...] [nom=train0.blend] [cachees=1]\n'
     'brut : pas de rangement des UV ; matieres d\'apercu, pour les controles de forme.\n'
     'Faces cachees : quand tous les modules sont la (ou cachees=1), les faces que personne ne peut voir, train sorti, comprime, braque, a mi-course ou rentre, trappes et capot ouverts,\n'
     'quittent les pieces avant le rangement des planches. Elles restent dans train1.blend, a part (CACHE_<groupe>), pour que la cuisson garde les memes ombres ; finaliser_train.py les efface."""\n'
     'import sys, os, math, json, time, importlib, subprocess\n'),
    ('from finitions import F\n', 'from finitions import F\nfrom niveaux import garde_faces\n'),
    ('def matieres_apercu():\n',
     'REFONTE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); VUS = os.path.join(REFONTE, "outils", "vus.exe"); ECRANS = os.path.join(REFONTE, "train_avant", "ecrans.npz")          # lanceur de rayons ; peau du ventre et cloison, qui cachent sans etre a nous\n'
     'ENTIERES = ("PHARE_GLACE", "PHARE_OPTIQUES", "PHARE_MARQUAGE", "ETIQUETTE_")          # jamais entamees ; les deux dernieres, la glace et le marquage ne cachent rien\n'
     '\n\n'
     'def coupe(o, garde):\n'
     '    """Ne laisse a la piece que les faces du masque ; les normales des coins restent exactement les memes."""\n'
     '    me = o.data; n = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", n); tt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", tt); g = np.repeat(garde, tt)\n'
     '    vi = lambda: np.array([l.vertex_index for l in me.loops]); co = lambda: np.array([v.co for v in me.vertices]).reshape(-1, 3); av = co()[vi()][g]; garde_faces(me, garde); assert len(me.loops) == g.sum() and np.abs(co()[vi()] - av).max() < 1e-6, ("ordre des coins", o.name); me.normals_split_custom_set(n.reshape(-1, 3)[g].tolist()); me.update()\n'
     '\n\n'
     'def cherche_cachees():\n'
     '    """Masque des faces vues de chaque piece : un rayon parti au hasard de la face doit sortir de l\'avion dans au moins un des etats du mecanisme. Deux tours : 64 rayons pour toutes, puis 1000 pour celles qu\'on n\'a pas encore vues."""\n'
     '    P = [o for o in PIECES if len(o.data.polygons)]; T, Q, N = [], [], []\n'
     '    for o in P:\n'
     '        me = o.data; me.calc_loop_triangles(); c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); q = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("polygon_index", q)\n'
     '        T.append((np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN)[t.reshape(-1, 3)]); Q.append(q); N.append(len(me.polygons))\n'
     '    deb = np.cumsum([0] + [len(t) for t in T]); sign = "%d %.3f %d" % (deb[-1], sum(float(t.sum()) for t in T), os.path.getsize(ECRANS) if os.path.exists(ECRANS) else 0); f = os.path.join(SORTIE, "cachees.npz")\n'
     '    if os.path.exists(f) and str(np.load(f)["signature"]) == sign: VU = np.load(f)["vu"]; print("faces cachees : calcul deja fait")\n'
     '    else:\n'
     '        E = np.load(ECRANS)["P"].astype(float) if os.path.exists(ECRANS) else np.zeros((0, 3, 3)); print("ecrans : %d triangles" % len(E) if len(E) else "ATTENTION : pas d\'ecrans (%s), les pieces ne se cachent qu\'entre elles" % ECRANS)\n'
     '        drap = np.concatenate([np.full(len(t), 0 if o.name.startswith("PHARE_OPTIQUES") else 2 if o.name.startswith(ENTIERES) else 4, np.uint8) for o, t in zip(P, T)] + [np.zeros(len(E), np.uint8)]); VU = np.zeros(deb[-1], np.uint8); tmp = os.path.join(SORTIE, "cachees_tmp")\n'
     '        ETATS = [(1, 0, 0, 0), (1, None, 0, 40), (1, K.ECRASEMENT, 0, 80), (.75, None, 0, 120), (.5, None, 0, 160), (.25, None, 0, 200), (0, None, 0, 240), (1, 0, 28, 280), (1, 0, -28, 320)]\n'
     '        for n1, n2 in ((64, 0), (0, 1000)):\n'
     '            for e in ETATS:\n'
     '                M = K.etat(*e); W = np.concatenate([(t @ M[o["os"]][:3, :3].T + M[o["os"]][:3, 3]) for o, t in zip(P, T)] + [E]) * IN; d = drap.copy(); d[:deb[-1]][VU > 0] &= 251\n'
     '                open(tmp + ".tri", "wb").write(np.int32(len(W)).tobytes() + W.astype(np.float32).tobytes()); d.tofile(tmp + ".drap"); open(tmp + ".pts", "wb").write(np.int32(1).tobytes() + np.full(3, 1e6, np.float32).tobytes())\n'
     '                r = subprocess.run([VUS, "vus", tmp + ".tri", tmp + ".drap", tmp + ".oct", str(n1), str(n2), os.environ.get("FILS", "6"), tmp + ".pts"], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr\n'
     '                q = np.fromfile(tmp + ".oct", np.uint8)[:deb[-1]]; VU[(VU == 0) & (q > 0)] = 3 if n2 else 1; print("   etat %-22s %d rayons : %d triangles encore jamais vus, %.0f s" % (e, n1 + n2, int(((VU == 0) & (drap[:deb[-1]] == 4)).sum()), time.time() - T0), flush=True)\n'
     '        for x in (".tri", ".drap", ".oct", ".pts"): os.remove(tmp + x)\n'
     '        np.savez_compressed(f, signature=sign, vu=VU)\n'
     '    R = []\n'
     '    for k, (o, q) in enumerate(zip(P, Q)):\n'
     '        g = np.zeros(N[k], bool); np.logical_or.at(g, q, VU[deb[k]:deb[k + 1]] > 0); g[:] = True if o.name.startswith(ENTIERES) else g; R.append((o, g))\n'
     '    return R\n'
     '\n\n'
     'def met_a_part(R):\n'
     '    """Coupe les faces cachees et les range par groupe mobile dans des objets CACHE_<groupe>, sans planche. Rend le nombre de triangles retires par piece."""\n'
     '    L = {}; bilan = []\n'
     '    for o, g in R:\n'
     '        if g.all(): continue\n'
     '        me = o.data; me.calc_loop_triangles(); n0 = len(me.loop_triangles); q = bpy.data.objects.new("CACHE_" + o.name, me.copy()); collection("TRAIN").objects.link(q); garde_faces(q.data, ~g); L.setdefault(o["os"], []).append(q)\n'
     '        if g.any(): coupe(o, g); me.calc_loop_triangles(); bilan.append((n0 - len(me.loop_triangles), n0, o.name))\n'
     '        else: bilan.append((n0, n0, o.name)); PIECES.remove(o); n = o.name; bpy.data.objects.remove(o)\n'
     '    for g, Q in L.items():\n'
     '        for o in bpy.data.objects: o.select_set(False)\n'
     '        for q in Q:\n'
     '            for l in [l.name for l in q.data.uv_layers if l.name != "UVMap"]: q.data.uv_layers.remove(q.data.uv_layers[l])\n'
     '            q.select_set(True)\n'
     '        bpy.context.view_layer.objects.active = Q[0]\n'
     '        if len(Q) > 1: bpy.ops.object.join()\n'
     '        q = Q[0]; q.name = q.data.name = "CACHE_" + g; q["os"] = g; q["atlas"] = "-"; q["groupe"] = "TRAIN"; q["densite"] = 1.0; q["libelle"] = "Faces que personne ne voit"\n'
     '    return bilan\n'
     '\n\n'
     'def matieres_apercu():\n'),
    ('    for lettre, nom, taille in ATLAS:\n        lots = [',
     '    if OPT.get("cachees", "1" if set(TOUS) <= set(MODULES) else "0") == "1":\n'
     '        B = met_a_part(cherche_cachees()); print("faces cachees retirees : %d triangles" % sum(b[0] for b in B)); print("   " + ", ".join("%s %d/%d" % (n, a, b) for a, b, n in sorted(B, reverse=True)[:40]))\n'
     '        bilan = {}\n'
     '        for o in PIECES: o.data.calc_loop_triangles(); bilan[o["os"]] = bilan.get(o["os"], 0) + len(o.data.loop_triangles)\n'
     '        print("triangles gardes", bilan, "total", sum(bilan.values()))\n'
     '    for lettre, nom, taille in ATLAS:\n        lots = ['),
])
edite("cuire_train.py", [
    ('JEUX = dict(T=("train", CU.TA)', '# CACHE_<groupe> : faces que personne ne voit, retirees des pieces par construire_train.py ; elles restent ici pour faire de l\'ombre, sans etre cuites\nJEUX = dict(T=("train", CU.TA)'),
])
edite("finaliser_train.py", [
    ('msfs.materiaux_train(TEX)\n', 'msfs.materiaux_train(TEX)\nfor o in [x for x in bpy.data.objects if x.name.startswith("CACHE_")]: bpy.data.objects.remove(o)          # faces que personne ne voit : elles n\'ont servi qu\'a la cuisson des ombres\n'),
])
