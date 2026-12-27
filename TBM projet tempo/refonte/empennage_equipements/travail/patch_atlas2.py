"""ajout a atlas.py : rangement d'apres la vraie forme des ilots, seulement pour les lots dont une piece porte la propriete « rangement » = "image". Les autres planches ne changent pas.  python patch_atlas2.py <atlas.py>"""
import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, "..", "outils")); from remplace import remplace
pack = open(os.path.join(ICI, "pack.py"), encoding="utf-8").read().strip()
hook = '''

def range_formes(lots, marge):
    """rangement « image » des lots deja mis en cases par range_atlas : chaque case tient un ilot, ou plusieurs ilots identiques empiles ; tous suivent le premier."""
    T, K, D, Q, V = [], [], [], [], {}
    for o, mq in lots:
        C = coins(o.data); mt = np.array([V.setdefault(x.name, len(V)) if x else 0 for x in o.data.materials] or [0]); g = np.ones(C["nf"], bool) if mq is None else mq; u = C["uv"]; case = np.floor(u + 1e-7); n = np.nonzero(g & (C["tt"] >= 3))[0]; D.append((o, C, g[C["fl"]], case)); st, tt = C["st"][n], C["tt"][n]
        for j in range(1, int(tt.max()) - 1): k = tt > j + 1; i = np.stack([st[k], st[k] + j, st[k] + j + 1], 1); T.append((u[i] - case[st[k]][:, None]) * CELLULE); K.append(case[st[k]]); Q.append(mt[np.minimum(C["mi"][n[k]], len(mt) - 1)])
    T, K = np.concatenate(T), np.concatenate(K); N, k = np.unique(K[:, 0] + 65536 * K[:, 1], return_inverse=True); k = k.reshape(-1); o = np.argsort(k, kind="stable"); T, k, Q = T[o], k[o], np.concatenate(Q)[o]; b = np.searchsorted(k, np.arange(len(N) + 1)); I = [T[b[i]:b[i + 1]] for i in range(len(N))]; cl = {i: int(np.bincount(Q[b[i]:b[i + 1]]).argmax()) for i in range(len(N))}; s, P = range_image(I, marge, cl=cl)
    R = [np.array(r, float) for r in ([[1, 0], [0, 1]], [[0, -1], [1, 0]], [[-1, 0], [0, -1]], [[0, 1], [-1, 0]])]; coin = np.array([(t.reshape(-1, 2) @ R[P[i][0]].T).min(0) for i, t in enumerate(I)]); G = 2048
    for o, C, lg, case in D:
        j = np.searchsorted(N, case[lg][:, 0] + 65536 * case[lg][:, 1]); u = (C["uv"][lg] - case[lg]) * CELLULE; r = np.array([P[i][0] for i in range(len(N))])[j]; v = np.empty_like(u)
        for q in range(4): m = r == q; v[m] = u[m] @ R[q].T
        w = C["uv"]; w[lg] = (v - coin[j]) * s + .02 / G + np.array([P[i][1:] for i in range(len(N))])[j]; ecrit_uv(o.data, w)
'''
remplace(sys.argv[1], [
 ("def range_atlas(nom, lots,", pack + hook + "\n\ndef range_atlas(nom, lots,"),
 ('''    bpy.ops.object.select_all(action="DESELECT")
    for o, _ in lots:
        o.select_set(True)
    bpy.context.view_layer.objects.active = lots[0][0]; ts''', '''    image = any(o.get("rangement") == "image" for o, _ in lots); bpy.ops.object.select_all(action="DESELECT")
    for o, _ in lots:
        o.select_set(True)
    bpy.context.view_layer.objects.active = lots[0][0]; ts'''),
 ('''    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, merge_overlap=True, margin_method="FRACTION", margin=marge_px / cote, shape_method=forme, rotate_method="CARDINAL")
    bpy.ops.object.mode_set(mode="OBJECT"); dens''', '''    if image: range_formes(lots, marge_px / cote)
    else:
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.uv.pack_islands(rotate=True, scale=True, merge_overlap=True, margin_method="FRACTION", margin=marge_px / cote, shape_method=forme, rotate_method="CARDINAL")
        bpy.ops.object.mode_set(mode="OBJECT")
    dens'''),
])
