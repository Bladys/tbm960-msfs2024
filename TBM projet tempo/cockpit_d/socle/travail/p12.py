exec(open("travail/pose_grains.py",encoding="utf-8").read().split('R("jeu.py"')[0])
R("ensemble.py",[
('def empreinte(O):\n','''def arriere(o):
    """Faces du volume arriere provisoire de la coque (derriere a = -152,35) : elles ne partent pas dans le jeu (jeu.sans_arriere, integration)."""
    me = o.data; n = len(me.polygons)
    if "finitions" not in me or "fin" not in me.attributes or not n: return np.zeros(n, bool)
    L = [str(v or "") for v, _ in json.loads(me["finitions"])]; f = np.zeros(n, np.int32); me.attributes["fin"].data.foreach_get("value", f); V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); M = np.array(o.matrix_world); a = -(V.reshape(-1, 3) @ M[1, :3] + M[1, 3]) / .0254
    li, st = np.zeros(len(me.loops), np.int32), np.zeros(n, np.int32); me.loops.foreach_get("vertex_index", li); me.polygons.foreach_get("loop_start", st); a = np.maximum.reduceat(a[li], st); ok = (f >= 0) & (f < len(L)); f = np.clip(f, 0, len(L) - 1)
    return ok & (np.array([s == "coque_provisoire" for s in L])[f] | (np.array([s.startswith("moquette") for s in L])[f] & (a <= -152.35)))


def empreinte(O):
'''),
('u = uv[np.repeat(g, tt)]\n','u = uv[np.repeat(g & ~arriere(o), tt)]\n'),
])
R("jeu.py",[
('    for t in mal[:max(0, (plafond - len(P)) // 3)]:',
'''    for _ in range(4):                                     # d'abord des sommets doubles, partages entre les triangles retournes
        if not len(mal): break
        v = np.unique(T[mal])
        if len(P) + len(v) > plafond: break
        num = np.zeros(len(P), int); num[v] = np.arange(len(v)); t = num[T[mal]]; n = np.zeros((len(v), 3))
        for k in range(3): np.add.at(n, t[:, k], g[mal])
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-20)[:, None]; T[mal] = t + len(P); P, N, U = np.vstack([P, P[v]]), np.vstack([N, n]), np.vstack([U, U[v]]); mal = np.flatnonzero((g * N[T].mean(1)).sum(1) < 0)
    for t in mal[:max(0, (plafond - len(P)) // 3)]:'''),
('vise=300):','vise=200):'),
])
