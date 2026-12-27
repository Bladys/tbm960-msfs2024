# -*- coding: utf-8 -*-
"""Normales de la fonderie : celles du champ, lues par face, sont fondues entre voisines autour de chaque sommet (poids = aire), sauf par-dessus une vraie arete."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r('''def galbe(z0, r0, z1, r1, n=8):''', '''def fondues(o, angle=50.0, tours=2):
    """Normales de coin lues sur le champ, fondues entre faces voisines d'un meme sommet : poids de l'aire, donc les plats restent plats et les conges n'ont plus de facettes ; au-dela de l'angle, l'arete reste vive."""
    me = o.data; m = len(me.loops); v = np.empty(m, np.int32); me.loops.foreach_get("vertex_index", v); N = np.empty(m * 3, np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3).astype(float); f = np.repeat(np.arange(m // 3), 3)
    C = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", C); C = C.reshape(-1, 3); T = C[v].reshape(-1, 3, 3); G = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(G, axis=1)
    ang = np.stack([np.arccos(np.clip(((T[:, (i + 1) % 3] - T[:, i]) * (T[:, (i + 2) % 3] - T[:, i])).sum(1) / np.maximum(np.linalg.norm(T[:, (i + 1) % 3] - T[:, i], axis=1) * np.linalg.norm(T[:, (i + 2) % 3] - T[:, i], axis=1), 1e-18), -1, 1)) for i in range(3)], 1).ravel()
    w = A[f] * ang; tri = np.argsort(v, kind="stable"); vt = v[tri]; c = math.cos(math.radians(angle))
    for _ in range(tours):
        S = N * w[:, None]
        for k in range(1, 24):
            i = np.nonzero(vt[k:] == vt[:-k])[0]
            if not len(i): break
            a, b = tri[i], tri[i + k]; ok = (N[a] * N[b]).sum(1) > c; a, b = a[ok], b[ok]; np.add.at(S, a, N[b] * w[b][:, None]); np.add.at(S, b, N[a] * w[a][:, None])
        N = S / np.maximum(np.linalg.norm(S, axis=1, keepdims=True), 1e-18)
    me.normals_split_custom_set(N.tolist()); me.update(); return o


def galbe(z0, r0, z1, r1, n=8):''')
r('"CORPS_FUT", 10950, zones=[(nu, "alu_brut")])', '"CORPS_FUT", 10950, zones=[(nu, "alu_brut")])')
r('    return fonderie(champ_corps(), (-6.05, 14.1, -3.0)', '    return fondues(fonderie(champ_corps(), (-6.05, 14.1, -3.0)')
r('"CORPS_FUT", 10950, zones=[(nu, "alu_brut")])', '"CORPS_FUT", 10950, zones=[(nu, "alu_brut")]))')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
