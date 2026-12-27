L = []
def r(a, b): L.append((a, b))
r('''for im in bpy.data.images:                                                       # images de l'avion assemble''', '''for v in [x for x in OP.get("voisins", "").split(";") if x]:                       # essais finis des autres auteurs : voisins=<fichier.blend>@<modules>;...   leurs pieces remplacent celles du contexte
    fic, mods = v.rsplit("@", 1); mods = set(mods.split(",")); im0 = set(bpy.data.images); avant_ = [o for o in SC.objects if o.type == "MESH"]
    with bpy.data.libraries.load(fic, link=False) as (x, y): y.objects = x.objects
    N = [o for o in y.objects if o is not None and o.type not in ("LIGHT", "CAMERA")]; k = 0
    for o in avant_:
        if o.get("module") in mods: o.hide_render = True
    for o in N:
        SC.collection.objects.link(o)
        if o.type == "MESH":
            if o.get("module") in mods: k += 1
            else: o.hide_render = True
    G["groupe"](N); tx = os.path.join(os.path.dirname(os.path.abspath(fic)), "texture")
    for im in set(bpy.data.images) - im0:
        t = os.path.join(tx, os.path.basename(im.filepath.replace("\\\\", "/")))
        if im.filepath and os.path.exists(t): im.filepath = t; im.reload()
    print("voisins %s : %d pieces de %s" % (os.path.basename(os.path.dirname(os.path.dirname(fic))), k, ",".join(sorted(mods))))
for im in bpy.data.images:                                                       # images de l'avion assemble''')
