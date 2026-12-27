

# ------------------------------------------------------------------ toutes les pieces en tableaux : metres, x a gauche, y en haut, z vers le nez
A3 = np.array(A_)[:3, :3] / IN; POSTE = json.load(open(os.path.join(ICI, "..", "poste_simple.json"), encoding="utf-8"))["pieces"]; MATS = []; TRANSPARENTES = "VLEIJU"      # traitees a part : vitres, lampes, etiquettes, immatriculation, films


def porte_par_le_poste(n, P, T):
    """triangles de la piece que le module TBM960_POSTE (poste de pilotage simple) porte deja : exportes ici aussi, ils seraient en double et ne suivraient pas les commandes. P en pouces."""
    d = POSTE.get(n)
    if not d or d.get("entier"): return np.full(len(T), bool(d))
    c = RD.morceaux(T); m = c.max() + 1; lo, hi = np.full((m, 3), 1e9), np.full((m, 3), -1e9); np.minimum.at(lo, np.repeat(c, 3), P[T.ravel()]); np.maximum.at(hi, np.repeat(c, 3), P[T.ravel()]); nb = np.bincount(c); pris = np.zeros(m, bool); manque = 0
    for a, b, k in d["morceaux"]:
        e = np.abs(lo - a).max(1) + np.abs(hi - b).max(1) + np.where(pris | (nb != k), 1e9, 0); j = int(e.argmin())
        if e[j] < .05: pris[j] = True
        else: manque += 1
    if manque: print("ATTENTION, %s : %d morceaux du poste simple introuvables, src/poste_simple.json est a refaire" % (n, manque))
    return pris[c]


def fiche(n):
    o = SRC[n]; g_ = o["os"]; et = g_ in AF.ETIRES; nd = AF.ETIRES[g_]["parent"] if et else AF.PORTEUR.get(g_); cle = AF.ETIRES[g_]["cle"] if et else AF.NOEUDS[nd]["cle"] if nd else None
    return dict(nom=n, atlas=o["atlas"], os=g_, noeud=nd, etire=g_ if et else None, part="PRISE" if n in PRISE else "CABLE_SOL" if n in CABLE_SOL else None, modele=DC.modele_de(n, o.get("module", ""), o["atlas"], cle, o.get("dedans"), JF.MODULES_CABINE))


def tableaux():
    L = [[] for _ in range(8)]; F_ = []; k = npol = pris = 0; champ = []
    for n in sorted(x for x in SRC if not x.startswith(RETIRE)):
        o = SRC[n]; me = o.data; t = tris(me); pol = lis(me.loop_triangles, "polygon_index", 1, np.int32); c = lis(me.loops, "vertex_index", 1, np.int32)[t]; nn = lis(me.corner_normals, "vector", 3) @ A3; w = ~porte_par_le_poste(n, co[n], c); pris += int((~w).sum())
        if not w.any(): continue
        rang = {id(m): i for i, m in enumerate(MATS)}; s = [m.material for m in o.material_slots]; [MATS.append(m) for m in s if not any(m is x for x in MATS)]; im = np.array([next(i for i, x in enumerate(MATS) if x is m) for m in s])[np.minimum(lis(me.polygons, "material_index", 1, np.int32), len(s) - 1)]
        for x, y in zip(L, (co[n].astype(float) * IN, c[w] + k, nn[t[w]].reshape(-1, 9), uvs(me)[t[w]].reshape(-1, 6), pol[w].astype(np.int64) + npol, np.full(int(w.sum()), len(F_)), E.VIS[n][pol[w]], im[pol[w]])): x.append(y)
        F_.append(fiche(n)); champ.append(o.get("normales") == "champ"); k += len(co[n]); npol += len(me.polygons)
    P, C, N, U, F, Q, V, M = [np.concatenate(x) for x in L]; ch = np.array(champ)[Q]; at = np.array([f["atlas"] for f in F_])[Q]; N, n = SO.adoucit(P, C, N, F, ~ch & ~np.isin(at, list(TRANSPARENTES)))
    g = LO.Geo(F_, P, C, N, U, Q, V); g.M = M; g.case = RD.ilots(C, U, Q); g.voile = np.array([f["part"] == "CABLE_SOL" for f in F_])[Q]; print("%d pieces, %d triangles, %d laisses au poste simple, %d petites aretes adoucies, %.0f s" % (len(F_), len(C), pris, n, time.time() - T0), flush=True); return g


g = tableaux(); ORD = ~np.isin(g.atlas, list(TRANSPARENTES)); PEINT = "AFBQ"; SEUIL_PX = 3
if not ESSAI:
    dedans, porte = places(); PR = LO.vus_de_pres(g, AF.etat, JF.PERCE, [dedans, np.vstack([porte, dedans]), porte, []], TMP, cache("pres_fuselage.npz"), dit=print); plus = (PR >= SEUIL_PX) & ~g.vu; g.vu |= plus; print("contre-epreuve de pres : %d faces dites cachees se voient, gardees (%.0f cm2)" % (plus.sum(), g.aire[plus].sum() * 1e4), flush=True)
SEMIS = 24 if ESSAI else None; LOIN = lambda q, ote: LO.vus_de_loin(g, AF.etat, JF.PERCE, TMP, q, ote, None if ESSAI else cache("loin_fuselage_%d.npz" % q), SEMIS)


def porteurs(q):
    """numero du porteur de chaque piece au niveau q : deux porteurs differents ne sont jamais soudes"""
    FU = fusion(q); return [(f["part"] if q < 3 and f["part"] else "CABLE_" + f["etire"] if f["etire"] and q < 2 else FU.get(f["noeud"], f["noeud"])) or "" for f in g.pieces]


def numeros(q): L = porteurs(q); s = sorted(set(L)); return np.array([s.index(x) for x in L])[g.Q]


PX, OTE = {}, {}; fini = lambda q: np.array([(f["etire"] is not None and q > 1) or (f["part"] is not None and q > 2) for f in g.pieces])[g.Q]      # cables qui s'allongent, prise de parc : absents de loin
PX[1] = LOIN(1, None); OTE[1] = LO.abandons(g, ORD, PX[1].sum(0), LO.reperes(g, PX[1].sum(0))[1], numeros(1), LO.MONTRE[1])
for q in (2, 3): v = PX[q - 1].sum(0); OTE[q] = OTE[q - 1] | fini(q) | LO.abandons(g, ORD & ~OTE[q - 1], v, LO.reperes(g, v)[1], numeros(q), LO.MONTRE[q]); PX[q] = LOIN(q, OTE[q])
for q in (1, 2, 3): OTE[q] = OTE[q] & ~g.voile
plus = (PX[1].sum(0) >= SEUIL_PX) & ~g.vu; g.vu |= plus; print("passes de loin : %d faces dites cachees se voient, gardees ; vues de loin %s sur %d, %.0f s" % (plus.sum(), [int((PX[q].sum(0) > 0).sum()) for q in (1, 2, 3)], g.vu.sum(), time.time() - T0), flush=True)


# ------------------------------------------------------------------ couches de triangles d'un modele : dict(P, N, U, T, M matiere, Q piece)
def couche(s):
    """triangles du masque s tels quels, un sommet par place, normale et image"""
    if not s.any(): return None
    T, i = SO.unique(g.C[s], g.N[s], g.U[s], g.M[s]); return dict(P=g.P[g.C[s].ravel()[i]].copy(), N=g.N[s].reshape(-1, 3)[i].copy(), U=g.U[s].reshape(-1, 2)[i].copy(), T=T, M=g.M[s], Q=g.Q[s])


def allegee(r): return dict(P=r["P"], N=r["N"], U=r["U"], T=r["T"], M=g.M[r["source"]], Q=g.Q[r["source"]])


def reduite(s, q, cible, **opt):
    """couche allegee a part : vitres, lampes, films"""
    i = np.nonzero(s)[0]
    if not len(i): return None
    X_, T_ = RD.soude(g.P, g.C[i], g.Q[i]); r = RD.allege(X_, T_, g.N[i], g.U[i], g.case[i], dossier=TMP, cible=int(cible), **opt); r["source"] = i[r["source"]]; return allegee(r)


_ARBRES = {}


def arbre(q, L=()):
    """tole de tous les modeles au niveau q, portes fermees : ce sur quoi les etiquettes et les films sont poses"""
    if q not in _ARBRES:
        if q == 0: s = ORD & g.vu; L = [dict(P=g.P, T=g.C[s])]
        k, P_, T_ = 0, [], []
        for c in L: P_.append(c["P"]); T_.append(c["T"] + k); k += len(c["P"])
        _ARBRES[q] = BVHTree.FromPolygons(np.concatenate(P_).tolist(), np.concatenate(T_).tolist())
    return _ARBRES[q]


def dessus(P, W, niveaux, portee=.015):
    """de combien (metres) la tole d'un de ces niveaux passe au-dessus de chaque point P, le long de W ; -portee : pas de tole en face"""
    R = np.full(len(P), -portee)
    for q in niveaux:
        t = arbre(q)
        for i, (p, w) in enumerate(zip(P, W)):
            w = Vector(w); a, n_, _, d = t.ray_cast(Vector(p) + w * portee, -w, 2 * portee)
            if a is not None and n_.dot(w) > .3: R[i] = max(R[i], portee - d)
    return R


def etiquettes(m, q):
    """etiquettes et bandes fines du modele m au niveau q : entieres, au-dessus de la tole allegee, celles qui se lisent encore. Par morceau : une plaque, une ligne de lettres."""
    s = np.isin(g.atlas, list(JF.FILMS)) & (g.modele == m) & g.vu
    if q > 2 or not s.any(): return None
    i = np.nonzero(s)[0]; X_, T_ = RD.soude(g.P, g.C[i], g.Q[i]); c = RD.morceaux(T_); n = c.max() + 1; Y = X_[T_]; lo, hi = np.full((n, 3), 1e9), np.full((n, 3), -1e9); np.minimum.at(lo, c, Y.min(1)); np.maximum.at(hi, c, Y.max(1)); taille = np.sort(hi - lo, axis=1)[:, 1]; nm = np.stack([np.bincount(c, g.aire[i] * g.normale[i, k], n) for k in range(3)], 1); nm /= np.maximum(np.linalg.norm(nm, axis=1), 1e-12)[:, None]
    garde = np.zeros(len(i), bool); D = np.zeros((n, 3)); v = PX[q].sum(0); o = np.nonzero(ORD & g.vu)[0]; monte = []
    for k in range(n):
        if taille[k] < (.008, .008, .035)[q]: continue
        j = c == k; ce = np.average(Y[j].mean(1), axis=0, weights=g.aire[i[j]]); a, _, t_, d = arbre(0).find_nearest(Vector(ce))
        if a is None or d > .02 or not v[o[t_]]: continue                       # la tole dessous ne se voit pas d'aussi loin
        p = np.concatenate([Y[j].reshape(-1, 3), Y[j].mean(1), Y[j][:, :2].mean(1)]); h = dessus(p, np.repeat(nm[k][None], len(p), 0), (q - 1, q)).max(); e = max(0.0, h + (0, .0003, .0010)[q])
        if e > .012: print("   etiquette laissee : la tole passe a %.0f mm au-dessus (%s)" % (e * 1000, g.pieces[g.Q[i[j][0]]]["nom"])); continue
        garde[j] = True; D[k] = nm[k] * e; monte.append(e)
    if not garde.any(): return None
    s = np.zeros(len(g.C), bool); s[i[garde]] = True; r = couche(s); dep = np.zeros((len(r["P"]), 3)); dep[r["T"]] = D[c[garde]][:, None]; r["P"] += dep; print("   etiquettes : %d triangles, %d morceaux, soulevees de %.1f mm au plus" % (garde.sum(), len(monte), 1000 * max(monte))); return r


def films(m, q):
    """immatriculation : film peint par le simulateur. Son image couvre exactement le carre 0-1, ou la part ecrite dans o["cadre"]. De loin, le film suit la tole allegee et s'en ecarte."""
    R = []
    for k, f in enumerate(g.pieces):
        if f["atlas"] not in "IJ" or f["modele"] != m or q > 3: continue
        s = g.Q == k; r = couche(s) if q < 2 else reduite(s, q, s.sum() * (0, 0, .4, .12)[q], ecart=(0, 0, .5, 3)[q], couture=0, image=.3); a = r["U"]; b = (a - a.min(0)) / (a.max(0) - a.min(0)); z = np.array(list(SRC[f["nom"]].get("cadre", (0, 0, 1, 1))), float); r["U"] = z[:2] + b * (z[2:] - z[:2])
        if q: p = np.concatenate([r["P"], r["P"][r["T"]].mean(1), r["P"][r["T"]][:, :2].mean(1), r["P"][r["T"]][:, 1:].mean(1)]); w = np.concatenate([r["N"], r["N"][r["T"]].mean(1), r["N"][r["T"]][:, :2].mean(1), r["N"][r["T"]][:, 1:].mean(1)]); w /= np.linalg.norm(w, axis=1, keepdims=True); e = max(0.0, dessus(p, w, (q - 1, q)).max() + (0, .0004, .0015, .005)[q]); r["P"] = r["P"] + r["N"] * e; print("   %s : %d triangles, souleve de %.1f mm" % (f["nom"], len(r["T"]), e * 1000))
        R.append(r)
    return R


VITRES = g.atlas == "V"; PART_V, PART_L = (1, .5, .35, .12, 0), (1, .5, .25, .10, .05)      # vitres et lampes : presentes a tous les niveaux, un feu doit s'allumer de loin [D]


def lampes(m, q, mini=12):
    R = []
    for k, f in enumerate(g.pieces):
        if f["atlas"] == "L" and f["modele"] == m: s = g.Q == k; R.append(couche(s) if not q else reduite(s, q, max(mini, s.sum() * PART_L[q]), couture=0, image=0, bord=1))
    return R


def texel_sombre(l, s):
    """image d'un point noir de la planche l, dans toutes les livrees, pris au milieu d'un triangle du masque s : les vitres opaques du dernier niveau. Rend uv et clarte (0 a 1), ou None."""
    i = np.nonzero(s & (g.atlas == l))[0]; u = g.U[i].reshape(-1, 3, 2).astype(float); e1, e2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; ok = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) * 512 * 256 > 3; u = u[ok].mean(1) % 1; clair = np.zeros(len(u)); vues_ = 0
    for d in sorted(os.listdir(PROJET)):
        f = os.path.join(PROJET, d, JF.JEUX[l]["mat"] + "_ALBD.png")
        if (d == "texture" or d.startswith("texture.")) and os.path.exists(f) and len(u): im = bpy.data.images.load(f, check_existing=False); im.scale(512, 512); a = np.empty(512 * 512 * 4, np.float32); im.pixels.foreach_get(a); clair = np.maximum(clair, a.reshape(512, 512, 4)[(u[:, 1] * 512).astype(int) % 512, (u[:, 0] * 512).astype(int) % 512, :3].max(1)); bpy.data.images.remove(im); vues_ += 1
    return (u[clair.argmin()], float(clair.min())) if vues_ else None


def dernier(m, budget):
    """silhouette, portes fermees : la tole, et les vitres en noir opaque, sur la meme image que la tole"""
    md = g.modele == m; axe = np.array([0, 6.0 * IN, 0]); c = g.X.mean(1) - axe; c[:, 2] = 0; v = VITRES & md & ((g.normale * c).sum(1) > 0) & (g.aire > 1e-7); t = ORD & md & ~g.voile; r = LO.dernier(g, t | v, PX[3][0], np.zeros(len(g.C), int), budget, TMP, v); r = dict(r); s = r["source"]; o = dict(P=r["P"], N=r["N"], U=r["U"].copy(), T=r["T"], M=g.M[s].copy(), Q=g.Q[s]); w = VITRES[s]
    if w.any():
        l = max("AFBQDCGPTS", key=lambda x: g.aire[s[~w]][g.atlas[s[~w]] == x].sum()); n = texel_sombre(l, md & g.vu)
        if n and n[1] < .3: o["U"][np.unique(o["T"][w])] = n[0]; o["M"][w] = np.bincount(g.M[s[~w]][g.atlas[s[~w]] == l]).argmax(); print("   vitres du dernier niveau : point noir de la planche %s, clarte %.2f" % (l, n[1]))
        else: print("   vitres du dernier niveau : aucun point noir, matiere de vitre gardee", n)
    return o


def niveau(m, q):
    """couches du modele m au niveau q"""
    md = g.modele == m; n0 = int((md & g.vu).sum())
    if q == 0: return [couche(md & g.vu & ~np.isin(g.atlas, list("IJ")))] + films(m, 0)
    L = lampes(m, q, 4 if q == 4 else 12); compte = lambda L: (sum(len(c["T"]) for c in L if c), sum(len(c["P"]) for c in L if c)); plafond = DC.PLAFOND_PROPRE.get((m, q), DC.PLAFOND[q])
    if q == 4: return [dernier(m, plafond - 8 - compte(L)[1])] + L
    v = VITRES & md & g.vu
    if v.any(): L.append(reduite(v, q, v.sum() * PART_V[q], couture=0, image=.02, bord=10))
    px = PX[q].sum(0); dens = LO.reperes(g, px); t, s = compte(L); prevu = sum(int(((g.atlas == a) & md).sum()) for a in JF.FILMS) if q < 2 else 0; cible = DC.PART[q] * n0 - t - min(prevu, .02 * n0)
    while True:
        r = LO.niveau(g, ORD & md, px, dens, numeros(q), q, cible, PEINT, TMP, OTE[q], g.voile); a = len(r["P"]) + s + 2 * min(prevu, .02 * n0)
        if a <= plafond: break
        cible *= .97 * plafond / a
    print("   %s niveau %d : %s" % (m, q, r["texte"])); return [allegee(r)] + L


# ------------------------------------------------------------------ maillages Blender, un sommet par sommet du jeu
def pose(nom, coll, parent, L):
    """un maillage enfant de parent, sans transformation propre. L : couches (deja limitees aux triangles voulus)"""
    k, A = 0, [[] for _ in range(5)]
    for c in L:
        T = c["T"]; X_ = c["P"][T]; ok = np.linalg.norm(np.cross(X_[:, 1] - X_[:, 0], X_[:, 2] - X_[:, 0]), axis=1) > 1e-12; T = T[ok]
        if not len(T): continue
        v, j = np.unique(T, return_inverse=True)
        for x, y in zip(A, (c["P"][v], c["N"][v], c["U"][v], j.reshape(-1, 3) + k, c["M"][ok])): x.append(y)
        k += len(v)
    if not k: return None
    P, N, U, T, M = [np.concatenate(x) for x in A]; W = np.array(E.REPOS[parent.name].inverted()); B = (P @ A3.T) @ W[:3, :3].T + W[:3, 3]; R = (N @ A3.T) @ W[:3, :3].T; R /= np.maximum(np.linalg.norm(R, axis=1), 1e-12)[:, None]; me = bpy.data.meshes.new(nom + E.SUF); n = len(T)
    me.vertices.add(len(B)); me.vertices.foreach_set("co", B.astype(np.float32).ravel()); me.loops.add(3 * n); me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, 3 * n, 3, dtype=np.int32)); m_, j = np.unique(M, return_inverse=True)
    for x in m_: me.materials.append(MATS[x])
    me.polygons.foreach_set("material_index", j.reshape(-1).astype(np.int32)); me.update(calc_edges=True); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", U[T.ravel()].astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices(R.tolist()); msfs.couleur_blanche(me)
    o = bpy.data.objects.new(nom + E.SUF, me); coll.objects.link(o); o.parent = parent; o.matrix_parent_inverse = Matrix(); E.IDS[o.name] = nom; E.REPOS_LOCAL[E.SUF, nom] = Matrix(); E.bilan[-1][nom] = n; return o


def destinations(q):
    """(maillage, noeud qui le porte) de chaque piece au niveau q"""
    FU = fusion(q); R = []
    for f in g.pieces:
        m, x, n = f["modele"], f["nom"], f["noeud"]; n = FU.get(n, n); base = n or m[7:]; fixe = (n + "_MESH") if n else DC.FIXES[m]; a = f["atlas"]
        if q == 4: R.append((x if a == "L" else DC.FIXES[m], None)); continue
        if f["etire"]: R.append(("CABLE_%s_MESH" % f["etire"], "CABLE_" + f["etire"]))
        elif f["part"]: R.append(("PRISE_DE_PARC_MESH", None) if f["part"] == "PRISE" else ("GPU_CABLE_MESH", "GPU_CABLE"))
        elif a == "V": R.append(((x if x != base else x + "_MESH") if q < 2 else base + "_VITRES", n))
        else: R.append((x if a in "LIJ" else fixe, n))
    return R


def cable(g_, coll, V, FU):
    """squelette a deux os d'un cable qui s'allonge ; rend l'objet et la mesure de la part de chaque os"""
    d = AF.ETIRES[g_]; P = np.vstack([co[n] for n in GR[g_]]); u = AF.axe_etire(g_); c = P.mean(0); s = (P - c) @ u; pA, pB = c + s.min() * u, c + s.max() * u; long_ = float(s.max() - s.min()); pere = d["parent"]
    while pere is not None and FU[pere] != pere: pere = AF.NOEUDS[pere]["parent"]
    nom = "CABLE_" + g_; arm = bpy.data.armatures.new(nom + E.SUF); rig = bpy.data.objects.new(nom + E.SUF, arm); coll.objects.link(rig); bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
    for k, p in (("A", pA), ("B", pB)): b = arm.edit_bones.new("%s_%s" % (g_, k)); b.head = OB(p); b.tail = OB(p + 1.0 * u)
    bpy.ops.object.mode_set(mode="OBJECT"); rig.parent = V[pere]; rig.matrix_parent_inverse = Matrix(); W = TR(ORI(pere)).inverted(); rig.location = W.translation; E.IDS[rig.name] = nom; E.REPOS[rig.name] = Matrix(); E.REPOS_LOCAL[E.SUF, nom] = W
    act = AF.ANIMS[d["cle"]][0]; a = E.ACT.get(act) or bpy.data.actions.new(act + "_X"); E.ACT[act] = a; rig.animation_data_create(); rig.animation_data.action = a
    for i, v in cles(d["cle"]):
        for k, B in zip("AB", AF.bouts(g_, v, pA, pB)):
            pb = rig.pose.bones["%s_%s" % (g_, k)]; pb.rotation_mode = "QUATERNION"; Rm = pb.bone.matrix_local; M = Rm.inverted() @ vers_blender(B) @ Rm; pb.location, pb.rotation_quaternion = M.translation, M.to_quaternion(); pb.keyframe_insert("location", frame=i); pb.keyframe_insert("rotation_quaternion", frame=i)
    return rig, lambda x: np.clip((x @ np.array(A_)[:3, :3] / IN ** 2 - pA) @ u / long_, 0, 1)


def modele_du_feu(F0):
    pc = F0.get("piece"); return next((f["modele"] for f in g.pieces if f["nom"] == pc), None) or DC.modele_de(pc or "", F0.get("module", ""), "L", None, None, JF.MODULES_CABINE)


for F0 in FEUX: F0["modele"] = modele_du_feu(F0)
NIVEAUX = {}
for q in range(5):
    FU = fusion(q); DEST = destinations(q); COUCHES = {m: niveau(m, q) for m in DC.MODELES}
    if q in (1, 2, 3): arbre(q, [COUCHES[m][0] for m in DC.MODELES]); [COUCHES[m].extend([etiquettes(m, q)] + films(m, q)) for m in DC.MODELES]
    for m in DC.MODELES:
        coll, R = E.modele(m, q); V = {None: R}; RIG = {}; L = [c for c in COUCHES[m] if c]
        for n, d in AF.NOEUDS.items():                                            # noeuds articules de ce modele : au repos, axes de l'avion, origine sur l'axe de rotation
            if FU[n] != n or DC.PAR_COMMANDE[d["cle"]] != m: continue
            p = d["parent"]
            while p is not None and FU[p] != p: p = AF.NOEUDS[p]["parent"]
            assert p in V, ("pere dans un autre modele", n, p); V[n] = E.vide(n, coll, V[p], TR(ORI(n)), .06); op = ORI(p)
            E.anime(V[n], AF.ANIMS[d["cle"]][0], [(i, TR(op).inverted() @ vers_blender(AF.relatif(d["groupe"], **{d["cle"]: v})) @ TR(d["origine"])) for i, v in cles(d["cle"])])
        voulus = {DEST[k] for c in L for k in np.unique(c["Q"])}
        for nom, n in sorted(voulus, key=lambda x: (x[1] or "", x[0])):
            c_ = [k for k, x in enumerate(DEST) if x == (nom, n)]; part = [dict(c, T=c["T"][w], M=c["M"][w]) for c in L for w in [np.isin(c["Q"], c_)] if w.any()]; poids = None
            if n == "GPU_CABLE": par = E.vide("GPU_CABLE", coll, R, None, .1)
            elif n and n.startswith("CABLE_") and n not in V: par, poids = cable(n[6:], coll, V, FU)
            else: par = V[n]
            o = pose(nom, coll, par, part)
            if o and poids:
                w = poids(lis(o.data.vertices, "co", 3))
                for k, z in (("A", 1 - w), ("B", w)):
                    G = o.vertex_groups.new(name="%s_%s" % (n[6:], k))
                    for j, x in enumerate(z): G.add([j], float(x), "REPLACE")
                mo = o.modifiers.new("Squelette", "ARMATURE"); mo.object = par
        for F0 in FEUX:                                                           # reperes des feux, a tous les niveaux [D] : axe Z du noeud (glTF) dans le sens du faisceau
            if F0["modele"] != m: continue
            d = np.array(F0["dir"], float); d /= np.linalg.norm(d); x = np.cross((0, 1, 0), d) if abs(d[1]) < .95 else np.array([1.0, 0, 0]); x = x / np.linalg.norm(x); pc = F0.get("piece"); n = AF.PORTEUR.get(SRC[pc]["os"]) if pc in SRC else None; n = FU.get(n, n); E.vide("LUM_" + F0["nom"], coll, V.get(n, R), repos(F0["p"], x, np.cross(d, x)), .06)
        NIVEAUX[m, q] = (sum(len(c["T"]) for c in L), sum(len(c["P"]) for c in L), len({int(x) for c in L for x in np.unique(c["M"])})); E.total(); print("   %s LOD%d : %d triangles, %d sommets prevus, %d matieres" % ((m, q) + NIVEAUX[m, q]), flush=True)
import shutil; shutil.rmtree(TMP, ignore_errors=True)
from squelette import courbes
for a in E.ACT.values():
    for c in courbes(a):
        for k in c.keyframe_points: k.interpolation = "LINEAR"
import comportements, comportements_fus as CF
IDS = set(E.IDS.values()); comportements.MODELES.update(CF.textes(IDS, set(E.ACT))); print("zones de clic absentes du modele :", [x for _, a, z, *_ in CF.OUVRANTS for x in z if x not in IDS and x not in CF.APRES_EXPORT] + [x for x in (CF.ZONE_GPU, CF.ZONE_OXY, CF.ZONE_PRISE) if x not in IDS])
LUEUR = [n for n in SRC if SRC[n]["atlas"] == "L"]                                # pieces lumineuses : chaque feu nomme celle qui s'allume avec lui
f = os.path.join(PROJET, "feux.json")
if os.path.exists(f): json.dump(FEUX, open(f, "w", encoding="utf-8"))
for F0 in FEUX:
    d = {n: float(np.linalg.norm(co[n] - np.array(F0["p"]), axis=1).min()) for n in LUEUR}; n = min(d, key=d.get) if d else None; F0["maille"] = F0["piece"] if F0.get("piece") in LUEUR else n if n and d[n] < 6 else None
json.dump(dict(noeuds={n: d["cle"] for n, d in AF.NOEUDS.items()}, feux=FEUX, cable=bool(CABLE_SOL), animations=sorted(E.ACT), modeles={n: DC.PAR_COMMANDE[d["cle"]] for n, d in AF.NOEUDS.items()}), open(os.path.join(PROJET, "fuselage.json"), "w"), indent=1)
E.termine({m: (70, 30, 11, 3.5, 0) for m in DC.MODELES}, "TBM960_FUSELAGE_EXPORT.blend", max(n for _, n in AF.ANIMS.values())); MODEL = os.path.join(PROJET, "model")
for m in DC.MODELES:                                                              # identifiant fixe de chaque modele, puis seuils au plancher tire du nombre de sommets
    p = os.path.join(MODEL, m + ".xml"); t = open(p, encoding="utf-8").read(); t = re.sub(r'(<ModelInfo\b[^>]*\bguid=")[^"]*"', lambda x: x.group(1) + DC.GUID[m] + '"', t, count=1); assert DC.GUID[m] in t, p; open(p, "w", encoding="utf-8", newline="\n").write(t)
for l in SE.tout(MODEL): print(l)
