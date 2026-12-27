P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# ombrage d'avant le percage autour des petits trous
r("def _normales(o, f, M, vif=.022, angle=50, plat=True):\n", '''def _calque(V, F, R, brut, trous):
    """Au bord des petits trous perces dans une toile, reprend l'ombrage qu'elle avait avant le percage : sinon les longs triangles qui partent du trou font des trainees. trous : [(centre, axe, rayon)]."""
    from mathutils.kdtree import KDTree
    V0, F0 = brut; v = F.ravel(); a, b = KDTree(len(V0)), KDTree(len(V))
    for i, q in enumerate(V0): a.insert(q, i)
    for i, q in enumerate(V): b.insert(q, i)
    a.balance(); b.balance(); T = V0[F0]; N0 = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N0 /= np.maximum(np.linalg.norm(N0, axis=1, keepdims=True), 1e-12)
    for c, u, q in trous:
        c, u = np.array(c, float), np.array(u, float); d = V - c; d = np.abs(np.linalg.norm(d - np.outer(d @ u, u), axis=1) - q)
        for i in np.nonzero(d < .02)[0]:
            if a.find(V[i])[2] < 1e-4: continue
            for l in np.nonzero(v == i)[0]:
                if abs(R[l] @ u) < .5: continue
                k = np.nonzero(N0 @ R[l] > .5)[0]; A, e1, e2 = T[k, 0], T[k, 1] - T[k, 0], T[k, 2] - T[k, 0]; p = V[i] - A; g11, g12, g22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); p1, p2 = (p * e1).sum(1), (p * e2).sum(1); D = np.maximum(g11 * g22 - g12 * g12, 1e-15)
                s, t = (g22 * p1 - g12 * p2) / D, (g11 * p2 - g12 * p1) / D; h = np.abs((p * N0[k]).sum(1)) + np.maximum(0, np.maximum(-np.minimum(s, t), s + t - 1)); j = int(h.argmin()); w = np.clip([1 - s[j] - t[j], s[j], t[j]], 0, 1); n = np.zeros(3)
                for x, y in zip(w, F0[k[j]]):
                    z = np.nonzero(v == b.find(V0[y])[1])[0]; n += x * R[z[(R[z] @ N0[k[j]]).argmax()]]
                R[l] = n / max(np.linalg.norm(n), 1e-12)


def _normales(o, f, M, vif=.022, angle=50, plat=True, brut=None, trous=()):
''')
r("    RN = W[:3, :3] / IN; me.normals_split_custom_set(", "    if len(trous): _calque(V, F, R, brut, trous)\n    RN = W[:3, :3] / IN; me.normals_split_custom_set(")
r("biais=None, outils=(), angle=50, plat=True, epure=True):", "biais=None, outils=(), angle=50, plat=True, epure=True, trous=()):")
r("retires au premier volume apres sa reduction ; plaques", "retires au premier volume apres sa reduction ; trous : [(centre, axe, rayon)] des petits percages, pour l'ombrage ; plaques")
r("    m0 = fd.maille; M = K.T2H if M is None else M; f = union(", "    m0 = fd.maille; M = K.T2H if M is None else M; brut = []; f = union(")
r("v, t = _defroisse(g, v, t); v, t = _taille(", "v, t = _defroisse(g, v, t); brut.append((v, t)); v, t = _taille(")
r("zones=zones, vif=.03), f, M, angle=angle, plat=plat)", "zones=zones, vif=.03), f, M, angle=angle, plat=plat, brut=brut and brut[0], trous=trous)")
# trou de l'ame recale sur la photo de face
r("TROU = (-.56, 2.93) ", "TROU = (-.605, 2.92)")
r("cercle(*TROU, .115, 12)", "cercle(*TROU, .120, 12)")
r("TROU[1], .098, 16), cercle(.43, .82, .115, 18)", "TROU[1], R_TROU, 16), cercle(.43, .82, .115, 18)")
r("def percages(haut):", "R_TROU = .105\n\n\ndef percages(haut):")
r("outils=percages(haut) + ([] if haut else usinages_genou()), epure=False,", "outils=percages(haut) + ([] if haut else usinages_genou()), trous=[((-w * TROU[0] * -1, TROU[1], 0), (0, 0, 1), R_TROU)] + ([((1.5, .43, .82), (1, 0, 0), .115)] if haut else []), epure=False,")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj72 ok")
