import os, re
f = "outils/cabine.py"; t = open("travail/avant_decoupe/cabine.py", encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
t = t[:t.index('"""')] + '''"""cabine.py : retire de l'avion les pieces du poste et de la cabine simples que le poste detaille remplace, aux cinq niveaux. La peau, les vitres, la porte pilote, son cadre et la cabine arriere ne changent pas.
L'avion est la 0.7.0 (un seul modele TBM960_FUSELAGE) ou la refonte (quatre modeles : l'interieur est dans TBM960_CABINE, les tours de vitres dans TBM960_FUSELAGE, la porte pilote et son cadre dans TBM960_PORTES) : voir lieux.py.

Ce qui part :
  CABINE_MESH        tout ce qui est devant la jonction (a > -152,4), et au plafond jusqu'a a = -168,4 (y > 27,6). Les nappes qui continuent vers l'arriere sont coupees net, avec un petit retour vers la peau : sans lui on verrait dehors par la marche entre l'ancienne paroi et la neuve.
                     Partent aussi en entier les morceaux de l'equipage qui depassent derriere la jonction : dossiers, harnais, masques. Fait matiere par matiere.
  tours de vitres    VITRE_PB_CADRE_INT, VITRE_PB_MONTANT_INT, VITRE_DROITE_CADRE_INT, VITRE_DROITE_AERATEUR : la coque a les siens
  CABINE_PLAFONNIERS les quatre lampes de devant ; les deux du fond restent, et le noeud reste (cite par les feux).
  inscriptions       (matiere TBM960_ETIQUETTES) tournees vers l'interieur, devant la jonction : ancienne planche, console, plafond. Celles de la peau restent toutes.
Ce qui reste devant la jonction :
  VITRE_PB_DEGIVRAGE bornes et barres du degivrage, collees au pare-brise ; vraies sur F-HAHF, personne ne les refait
  PP_HABILLAGE_CLAIR, PP_HABILLAGE_GRIS   joues du cadre de la porte pilote : la coque s'arrete dessous

PORTE = "fuselage" (depuis le 25/12) : porte pilote et cadre de l'avion, identiques au bit pres. PORTE = "poste" : ancien essai, garniture POR_013 du poste ; la garniture de l'avion, son bouton, son levier et ses anneaux partent, l'encadrement passe derriere.

python cabine.py [q]     fait les modeles dans <travail>/cabine et imprime le bilan, sans toucher a la copie ; q : ce niveau seulement."""
''' + t[t.index('import json, os, shutil, sys'):]
r('ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\\\", "/"); MOI = os.path.dirname(ICI); sys.path[:0] = [ICI, MOI + "/../socle"]', 'ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\\\", "/"); MOI = os.path.dirname(ICI); sys.path[:0] = [ICI, MOI + "/../socle"]\nimport lieux as LX')
r('SRC = MO.MODELES + "../"; FAIT = MOI + "/travail/cabine"', 'SRC = LX.AVION + "/"; FAIT = LX.TRAVAIL + "/cabine"\nPORTE = "fuselage"')
r('MODELE = "TBM960_FUSELAGE"\n', '''FILMS = ("ETIQUETTES", "BANDES", "COUTURES")                    # decalcomanies : coupees sans retour vers la peau
TOURS = ("VITRE_PB_CADRE_INT", "VITRE_PB_MONTANT_INT", "VITRE_DROITE_CADRE_INT", "VITRE_DROITE_AERATEUR")
COLLES, CADRE = ("VITRE_PB_DEGIVRAGE",), ("PP_HABILLAGE_CLAIR", "PP_HABILLAGE_GRIS")
CONCERNES = tuple(m for m in LX.MODELES if m != "TBM960_EMPENNAGE")
garde_devant = lambda: COLLES + (CADRE if PORTE == "fuselage" else ())
interieure = lambda m: m.startswith("TBM960_CABINE")
''')
a, b = t.index("def noms():"), t.index("def coupe(X, T, k, v):")
t = t[:a] + '''_S = []


def semis():
    """points semes tous les quarts de pouce sur les pieces fixes de l'interieur (inventaire de la zone coque) et nom de la piece de chacun"""
    if not _S:
        from scipy.spatial import cKDTree
        d = MOI + "/../zones/coque/travail/"; I = json.load(open(d + "ext_info.json", encoding="utf-8")); Z = np.load(d + "ext_mesh.npz"); P, N = [], []; g = np.random.default_rng(1)
        for n, x in I.items():
            if x["mat"] != ["TBM960_CABINE"] or x["parent"]: continue
            V = Z[n + "|v"].astype(float)[Z[n + "|t"]]; a = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2; k = np.repeat(np.arange(len(V)), (a / .0625).astype(int)); s, u = np.sqrt(g.random(len(k)))[:, None], g.random(len(k))[:, None]; q = np.vstack([V.mean(1), (1 - s) * V[k, 0] + s * (1 - u) * V[k, 1] + s * u * V[k, 2]]); P.append(q); N += [n] * len(q)
        _S.extend([cKDTree(np.vstack(P)), np.array(N)])
    return _S


def pieces(X, T):
    """nom d'origine de chaque triangle : piece la plus proche, puis vote par morceau d'un seul tenant, pese par la surface ; "(neuve)" si le morceau est a plus d'un demi-pouce de tout"""
    A, nm = semis(); V = X[T][:, :, :3]; e, i = A.query(V.mean(1)); n = nm[i].astype("U40"); a = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) + 1e-9; g = groupes(X[:, :3], T); u, k = np.unique(n, return_inverse=True); W = np.zeros((g.max() + 1, len(u))); np.add.at(W, (g, k), a); m = W.max(1) / W.sum(1); r = np.where(m[g] > .7, u[W.argmax(1)][g], n); d = np.zeros(g.max() + 1); np.add.at(d, g, a * e); return np.where((d / W.sum(1))[g] > .5, "(neuve)", r)


''' + t[b:]
# --- cabine() : par primitive
a, b = t.index("def cabine(d, t, bilan, q, N):"), t.index("def dedans(X, T):")
c = t[a:b]
def rc(x, y):
    global c
    assert c.count(x) == 1, (c.count(x), x[:80]); c = c.replace(x, y)
rc('def cabine(d, t, bilan, q, N):\n    """CABINE_MESH : region coupee, morceaux de l\'equipage retires"""\n    n = next(n for n in d.j["nodes"] if n["name"] == "CABINE_MESH"); P = d.j["meshes"][n["mesh"]]["primitives"]; assert len(P) == 1; p = P[0]; X, T, K = prend(d, p, t["CABINE_MESH"]); avant = len(T); g = groupes',
   'def cabine(d, t, bilan, dp, tp, p, film):\n    """une matiere de CABINE_MESH : region coupee, morceaux de l\'equipage retires. dp, tp : le modele qui porte la peau. Rend (avant, apres, retours) ; 0 apres : la primitive n\'a plus rien, elle est laissee telle quelle et l\'appelant la retire."""\n    X, T, K = prend(d, p, t["CABINE_MESH"]); avant = len(T); X0, T0 = X, T; nom = pieces(X, T); z = np.isin(nom, garde_devant()); TG, T, nom = T[z], T[~z], nom[~z]\n    if not len(T): return avant, avant, 0\n    g = groupes')
i, k = c.index("    if N is not None:"), c.index("    rail = ("); c = c[:i] + '    if bilan is not None: r = ote | region; [bilan.append((x, int((r & (nom == x)).sum()), int((~r & (nom == x)).sum()))) for x in np.unique(nom)]; bilan += [(x, 0, int(n_)) for x, n_ in zip(*np.unique(pieces(X, TG), return_counts=True))] if len(TG) else []\n' + c[k:]
rc("s1, s2 = peau(d, t, A1), peau(d, t, A2)", "s1, s2 = peau(dp, tp, A1), peau(dp, tp, A2)")
rc("X, r1 = retour(X, e1, s1)", "e1, e2 = (e1[:0], e2[:0]) if film else (e1, e2); X, r1 = retour(X, e1, s1)")
rc('T = np.vstack([T, r1, r2] + ([TR] if len(TR) else [])); remet(d, p, t["CABINE_MESH"], X, T, K); return avant, len(T), len(r1) + len(r2)',
   'T = np.vstack([T, r1, r2, TG] + ([TR] if len(TR) else []))\n    assert np.array_equal(arriere(X0, T0), arriere(X, T)), "la cabine arriere a bouge"; c = X[T][:, :, :3].mean(1); reste = int(((c[:, 2] > A1 + LEVRE) | (c[:, 2] > A2 + LEVRE) & (c[:, 1] > Y1)).sum()) - len(TG); assert reste == 0, "%d triangles restent devant la jonction" % reste\n    if len(T): remet(d, p, t["CABINE_MESH"], X, T, K)\n    return avant, len(T), len(r1) + len(r2)')
t = t[:a] + '''def arriere(X, T):
    """triangles entierement derriere les deux jonctions, dans un ordre fixe, au millieme de pouce"""
    V = np.round(X[T][:, :, :3].reshape(-1, 9) / .001); V = V[(V[:, 2::3] < (A2 - .05) / .001).all(1)]; return V[np.lexsort(V.T)]


def mesure(d, p):
    """les deux triangles d'un demi-millimetre qui donnent sa taille au dernier niveau (plein_format.py) : a ne jamais retirer"""
    P = np.asarray(d.D[p["attributes"]["POSITION"]], float); I = np.asarray(d.D[p["indices"]]).reshape(-1, 3).astype(int); return len(I) <= 4 and np.ptp(P[I], axis=1).max() < .002


def elague(d):
    """matieres et images que plus aucune piece ne cite"""
    j = d.j; us = sorted({p["material"] for m in j["meshes"] for p in m["primitives"]}); partis = [m["name"] for i, m in enumerate(j["materials"]) if i not in us]
    if not partis: return []
    nv = {a: b for b, a in enumerate(us)}; j["materials"] = [j["materials"][i] for i in us]
    for m in j["meshes"]:
        for p in m["primitives"]: p["material"] = nv[p["material"]]
    L = []
    def va(x):
        if isinstance(x, dict): L.append(x) if isinstance(x.get("index"), int) else None; [va(v) for v in x.values()]
        elif isinstance(x, list): [va(v) for v in x]
    va(j["materials"]); us = sorted({x["index"] for x in L}); nv = {a: b for b, a in enumerate(us)}; j["textures"] = [j["textures"][i] for i in us]
    for x in L: x["index"] = nv[x["index"]]
    S = [s for x in j["textures"] for s in [x, *x.get("extensions", {}).values()] if "source" in s]; us = sorted({s["source"] for s in S}); nv = {a: b for b, a in enumerate(us)}; j["images"] = [j["images"][i] for i in us]
    for s in S: s["source"] = nv[s["source"]]
    return partis


''' + c + t[b:]
# --- un niveau, un modele
a, b = t.index("def tout(q, dossier, sortie, N=None):"), t.index("def verifie(q, a, b):")
t = t[:a] + '''def tout(q, dossier, sortie, compte=False):
    """Un niveau de chaque modele concerne : lit <dossier>, ecrit dans <sortie>. Rend le bilan ; les modeles sans changement ne sont pas ecrits."""
    os.makedirs(sortie, exist_ok=True); D_ = {m: gltf_ecrit.Doc("%s/%s_LOD%d.gltf" % (dossier, m, q)) for m in CONCERNES if os.path.exists("%s/%s_LOD%d.gltf" % (dossier, m, q))}; R, bilan, change = {}, [], {}; f = "TBM960_FUSELAGE"
    if f not in D_: D_[f] = gltf_ecrit.Doc("%smodel/%s_LOD%d.gltf" % (SRC, f, q)); D_[f].lu = True
    dp = D_[f]; tp = MO.positions(dp); poids = lambda d: sum(tri(d, p) for n in d.j["nodes"] if "mesh" in n for p in d.j["meshes"][n["mesh"]]["primitives"]); n0 = sum(poids(d) for d in D_.values())
    for modele, d in D_.items():
        if hasattr(d, "lu"): continue
        j = d.j; t = MO.positions(d); M = [m["name"] for m in j["materials"]]; mes = {n["name"]: j["meshes"][n["mesh"]] for n in j["nodes"] if "mesh" in n}; us = {}; fait = len(R)
        for m in j["meshes"]:
            for p in m["primitives"]:
                for a in {*p["attributes"].values(), p["indices"]}: us[a] = us.get(a, 0) + 1
        def seul(p): assert all(us[a] == 1 for a in p["attributes"].values()), "tableau partage"; return p
        def note(k, *v): R[k + (" | " + modele if LX.COUPE else "")] = tuple(int(x) for x in v)
        if "CABINE_MESH" in mes:
            L = []
            for p in mes["CABINE_MESH"]["primitives"]:
                m = M[p["material"]]
                if mesure(d, p): L.append(p); continue
                if m.endswith("ETIQUETTES"):
                    X, T, K = prend(d, p, t["CABINE_MESH"]); g = dedans(X, T); n = int((~g).sum()); note("CABINE_MESH " + m, len(T), n, 0)
                    if g.any() and n: remet(d, seul(p), t["CABINE_MESH"], X, T[~g], K)
                else: r = cabine(d, t, bilan if compte else None, dp, tp, seul(p), any(m.endswith(x) for x in FILMS)); n = r[1]; note("CABINE_MESH " + m, *r)
                if n: L.append(p)
            vifs = [p["material"] for p in L if not mesure(d, p)]
            for p in L:
                if mesure(d, p) and vifs and p["material"] not in vifs: p["material"] = vifs[0]
            assert L; mes["CABINE_MESH"]["primitives"] = L
        if "CABINE_PLAFONNIERS" in mes:
            p = seul(mes["CABINE_PLAFONNIERS"]["primitives"][0]); X, T, K = prend(d, p, t["CABINE_PLAFONNIERS"]); a = X[T][:, :, 2].mean(1); g = a < A2
            if g.any() and not g.all(): note("CABINE_PLAFONNIERS", len(T), g.sum(), 0); remet(d, p, t["CABINE_PLAFONNIERS"], X, T[g], K)
        if modele == f:
            for p in list(mes["FUSELAGE_MESH"]["primitives"]):
                m = M[p["material"]]
                if interieure(m) and not mesure(d, p):       # refonte : tours de vitres et degivrage sont ranges ici
                    X, T, K = prend(d, p, t["FUSELAGE_MESH"]); nom = pieces(X, T); g = np.isin(nom, TOURS)
                    if compte: bilan += [(x, int((g & (nom == x)).sum()), int((~g & (nom == x)).sum())) for x in np.unique(nom)]
                    if g.any(): note("FUSELAGE_MESH " + m + " (tours de vitres)", len(T), (~g).sum(), 0); assert not g.all(); remet(d, seul(p), t["FUSELAGE_MESH"], X, T[~g], K)
        ou = ("FUSELAGE_MESH", "PORTE_PILOTE_MESH") if PORTE == "poste" else ("FUSELAGE_MESH",)
        for n in ou:                                           # inscriptions de l'ancien poste
            for p in mes.get(n, {"primitives": []})["primitives"]:
                if M[p["material"]] != "TBM960_ETIQUETTES": continue
                X, T, K = prend(d, p, t[n]); g = dedans(X, T)
                if g.any(): seul(p); assert not g.all(), n; note(n + " (inscriptions)", len(T), (~g).sum(), 0); remet(d, p, t[n], X, T[~g], K)
        if PORTE == "poste":
            assert not LX.COUPE, "PORTE = poste : seulement sur la 0.7.0"; n = "PORTE_PILOTE_MESH"
            if n in mes:
                P = mes[n]["primitives"]; c = [p for p in P if M[p["material"]] == "TBM960_CABINE"]
                if c and len(c) < len(P): note(n, sum(tri(d, p) for p in c), 0, 0); mes[n]["primitives"] = [p for p in P if p not in c]
            for n in ("PORTE_PILOTE_MESH", "FUSELAGE_MESH"):
                for p in mes.get(n, {"primitives": []})["primitives"]:
                    if M[p["material"]] != "TBM960_OUVRANTS": continue
                    X, T, K = prend(d, p, t[n]); V = X[T][:, :, :3]; g = np.zeros(len(T), bool)
                    for a, b in ANNEAUX: g |= ((V > np.array(a)) & (V < np.array(b))).all((1, 2))
                    if g.any() and not g.all(): seul(p); note(n + " (anneaux)", g.sum(), 0, 0); remet(d, p, t[n], X, T[~g], K)
                    if q <= 1: note(n + " (encadrement de la porte : triangles retires, sommets pousses, course en mm)", *derriere(d, seul(p), t[n], q))
            vides = [n for n in ("PP_BOUTON_MESH", "PP_LEVIER_INT_MESH") if n in mes]
            for n in vides: note(n, sum(tri(d, p) for p in mes[n]["primitives"]), 0, 0)
            if vides: d.retire_noeuds(vides)
        b = "%s/%s_LOD%d.gltf" % (sortie, modele, q)
        if len(R) > fait: d.purge(); change[modele] = elague(d); d.ecrit(b)
        else: [os.remove(x) for x in (b, b[:-5] + ".bin") if os.path.exists(x)]
    return dict(niveau=q, avant=n0, apres=sum(poids(d) for d in D_.values()), noeuds={k: list(v) for k, v in R.items()}, pieces=bilan, modeles=change)


''' + t[b:]
a, b = t.index("def verifie(q, a, b):"), t.index("def applique(")
t = t[:a] + '''def verifie(q, a, b, modele):
    """Tout ce qui ne devait pas changer dans un modele : identique au bit pres. Rend la liste des ecarts non voulus."""
    import hashlib
    def lire(f):
        d = gltf_ecrit.Doc("%s/%s_LOD%d.gltf" % (f, modele, q)); j = d.j; M = [m["name"] for m in j["materials"]]; R = {}
        def nomme(x):                                          # numero d'image -> nom de fichier : les numeros changent quand une matiere part
            if isinstance(x, dict): return {k: (json.dumps([(s if "source" not in s else j["images"][s["source"]]["uri"]) for s in [j["textures"][v], *j["textures"][v].get("extensions", {}).values()] if "source" in s]) if k == "index" else nomme(v)) for k, v in x.items()}
            return [nomme(v) for v in x] if isinstance(x, list) else x
        for n in j["nodes"]:
            R[n["name"]] = json.dumps({k: v for k, v in n.items() if k not in ("mesh", "children")}, sort_keys=True) + str(sorted(j["nodes"][c]["name"] for c in n.get("children", [])))
            if "mesh" in n:
                for p in j["meshes"][n["mesh"]]["primitives"]: R[n["name"] + " | " + M[p["material"]]] = hashlib.md5(b"".join(d.D[p["attributes"][k]].tobytes() for k in sorted(p["attributes"])) + d.D[p["indices"]].astype(np.uint32).tobytes()).hexdigest()
        for x in j.get("animations", []):
            for c in x["channels"]: s = x["samplers"][c["sampler"]]; R["%s > %s %s" % (x["name"], j["nodes"][c["target"]["node"]]["name"], c["target"]["path"])] = hashlib.md5(d.D[s["input"]].tobytes() + d.D[s["output"]].tobytes()).hexdigest()
        for m in j["materials"]: R["matiere " + m["name"]] = json.dumps(nomme(m), sort_keys=True)
        return R
    x, y = lire(a), lire(b); permis = {"CABINE_PLAFONNIERS | TBM960_LAMPE_CABINE", "FUSELAGE_MESH | TBM960_ETIQUETTES"}
    if PORTE == "poste": permis |= {"PORTE_PILOTE_MESH | TBM960_CABINE", "PORTE_PILOTE_MESH | TBM960_OUVRANTS", "FUSELAGE_MESH | TBM960_OUVRANTS", "PORTE_PILOTE_MESH | TBM960_ETIQUETTES", "PP_BOUTON_MESH", "PP_LEVIER_INT_MESH", "PP_BOUTON_MESH | TBM960_CABINE", "PP_LEVIER_INT_MESH | TBM960_CABINE", "PP_BOUTON", "PP_LEVIER_INT"}
    return [k for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k) and k not in permis and not k.startswith("CABINE_MESH | ") and not k.startswith("FUSELAGE_MESH | TBM960_CABINE") and not (k.startswith("matiere ") and k not in y)]


def fais(niveaux=range(5)):
    """Les cinq niveaux, sans et avec volumes de collision, dans <travail>/cabine."""
    B = []
    for q in niveaux:
        for s in ("model", "model_jeu"):
            if not os.path.isdir(SRC + s): continue
            b = tout(q, SRC + s, FAIT + "/" + s, q == 0 and s == "model"); e = [(m, x) for m in b["modeles"] for x in verifie(q, SRC + s, FAIT + "/" + s, m)]; assert not e, (q, s, e[:5])
            if s == "model": B.append(b)
    os.makedirs(FAIT, exist_ok=True); open(FAIT + "/bilan.json.neuf", "w", encoding="utf-8", newline="\\n").write(json.dumps(B, ensure_ascii=False, indent=1)); os.replace(FAIT + "/bilan.json.neuf", FAIT + "/bilan.json"); return B


def applique(DST, pose, dit, alerte):
    B = fais(); obj = "paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/%s/model/"; touches = sorted({m for b in B for m in b["modeles"]})
    for b in B:
        for m in b["modeles"]:
            for x in ("gltf", "bin"):
                f = "%s_LOD%d.%s" % (m, b["niveau"], x); jeu = "model_jeu" if os.path.exists("%s/model_jeu/%s" % (FAIT, f)) else "model"
                for s, r in (("model", "model/" + f), ("model_jeu", "model_jeu/" + f), (jeu, obj % LX.DOSSIER[m] + f)):
                    if not os.path.exists("%s/%s/%s" % (FAIT, s, f)): continue
                    p = pose(r); shutil.copyfile("%s/%s/%s" % (FAIT, s, f), p + ".neuf"); os.replace(p + ".neuf", p)
    sys.path.insert(0, LX.SRC_AVION); import modeles_jeu
    if LX.COUPE:                                               # moins de sommets : les seuils d'affichage de la refonte redescendent d'autant
        import seuils
        for m in touches:
            R = seuils.ecrit(DST + "/model", m); L = {f: s for f, _, _, s in R}
            for r in ("model_jeu/%s.xml" % m, obj % LX.DOSSIER[m] + m + ".xml"):
                if not os.path.exists(DST + "/" + r): continue
                p = pose(r); assert os.stat(p).st_nlink == 1, p; x = y = open(p, encoding="utf-8").read()
                import re
                for f, s in L.items(): y = re.sub(r'minSize="[\\d.]+" ModelFile="%s"' % re.escape(f), 'minSize="%g" ModelFile="%s"' % (s, f), y)
                if y != x: open(p + ".neuf", "w", encoding="utf-8", newline="\\n").write(y); os.replace(p + ".neuf", p)
            dit("seuils d'affichage de %s : %s" % (m, ", ".join("%g %%" % s for _, _, _, s in R)))
    b = pose("model_jeu/empreinte.txt"); open(b + ".neuf", "w").write(modeles_jeu.empreinte(DST)); os.replace(b + ".neuf", b)
    dit("cabine simple : pieces du poste retirees de %s, triangles par niveau : " % ", ".join(touches) + ", ".join("%d -> %d" % (b["avant"], b["apres"]) for b in B) + " ; peau, vitres, porte pilote et cabine arriere identiques" if PORTE == "fuselage" else "cabine simple : pieces du poste et garniture de la porte pilote retirees")
    p = sorted({x for b in B for L in b["modeles"].values() for x in L})
    if p: dit("matieres que plus aucune piece ne cite, retirees des modeles : " + ", ".join(p))


if __name__ == "__main__":
    for b in fais([int(x) for x in sys.argv[1:]] or range(5)):
        print("niveau %d : %d -> %d triangles ; %s" % (b["niveau"], b["avant"], b["apres"], b["modeles"]))
        for k, v in b["noeuds"].items(): print("   %-60s %6d -> %6d (retours %d)" % (k, *v))
        for x in b["pieces"]: print("      %-34s retires %6d   gardes %6d" % tuple(x))
'''
compile(t, f, "exec"); open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f); print("ecrit", len(t))
