R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/cabine/src/fuselage/"
def patch(f, L):
    b = open(R + f, "rb").read(); crlf = b"\r\n" in b; s = b.decode("utf-8").replace("\r\n", "\n")
    for a, n in L:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, n)
    open(R + f, "wb").write((s.replace("\n", "\r\n") if crlf else s).encode("utf-8")); print(f, len(L), "remplacements")

patch("pieces_fus_vitrage.py", [
("""JOINT_H = [(.16, -.085), (-.15, -.010), (-.165, -.34)] """, """JOINT_H = [(.16, -.085), (-.15, -.010), (-.175, -.42)] """),
("""tete = np.stack([np.stack([-.03 * un, -.042 * un], 1),""", """tete = np.stack([np.stack([-.015 * un, -.022 * un], 1),"""),
("""for q in s] for y in t]); return p + _dalle(V, (-.45, 0, 0), "cuir_noir", NOIR)""",
"""for q in s] for y in t]); a = np.linspace(A_TABLE[0] - .05, A_TABLE[1] + .05, 5); B = np.array([[(-mur(q) - .30, y0 + .04, q) for q in a], [(float(KI.point([(_u_y(y0 + .04, q, -2.70), q)], -2.70)[0, 0]), y0 + .04, q) for q in a]])
    e = np.array([0, .08, 0]); m = len(a); W = np.concatenate([B.reshape(-1, 3), B.reshape(-1, 3) + e]); Q = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)]; Q += [tuple(2 * m + i for i in f)[::-1] for f in Q]; b = list(range(m)) + list(range(2 * m - 1, m - 1, -1)); Q += [(b[i], 2 * m + b[i], 2 * m + b[(i + 1) % len(b)], b[(i + 1) % len(b)]) for i in range(len(b))]
    p = p + Piece().ajoute(W, Q, [[(float(W[i, 2]) + 700, float(W[i, 0] + W[i, 1])) for i in f] for f in Q], NOIR)          # fond noir sous le cuir : assis bas ou debout dans l'allee, on voyait l'appret vert du panneau par la fente au-dessus du mur de cuir fixe
    return p + _dalle(V, (-.45, 0, 0), "cuir_noir", NOIR)"""),
])
patch("pieces_fus_cabine.py", [
("""[[(_peau_x(v, a, 1, -1.25), v, a) for a in A] for v in (YP + .05, -14.0, -12.35)]); p += feuille(G, G + np.array([[[0, -.04, 0]], [[.10, -.04, 0]], [[.10, 0, 0]], [[.10, 0, 0]]]), "garniture_noire")""",
"""[[(_peau_x(v, a, 1, d), v, a) for a in A] for v, d in ((YP + .05, -1.25), (-14.0, -1.25), (-12.35, -1.25), (-11.85, -.34))]); p += feuille(G, G + np.array([[[0, -.04, 0]], [[.10, -.04, 0]], [[.10, 0, 0]], [[.10, -.03, 0]], [[.04, -.09, 0]]]), "garniture_noire")"""),
("""- (.55 if v < -1 else .40), -147.4, 3)]""", """- (.45 if v < -1 else .31), -147.4, 3)]"""),
])
