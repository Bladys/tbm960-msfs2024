B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/"
def change(f, L):
    s = open(B + f, encoding="utf-8").read()
    for a, b in L:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    import ast; ast.parse(s); open(B + f + ".neuf", "w", encoding="utf-8", newline="\n").write(s); import os; os.replace(B + f + ".neuf", B + f); print(f, "ok")
change("atelier.py", [('''        for i in ut: me.materials.append(m if i == 0 else''', '''        if any(v and not v.startswith(("CKP_", "TBM960_")) for v in vieux):                                    # les finitions restent notees dans la maille : l'assemblage s'en sert tant que les cartes 4K manquent
            import matieres as MA
            q = np.zeros(len(me.polygons), np.int32); me["finitions"] = json.dumps([[v, MA.F.get(v)] for v in vieux]); me.attributes.remove(me.attributes["fin"]) if "fin" in me.attributes else None; q[:] = np.minimum(brut, len(vieux) - 1); me.attributes.new("fin", "INT", "FACE").data.foreach_set("value", q)
        for i in ut: me.materials.append(m if i == 0 else'''),
('''me.polygons.foreach_get("material_index", mi); mi = t[np.minimum(mi, len(t) - 1)]; ut =''', '''me.polygons.foreach_get("material_index", mi); brut = mi.copy(); mi = t[np.minimum(mi, len(t) - 1)]; ut =''')])
change("assemble.py", [('''def habille(Z):
    """Cartes 4K quand la zone les a livrees, sinon les finitions, sinon un gris neutre."""
    MA.habille()
''', '''def cartes(z):
    """Vrai si la zone a livre ses trois cartes et que sa forme basse est finie (matiere unique)."""
    d = os.path.join(D, "zones", z, "sortie", "texture"); return all(os.path.exists(os.path.join(d, "%s_%s.png" % (ZONES[z], s))) for s in ("ALBD", "COMP", "NORM"))


def finitions(Z):
    """Zones sans cartes 4K : les faces reprennent la finition notee par atelier.finalise."""
    for z, O in Z.items():
        if cartes(z): continue
        for me in {o.data for o in O if "finitions" in o.data and "fin" in o.data.attributes}:
            L = json.loads(me["finitions"]); mi = np.zeros(len(me.polygons), np.int32); me.attributes["fin"].data.foreach_get("value", mi); me.materials.clear()
            for v, f in L:
                if f and v not in MA.F: MA.F[v] = tuple(tuple(x) if isinstance(x, list) else x for x in f)
                me.materials.append(bpy.data.materials.get(v) or bpy.data.materials.new(v) if v else bpy.data.materials.get(ZONES[z]) or bpy.data.materials.new(ZONES[z]))
            me.polygons.foreach_set("material_index", mi); me.update()


def hautes(Z):
    """Pour les images d'etape : les zones sans cartes 4K montrent leur forme haute (sortie/<zone>_haut.blend), a la place des formes basses de meme nom."""
    for z, O in Z.items():
        f = os.path.join(D, "zones", z, "sortie", z + "_haut.blend")
        if cartes(z) or not os.path.exists(f): continue
        avant = set(bpy.data.objects); coll("HAUT")
        with bpy.data.libraries.load(f, link=False) as (src, dst): dst.collections = ["HAUT"] if "HAUT" in src.collections else []
        N = [o for o in bpy.data.objects if o not in avant and o.type == "MESH"]; c = coll("H_" + z)
        for o in N:
            for k in list(o.users_collection): k.objects.unlink(o)
            c.objects.link(o)
        noms = {o.name.split("__")[0] for o in N}
        for o in O:
            if o.name in noms: o.hide_render = True
        for m in list(bpy.data.materials):
            b = m.name.rsplit(".", 1)[0]
            if b != m.name and m.name.rsplit(".", 1)[-1].isdigit() and b in bpy.data.materials: m.user_remap(bpy.data.materials[b]); bpy.data.materials.remove(m)
        print("  %s : forme haute (%d objets, %d faces)" % (z, len(N), sum(len(o.data.polygons) for o in N)), flush=True)


def habille(Z):
    """Cartes 4K quand la zone les a livrees, sinon les finitions, sinon un gris neutre."""
    finitions(Z); MA.habille()
'''),
('''        d = os.path.join(D, "zones", z, "sortie", "texture"); n = ZONES[z]; m = bpy.data.materials.get(n)
        if m is None: continue
        if all(os.path.exists(os.path.join(d, "%s_%s.png" % (n, s))) for s in ("ALBD", "COMP", "NORM")): MA.texturee''', '''        d = os.path.join(D, "zones", z, "sortie", "texture"); n = ZONES[z]; m = bpy.data.materials.get(n)
        if m is None: continue
        if cartes(z): MA.texturee'''),
('''        if m.users and not m.name.startswith("CKP_") and m.name not in MA.F: MA.noeuds''', '''        if m.users and not m.name.startswith(("CKP_", "TBM960_")) and m.name not in MA.F and not (m.node_tree and "PBR" in m.node_tree.nodes): MA.noeuds'''),
('''        if "BAS" in src.collections: dst''' if False else '''Z, defauts = reunit(opt["zones"].split(",") if "zones" in opt else None); habille(Z); textes(Z)''', '''Z, defauts = reunit(opt["zones"].split(",") if "zones" in opt else None); "images" in a and "bas" not in a and hautes(Z); habille(Z); textes(Z)'''),
('''    if "images" in a:
        RE.prepare(''', '''    if "images" in a:                                     # formes hautes (sauf option bas) tant que les cartes 4K d'une zone manquent
        RE.prepare(''')])
