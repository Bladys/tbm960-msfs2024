BASE = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion"; t = open(BASE + "/corr/queue/outils/vues.py", encoding="utf-8").read(); exec(compile(t[:t.index("CHOIX = None")], "vues_debut", "exec"))
IV = VB.transposed()
for nom in ("PC_RETOUR", "PC_CHANT"):
    with bpy.data.libraries.load(BASE + "/corr/queue/travail/modules/mod_porte_cabine.blend", link=False) as (s_, d_): d_.objects = [n for n in s_.objects if n == nom]
    o = d_.objects[0]; SC.collection.objects.link(o); p = o.copy(); p.data = o.data.copy(); SC.collection.objects.link(p); bpy.context.view_layer.update(); print("securite", nom, AT.normales_ponderees(o, 181.0), AT.normales_ponderees(p), flush=True)
    A = np.zeros(3 * len(o.data.loops)); B = A.copy(); o.data.corner_normals.foreach_get("vector", A); p.data.corner_normals.foreach_get("vector", B); b = np.linalg.norm((A - B).reshape(-1, 3), axis=1) > .3; tt = np.array([q.loop_total for q in o.data.polygons]); f = np.unique(np.repeat(np.arange(len(tt)), tt)[b]); g = max(f, key=lambda i: o.data.polygons[i].area); q = o.data.polygons[g]; c = IV @ (o.matrix_world @ q.center) / IN; n = IV @ (o.matrix_world.to_3x3() @ q.normal)
    v = bpy.data.objects.get(nom); print("   grande face", [round(x, 2) for x in c], "normale", [round(x, 2) for x in n])
    if v is not None and v is not o: v.hide_render = True
    for w in bpy.data.objects:
        if w not in (o, p) and w.type in ('MESH', 'CURVE', 'FONT'): w.hide_render = True
    for k, (x, y) in enumerate(((o, p), (p, o))): 
        x.hide_render = False; y.hide_render = True
        for w in (o, p):
            for i, sl in enumerate(w.material_slots): m = sl.material.name; m = m[:-4] if m[-4:-3] == "." else m; w.data.materials[i] = mat(m) if not m.startswith("N_") else sl.material
        vue("secu_%s_%s" % (nom, "sans avec".split()[k]), tuple(c), tuple(n + Vector((.35, .25, .1))), 7, ratio=.7, avec_sol=False)
