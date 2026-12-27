exec(open("travail/pose_grains.py",encoding="utf-8").read().split('R("jeu.py"')[0])
R("jeu.py",[('    n = Noeud("COCKPIT_LOIN", (0, 0, 0)); n.prims[base] = [fond(R_)]; return {"COCKPIT_LOIN": n}',
'''    n = Noeud("COCKPIT_LOIN", (0, 0, 0)); n.prims[base] = [face_au_jour(*fond(R_))]; return {"COCKPIT_LOIN": n}


def face_au_jour(P, N, U, T, plafond=495):
    """Triangles dont la normale lissee regarde a l'oppose (pieces minces, tout lisse) : ils prennent leurs propres sommets, normale de la face, tant que le compte reste sous le plafond."""
    P, N, U, T = np.asarray(P, float), np.asarray(N, float), np.asarray(U), np.array(T); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-20)[:, None]; mal = np.flatnonzero((g * N[T].mean(1)).sum(1) < 0)
    for t in mal[:max(0, (plafond - len(P)) // 3)]: k = len(P); P, N, U = np.vstack([P, P[T[t]]]), np.vstack([N, np.tile(g[t], (3, 1))]), np.vstack([U, U[T[t]]]); T[t] = (k, k + 1, k + 2)
    vus = np.unique(T); num = np.zeros(len(P), int); num[vus] = np.arange(len(vus)); return P[vus], N[vus], U[vus].astype(np.float32), num[T]''')])
