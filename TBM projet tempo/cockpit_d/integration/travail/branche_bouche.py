import os
def ed(f, L):
    t = open(f, encoding="utf-8").read()
    for a, b in L: assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, b)
    compile(t, f, "exec"); open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f); print("ok", f)
ed("outils/porte.py", [
 ('PARTENT = ("POR_010", "POR_011", "POR_012", "POR_013", "GAU_034", "DIV_001", "GRAVURES_POR_013")\n', '''PARTENT = ("POR_010", "POR_011", "POR_012", "POR_013", "GAU_034", "DIV_001", "GRAVURES_POR_013")
BAGUE_C, BAGUE_N, BAGUE_R = np.array((22.16, 5.59, -119.22)), np.array((-.4530, .1010, -.8860)), .788      # bague de la bouche d'air de l'avion (PP_BOUCHE_AIR), pouces H : centre, axe vers le pilote, rayon du trou


def buse(X, T):
    """triangles de la buse figee de la bouche d'air de l'accoudoir (PP_BOUCHE_AIR sans sa bague) : morceaux entiers qui tiennent dans le trou de la bague"""
    n = BAGUE_N / np.linalg.norm(BAGUE_N); C = X[T][:, :, :3] - BAGUE_C; h = C @ n; r = np.linalg.norm(C - h[..., None] * n, axis=-1); pres = (r.max(1) < 1.3) & (np.abs(h).max(1) < .8); s = np.zeros(len(T), bool)
    if not pres.any(): return s
    k = np.nonzero(pres)[0]; g = MO.groupes(X[:, :3], T[k])
    for v in np.unique(g):
        q = k[g == v]
        if r[q].max() < .75 and h[q].max() > .0: s[q] = True
    return s


def bouche_possible(jeu):
    """La bouche orientable GAU_034 peut remplacer la buse figee : livree par la coque avec son axe de porte, et buse reconnue dans la porte de l'avion."""
    d = gltf_ecrit.Doc(jeu + "/model/TBM960_COCKPIT_LOD0.gltf"); noms = {n["name"] for n in d.j["nodes"]}
    if not {"GAU_034", "GAU_034_CADRE", "POR_013"} <= noms or courbe(d, "POR_013") is None: return False
    e = gltf_ecrit.Doc(MO.MODELES + lieux.MODELES_PORTE + "_LOD0.gltf"); n = next(n for n in e.j["nodes"] if n["name"] == "PORTE_PILOTE_MESH"); t = MO.positions(e)["PORTE_PILOTE_MESH"]
    return any(buse(np.asarray(e.D[p["attributes"]["POSITION"]], float) / .0254 + t, np.asarray(e.D[p["indices"]]).reshape(-1, 3).astype(int)).any() for p in e.j["meshes"][n["mesh"]]["primitives"])


def assoit(jeu):
    """Assoit la boule de GAU_034 dans la bague de l'avion, tournee dans l'axe de cette bague. Rend le deplacement en mm et l'angle en degres. Un second passage ne change rien."""
    import json; n = BAGUE_N / np.linalg.norm(BAGUE_N); d = gltf_ecrit.Doc(jeu + "/model/TBM960_COCKPIT_LOD0.gltf"); N = {x["name"]: x for x in d.j["nodes"]}; p0 = MO.positions(d)["GAU_034"]
    X = np.vstack([np.asarray(d.D[p["attributes"]["POSITION"]], float) / .0254 for p in d.j["meshes"][N["GAU_034"]["mesh"]]["primitives"]]); r = np.linalg.norm(X, axis=1); rho = float(np.percentile(r, 60)); a = X.mean(0); a /= np.linalg.norm(a)
    but = BAGUE_C + n * (.05 - np.sqrt(max(rho ** 2 - BAGUE_R ** 2, 0))); v = np.cross(a, n); c = float(a @ n); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + K + K @ K / (1 + c); dep = (but - p0) * .0254
    if np.abs(dep).max() < 1e-4 and c > .9999: return 0., 0., rho
    for f in sorted(glob.glob(jeu + "/model/TBM960_COCKPIT_LOD*.gltf")):
        d = gltf_ecrit.Doc(f); j = d.j; N = {x["name"]: x for x in j["nodes"]}
        if "GAU_034" not in N: continue
        N["GAU_034_CADRE"]["translation"] = (np.array(N["GAU_034_CADRE"].get("translation", (0, 0, 0)), float) + dep).tolist()
        for p in j["meshes"][N["GAU_034"]["mesh"]]["primitives"]:
            for k in ("POSITION", "NORMAL", "TANGENT"):
                if k in p["attributes"]: i = p["attributes"][k]; x = np.array(d.D[i], np.float32); x[:, :3] = x[:, :3] @ R.T.astype(np.float32); d.remplace(i, x)
        for A in j.get("animations", []):
            for ch in A["channels"]:
                if j["nodes"][ch["target"]["node"]]["name"] not in ("GAU_034", "GAU_034_CADRE"): continue
                assert ch["target"]["path"] == "rotation"; s = A["samplers"][ch["sampler"]]; q = np.array(d.D[s["output"]], np.float32); q[:, :3] = q[:, :3] @ R.T.astype(np.float32); s["output"] = d.ajoute(q)
        d.purge(); d.ecrit(f)
    p = jeu + "/noeuds.json"; x = json.load(open(p, encoding="utf-8"))
    for k in ("GAU_034", "GAU_034_CADRE"):
        if k in x and "pivot_m" in x[k]: x[k]["pivot_m"] = (np.array(x[k]["pivot_m"]) + dep).tolist()
    open(p + ".neuf", "w", encoding="utf-8", newline="\\n").write(json.dumps(x, ensure_ascii=False, indent=1)); os.replace(p + ".neuf", p)
    return float(np.linalg.norm(dep) * 1000), float(np.degrees(np.arccos(min(c, 1)))), rho


def axe_seul(jeu):
    """POR_013 garde son mouvement mais perd sa forme : il ne sert plus qu'a porter la bouche d'air avec la porte."""
    for f in sorted(glob.glob(jeu + "/model/TBM960_COCKPIT_LOD*.gltf")):
        d = gltf_ecrit.Doc(f); n = next((n for n in d.j["nodes"] if n["name"] == "POR_013"), None)
        if n and "mesh" in n: del n["mesh"]; d.purge(); d.ecrit(f)
'''),
 ("def retire(jeu):", "def retire(jeu, garde=()):"),
 ('S = {i for i, n in enumerate(N) if n["name"].startswith(PARTENT)}; pile = list(S)', 'S = {i for i, n in enumerate(N) if n["name"].startswith(PARTENT) and n["name"] not in garde}; pile = list(S)'),
 ('for c in N[pile.pop()].get("children", []): S.add(c); pile.append(c)', 'for c in N[pile.pop()].get("children", []): assert N[c]["name"] not in garde; S.add(c); pile.append(c)'),
 ('parti |= {n for n in K if n.startswith(PARTENT)}', 'part = lambda n: n.startswith(PARTENT) and not any(n == g or n.startswith(g + "_") for g in garde); parti |= {n for n in K if part(n)}'),
 ('{k: v for k, v in x.items() if not k.startswith(PARTENT)} if isinstance(x, dict) else [v for v in x if not str(v.get("noeud", "")).startswith(PARTENT)]', '{k: v for k, v in x.items() if not part(k)} if isinstance(x, dict) else [v for v in x if not part(str(v.get("noeud", "")))]')])
ed("outils/cabine.py", [
 ('PORTE = "fuselage"\n', 'PORTE = "fuselage"\nBOUCHE = False      # True : la buse figee de la bouche d\'air de l\'accoudoir quitte la porte de l\'avion, GAU_034 du poste prend sa place dans la bague\n') if open("outils/cabine.py", encoding="utf-8").read().count('PORTE = "fuselage"\n') == 1 else ('\nTOURS = ', '\nBOUCHE = False      # True : la buse figee de la bouche d\'air quitte la porte, GAU_034 du poste prend sa place\nTOURS = '),
 ('        if PORTE == "poste":\n            assert not LX.COUPE', '''        if BOUCHE and "PORTE_PILOTE_MESH" in mes:
            import porte
            for p in mes["PORTE_PILOTE_MESH"]["primitives"]:
                X, T, K = prend(d, p, t["PORTE_PILOTE_MESH"]); g = porte.buse(X, T)
                if g.any(): assert not g.all() and g.sum() < 700, g.sum(); note("PORTE_PILOTE_MESH " + M[p["material"]] + " (buse de la bouche d'air)", len(T), (~g).sum(), 0); remet(d, seul(p), t["PORTE_PILOTE_MESH"], X, T[~g], K)
        if PORTE == "poste":
            assert not LX.COUPE'''),
 ('    return [k for k in sorted(set(x) | set(y))', '    if BOUCHE: permis |= {k for k in x if k.startswith("PORTE_PILOTE_MESH | TBM960_CABINE")}\n    return [k for k in sorted(set(x) | set(y))')])
ed("integre.py", [
 ('L = porte.retire(JEU) if PORTE_PILOTE == "fuselage" else []; suivie = porte.suit(JEU + "/model") if PORTE_PILOTE == "poste" else []', '''L = []; suivie = []; cabine.BOUCHE = False
    if PORTE_PILOTE == "fuselage":
        cabine.BOUCHE = porte.bouche_possible(JEU); L = porte.retire(JEU, ("POR_013", "GAU_034", "GAU_034_CADRE") if cabine.BOUCHE else ())
        if cabine.BOUCHE: porte.axe_seul(JEU); suivie = porte.suit(JEU + "/model"); dit("bouche d'air du pilote GAU_034 : posee dans la bague de l'avion (%.1f mm, %.0f degres), orientable, suit la porte ; buse figee retiree" % porte.assoit(JEU)[:2])
        else: dit("bouche d'air du pilote : celle de l'avion, figee (GAU_034 non livree, ou buse de l'avion non reconnue)")
    else: suivie = porte.suit(JEU + "/model")''')])
