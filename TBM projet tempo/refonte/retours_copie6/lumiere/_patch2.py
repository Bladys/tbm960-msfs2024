f="cockpit_d/socle/ensemble.py"; s=open(f,encoding="utf-8",newline="").read(); crlf="\r\n" in s; s=s.replace("\r\n","\n")
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r('''def cuit(Z, zones, taille=2048, ech=20):''','''def renverse(e):
    """La meme maille, faces ecrites dans l'ordre inverse. Quand deux faces partagent les memes pixels (dessus et dessous d'une sangle), la cuisson garde la derniere ecrite : une fois sur deux le dessous, colle au siege et noir. Cuire dans les deux ordres et garder le plus clair rend la face qui se voit."""
    import bpy
    me = e.data; n, l = len(me.polygons), len(me.loops); st, tt, mi, vi, uv, no = np.zeros(n, np.int32), np.zeros(n, np.int32), np.zeros(n, np.int32), np.zeros(l, np.int32), np.zeros(l * 2, np.float32), np.zeros(l * 3, np.float32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); me.polygons.foreach_get("material_index", mi); me.loops.foreach_get("vertex_index", vi); me.uv_layers[0].data.foreach_get("uv", uv); me.corner_normals.foreach_get("vector", no); V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V)
    st, tt, mi = st[::-1], tt[::-1], mi[::-1]; k = np.r_[0, np.cumsum(tt)[:-1]].astype(np.int32); g = np.repeat(st - k, tt) + np.arange(l); m = bpy.data.meshes.new(e.name + "_INV"); m.vertices.add(len(V) // 3); m.vertices.foreach_set("co", V); m.loops.add(l); m.loops.foreach_set("vertex_index", vi[g].astype(np.int32)); m.polygons.add(n); m.polygons.foreach_set("loop_start", k); m.polygons.foreach_set("loop_total", tt.astype(np.int32)); u = m.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", uv.reshape(-1, 2)[g].ravel())
    for x in me.materials: m.materials.append(x)
    m.polygons.foreach_set("material_index", mi.astype(np.int32)); m.polygons.foreach_set("use_smooth", np.ones(n, bool)); m.update(calc_edges=True); m.normals_split_custom_set(no.reshape(-1, 3)[g].tolist()); o = bpy.data.objects.new(m.name, m); bpy.context.scene.collection.objects.link(o); return o


def cuit(Z, zones, taille=2048, ech=20):''')
r('''        im = bpy.data.images.new("L_" + z, taille, taille, alpha=True, float_buffer=True); im.generated_color = (0, 0, 0, 0)
        for m in e.data.materials: m.node_tree.nodes["CIBLE"].image = im; m.node_tree.nodes.active = m.node_tree.nodes["CIBLE"]
        for o in bas: o.hide_render = True
        for x in bpy.context.view_layer.objects: x.select_set(False)
        e.select_set(True); bpy.context.view_layer.objects.active = e; bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}); a = np.empty(taille * taille * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(taille, taille, 4)[::-1]; plein = a[..., 3] > 0; a = np.where(plein, np.maximum(a[..., :3].mean(2), SOL), 0); f =''','''        for o in bas: o.hide_render = True
        for tour in range(2):
            if tour: x = renverse(e); me = e.data; bpy.data.objects.remove(e); bpy.data.meshes.remove(me); e = x
            im = bpy.data.images.new("L_" + z, taille, taille, alpha=True, float_buffer=True); im.generated_color = (0, 0, 0, 0)
            for m in e.data.materials: m.node_tree.nodes["CIBLE"].image = im; m.node_tree.nodes.active = m.node_tree.nodes["CIBLE"]
            for x in bpy.context.view_layer.objects: x.select_set(False)
            e.select_set(True); bpy.context.view_layer.objects.active = e; bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}); q = np.empty(taille * taille * 4, np.float32); im.pixels.foreach_get(q); bpy.data.images.remove(im); q = q.reshape(taille, taille, 4)[::-1]; q = np.where(q[..., 3] > 0, np.maximum(q[..., :3].mean(2), SOL), 0); a = choisit(a, q, ech) if tour else q
        f =''')
r('''bpy.data.meshes.remove(me); bpy.data.images.remove(im); print("  lumiere d'ensemble''','''bpy.data.meshes.remove(me); print("  lumiere d'ensemble''')
r('''def renverse(e):''','''def choisit(a, b, ech):
    """Reunit deux cuissons de faces ecrites dans les deux ordres : meme face, la moyenne (le plus grand des deux remonterait le bruit) ; deux faces differentes, la plus eclairee."""
    from math import sqrt
    m = (a + b) / 2; G = lambda x, k=2: sum(np.roll(x, (i, j), (0, 1)) for i in range(-k, k + 1) for j in range(-k, k + 1)) / (2 * k + 1) ** 2; w = G((a > 0).astype(np.float32)); da, db = G(a) / np.maximum(w, 1e-6), G(b) / np.maximum(w, 1e-6)
    return np.where(np.abs(da - db) > np.maximum(.35 * np.maximum(da, db), .15 * .0558 / sqrt(ech / 20)), np.where(da > db, a, b), m)


def renverse(e):''')
open(f,"w",encoding="utf-8",newline="").write(s.replace("\n","\r\n") if crlf else s)
f="refonte/porte6/src/ensemble_fus.py"; s=open(f,encoding="utf-8").read()
r('''im = image("L_%s_%s" % (l, nom)); bake(e, im, "LUMIERE", ech); a, c = tire(im); V[c]''','''im = image("L_%s_%s" % (l, nom)); bake(e, im, "LUMIERE", ech); a, c = tire(im); x = EN.renverse(e); me = e.data; bpy.data.objects.remove(e); bpy.data.meshes.remove(me); e = x; im = image("L2"); bake(e, im, "LUMIERE", ech); b, c2 = tire(im); a = EN.choisit(np.where(c, a, 0), np.where(c2, b, 0), ech); c = c | c2; V[c]''')
open(f,"w",encoding="utf-8").write(s)
