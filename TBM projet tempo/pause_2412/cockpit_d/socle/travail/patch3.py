B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/"
def chg(f, paires):
    s = open(B + f, encoding="utf-8").read()
    for a, b in paires:
        assert s.count(a) == 1, (f, s.count(a), a[:80]); s = s.replace(a, b)
    open(B + f, "w", encoding="utf-8", newline="\n").write(s)
chg("pieces.py", [
    ('''def ecrit_mouvements(zone):
    import atelier as _A; f = os.path.join(_A.dossier(zone, "sortie"), "mouvements.json"); u = {m["noeud"]: m for m in MOUVEMENTS}; ecrit_json(f, list(u.values())); print(len(u), "mouvements ->", f); return f''',
'''def attache(enfant, parent):
    """enfant (objet ou nom) est porte par le noeud parent et bouge avec lui : bouton de volant, capot, gachette sur sa manette."""
    o = enfant if hasattr(enfant, "data") else bpy.data.objects[enfant]; o["attache"] = parent if isinstance(parent, str) else parent.name; return o


def ecrit_mouvements(zone):
    """Un meme noeud peut avoir plusieurs mouvements (volant : translation et rotation)."""
    import atelier as _A; f = os.path.join(_A.dossier(zone, "sortie"), "mouvements.json"); u = {(m["noeud"], m["genre"], tuple(m["axe"])): m for m in MOUVEMENTS}
    for m in u.values():
        o = bpy.data.objects.get(m["noeud"]); a = o and (o.get("attache") or (o.parent and o.parent.name))
        if a: m["attache"] = a
    ecrit_json(f, list(u.values())); print(len(u), "mouvements ->", f); return f'''),
])
chg("controle.py", [
    ('''def collisions(objs, mouvements, pas=4, tolere=.05):''', '''def portes(objs):
    """noeud -> tout ce qu'il emporte avec lui (propriete attache, ou parent Blender)."""
    P = {o.name: o.get("attache") or (o.parent.name if o.parent else None) for o in objs}; X = {o.name: {o.name} for o in objs}
    for n in P:
        p, k = P[n], 0
        while p and p in X and k < 12: X[p].add(n); p = P.get(p); k += 1
    return X


def collisions(objs, mouvements, pas=4, tolere=.05):'''),
    ('''X, repos, trou = {}, {}, {}
''', '''X, repos, trou = {}, {}, {}; G = portes(list(O.values()))
'''),
    ('''            t, v, _ = _arbre(O[n], deplacement(m, x)); lo, hi = v.min(0), v.max(0); ax =''', '''            Mx = deplacement(m, x); L = [_arbre(O[g], Mx)[1:] for g in sorted(G[n])]; v = np.vstack([a for a, _ in L]); dec = np.r_[0, np.cumsum([len(a) for a, _ in L])[:-1]]; t = BVHTree.FromPolygons(v.tolist(), np.vstack([b + d for (_, b), d in zip(L, dec)]).tolist(), all_triangles=True); lo, hi = v.min(0), v.max(0); ax ='''),
    ('''                if k == n or (BB[k][0] > hi).any()''', '''                if k in G[n] or (BB[k][0] > hi).any()'''),
])
print("ok")
