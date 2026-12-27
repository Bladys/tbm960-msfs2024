# deuxieme passe sur l'exporteur : planches H et N, dernier niveau par carreaux, normales libres, noeuds gardes au niveau 1
f = "refonte/avion/src/fuselage/exporter_fus.py"; t = open("refonte/decoupe/travail/exporter_fus_essai1.py", encoding="utf-8").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:110]); t = t.replace(a, b)
r('MATS = []; TRANSPARENTES = "VLEIJU"      # traitees a part : vitres, lampes, etiquettes, immatriculation, films', 'MATS = []; TRANSPARENTES = JF.ENTIERES; RELIEF = [l for l in JF.FILMS if l not in "EU"]      # traitees a part : vitres, lampes, etiquettes, immatriculation, films ; RELIEF : joints et rivets des toles peintes (H, N)')
r('for q in (1, 2, 3): OTE[q] = OTE[q] & ~g.voile\n', '''for q in (1, 2, 3): OTE[q] = OTE[q] & ~g.voile
FORCE = g.voile.copy(); n_ = numeros(1); v = np.bincount(n_, ORD & g.vu & ~OTE[1] & (PX[1].sum(0) > 0)) > 0; seuls = ORD & g.vu & ~v[n_]; FORCE |= seuls; OTE[1] = OTE[1] & ~seuls      # un noeud mobile du niveau 0 ne disparait pas au niveau 1, meme si rien n'en depasse
if seuls.any(): print("   gardes au niveau 1 sans etre vus :", sorted({porteurs(1)[k] for k in np.unique(g.Q[seuls])}), int(seuls.sum()), "triangles")
''')
r('    s = np.isin(g.atlas, list(JF.FILMS)) & (g.modele == m) & g.vu\n', '    s = np.isin(g.atlas, list("EU")) & (g.modele == m) & g.vu\n')
r('def films(m, q):\n', '''def relief(m, q):
    """joints et rangs de rivets des toles peintes (planches H et N) : entiers jusqu'au niveau 2, poses sommet par sommet au-dessus de la tole allegee, puis plus rien"""
    s = np.isin(g.atlas, RELIEF) & (g.modele == m) & g.vu
    if q > 2 or not s.any(): return None
    r = couche(s); T, n = r["T"], len(r["P"]); bout = [[0], [1], [2], [0, 1, 2], [0, 1], [1, 2], [2, 0]]; p = np.concatenate([r["P"]] + [r["P"][T][:, b].mean(1) for b in bout[3:]]); w = np.concatenate([r["N"]] + [r["N"][T][:, b].mean(1) for b in bout[3:]]); w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-12); h = dessus(p, w, (q - 1, q)); e = h[:n].copy()
    for k, b in enumerate(bout[3:]):
        for c in b: np.maximum.at(e, T[:, c], h[n + k * len(T):n + (k + 1) * len(T)])      # la tole entre deux sommets compte aussi
    e = np.maximum(e, 0) + (0, .0003, .0010)[q]; r["P"] = r["P"] + r["N"] * e[:, None]; print("   relief des toles : %d triangles, souleves de %.1f mm en moyenne, %.1f mm au plus" % (len(T), e.mean() * 1000, e.max() * 1000)); return r


def films(m, q):
''')
i = t.index("def dernier(m, budget):"); j = t.index("def niveau(m, q):")
t = t[:i] + '''def dernier(m, budget):
    """silhouette, portes fermees : la tole, et les vitres en noir opaque, sur la meme image que la tole"""
    md = g.modele == m; axe = np.array([0, 6.0 * IN, 0]); c = g.X.mean(1) - axe; c[:, 2] = 0; v = VITRES & md & g.vu & ((g.normale * c).sum(1) > 0) & (g.aire > 1e-7); t = ORD & md & ~g.voile; px = PX[3][0]; o = LO.dernier(g, t | v, px, LO.reperes(g, px), budget, TMP, v); s = o["source"]; o = dict(o, M=g.M[s].copy(), Q=g.Q[s]); w = VITRES[s]; print("   %s dernier niveau : %s" % (m, o["texte"].split(" ; ")[0]))
    if w.any() and (~w).any():
        l = max("AFBQDCGPTS", key=lambda x: g.aire[s[~w]][g.atlas[s[~w]] == x].sum()); n = texel_sombre(l, md & g.vu)
        if n and n[1] < .3: o["U"][np.unique(o["T"][w])] = n[0]; o["M"][w] = np.bincount(g.M[s[~w]][g.atlas[s[~w]] == l]).argmax(); print("   vitres du dernier niveau : point noir de la planche %s, clarte %.2f" % (l, n[1]))
        else: print("   vitres du dernier niveau : aucun point noir, matiere de vitre gardee", n)
    return o


''' + t[j:]
r('px = PX[q].sum(0); dens = LO.reperes(g, px); t, s = compte(L); prevu = sum(int(((g.atlas == a) & md).sum()) for a in JF.FILMS) if q < 2 else 0; cible = DC.PART[q] * n0 - t - min(prevu, .02 * n0)',
  'px = PX[q].sum(0); dens = LO.reperes(g, px); t, s = compte(L); prevu = min(int((np.isin(g.atlas, list("EU")) & md).sum()) if q < 2 else 0, .02 * n0); c = couche(np.isin(g.atlas, RELIEF) & md & g.vu) if q < 3 else None; j = compte([c]); cible = max(.5 * DC.PART[q] * n0, DC.PART[q] * n0 - t - prevu - j[0])      # le relief des toles est garde entier : la tole paie pour lui, jusqu\'a la moitie de sa part')
r('r = LO.niveau(g, ORD & md, px, dens, numeros(q), q, cible, PEINT, TMP, OTE[q], g.voile); a = len(r["P"]) + s + 2 * min(prevu, .02 * n0)', 'r = LO.niveau(g, ORD & md, px, dens, numeros(q), q, cible, PEINT, TMP, OTE[q], FORCE if q == 1 else g.voile); a = len(r["P"]) + s + 2 * prevu + j[1]')
r('me.normals_split_custom_set_from_vertices(R.tolist()); msfs.couleur_blanche(me)', 'a = me.attributes.new("custom_normal", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", R.astype(np.float32).ravel()); msfs.couleur_blanche(me)      # normales libres, une par sommet : codees en angles, elles se dedoublaient au bord des coutures')
r('[COUCHES[m].extend([etiquettes(m, q)] + films(m, q)) for m in DC.MODELES]', '[COUCHES[m].extend([etiquettes(m, q), relief(m, q)] + films(m, q)) for m in DC.MODELES]')
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ecrit", f)
f = "refonte/avion/src/fuselage/verifier_export_fus.py"; t = open(f, encoding="utf-8").read()
if "CF.APRES_EXPORT" not in t:
    r('import verifier_export as V, articulation_fus as AF, decoupe as DC\n', 'import verifier_export as V, articulation_fus as AF, comportements_fus as CF, decoupe as DC\n')
    r('dit(n in g0.id or n in anims0, "comportements : %s existe dans le modele" % n)', 'dit(n in g0.id or n in anims0 or n in CF.APRES_EXPORT, "comportements : %s existe dans le modele%s" % (n, "" if n in g0.id or n in anims0 else " (noeud pose ensuite par paquet.py)"))')
    open(f, "w", encoding="utf-8", newline="\n").write(t); print("ecrit", f)
