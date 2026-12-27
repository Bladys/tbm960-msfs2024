S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/"
def rempl(f, L):
    t = open(S + f, encoding="utf-8", newline="").read()
    for a, b in L:
        n = t.count(a)
        if n != 1: raise SystemExit("%s : %d fois : %s" % (f, n, a[:90]))
        t = t.replace(a, b)
    open(S + f, "w", encoding="utf-8", newline="").write(t); print("ecrit", f, len(L))
rempl("cuire_moteur.py", [
('''TOUT = [o for o in bpy.data.objects if o.type == "MESH"]; ls = SC.world.light_settings
for L in LETTRES:
    n, T = NOMS[L], TAILLE[L]; objs =''',
'''def coins(objs):
    """UV et normale de tous les coins, ranges : temoin que la reunion des objets n'a rien change."""
    q = []
    for o in objs:
        m = o.data; u = np.empty(len(m.loops) * 2, np.float32); m.uv_layers["UVMap"].data.foreach_get("uv", u); n = np.empty(len(m.loops) * 3, np.float32); m.corner_normals.foreach_get("vector", n); q.append(np.c_[np.round(u.reshape(-1, 2) * 65536), np.round(n.reshape(-1, 3), 2) + 0.0])
    q = np.vstack(q); return q[np.lexsort(q.T[::-1])]


def reunit(groupes):
    """Joint les objets de chaque groupe : une cuisson coute deux secondes de mise en place par objet, quelle que soit sa taille."""
    out = []; avant = coins([o for g in groupes for o in g])
    for g in groupes:
        for o in bpy.data.objects:
            o.select_set(False)
        for o in g:
            o.hide_set(False); o.select_set(True)
        bpy.context.view_layer.objects.active = g[0]
        if len(g) > 1:
            bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.data.uv_layers.active = o.data.uv_layers["UVMap"]; o.data.uv_layers["UVMap"].active_render = True; out.append(o)
    apres = coins(out); assert apres.shape == avant.shape and np.abs(apres - avant).max() < .03, "la reunion a change les normales ou les UV"
    return out


def groupes_loin(objs, d=.7):
    """Range les objets en groupes ou chacun est a plus de d pouces des autres : les noeuds d'arete et d'occlusion ne regardent que l'objet lui-meme, deux voisins doivent rester separes."""
    from mathutils.bvhtree import BVHTree
    P = {}; G = []
    for o in objs:
        c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); P[o] = (c, BVHTree.FromPolygons(c.tolist(), [tuple(p.vertices) for p in o.data.polygons]))
    def pres(a, b):
        r = d * IN
        for x, y in ((a, b), (b, a)):
            c = P[x][0]; k = P[y][0]; c = c[((c > k.min(0) - r) & (c < k.max(0) + r)).all(1)]
            if any(P[y][1].find_nearest(v, r)[0] is not None for v in c.tolist()):
                return True
        return False
    for o in sorted(objs, key=lambda o: -len(o.data.polygons)):
        g = next((g for g in G if not any(pres(o, x) for x in g)), None)
        G.append([o]) if g is None else g.append(o)
    return G


ls = SC.world.light_settings
for L in LETTRES:
    TOUT = [o for o in bpy.data.objects if o.type == "MESH"]; n, T = NOMS[L], TAILLE[L]; objs ='''),
('''        im = image(n + "_" + suf, T, genre); cuit(objs, im, mode,''',
'''        if L == "K":                                          # capot : cuisson par groupes, puis d'un seul tenant quand le voisinage ne compte pas ou compte en entier
            assert all(np.allclose(np.array(o.matrix_world), np.eye(4), atol=1e-6) for o in objs)
            if mode in ("COULEUR", "ORM", "NORMALE") and len(objs) > 12:
                objs = reunit(groupes_loin(objs)); print("  capot : %d groupes d'objets" % len(objs), flush=True)
            elif mode in ("AO", "POSITION", "FINITION") and len(objs) > 1:
                objs = reunit([objs])
        im = image(n + "_" + suf, T, genre); cuit(objs, im, mode,'''),
])
