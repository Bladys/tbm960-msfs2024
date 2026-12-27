L = [('avant, apres = src.split(a); exec(compile(avant, f, "exec"), G)', '''avant, apres = src.split(a); a3 = "        for l in f.loop_indices: r = p[me.loops[l].vertex_index] - tri[0];"; assert avant.count(a3) == 1
avant = avant.replace(a3, "        if BORNE(o, me, f, p, I, A_, i, L, c): n_ += 1; continue\\n" + a3)


def BORNE(o, me, f, p, I, A_, i, L, c):
    """couleur de la peau sous une bande, sans sortir de l'ilot : regarde.py prolonge le triangle du milieu jusqu'aux coins de la face, donc au-dela du bord d'une peau il lit le fond de la planche."""
    import numpy as np
    def bary(q, tri, serre):
        e1, e2, r = tri[1] - tri[0], tri[2] - tri[0], q - tri[0]; a, b, d = e1 @ e1, e1 @ e2, e2 @ e2; k = max(a * d - b * b, 1e-18); s, t = (d * (r @ e1) - b * (r @ e2)) / k, (a * (r @ e2) - b * (r @ e1)) / k
        if serre: s, t = max(s, 0), max(t, 0); z = max(s + t, 1); s, t = s / z, t / z
        return s, t
    m, tri, uv = I[i]; F_ = lambda u, st: u[0] + st[0] * (u[1] - u[0]) + st[1] * (u[2] - u[0]); T_ = []
    for l in f.loop_indices:
        q = p[me.loops[l].vertex_index]; loin = F_(uv, bary(q, tri, False)); x, _, j, _ = A_.find_nearest(Vector(q)); w = None
        if j is not None and I[j][0] is m:
            w = F_(I[j][2], bary(np.array(x), I[j][1], True))
            if np.abs(w - loin).max() > .004: w = None
        w = F_(uv, bary(q, tri, True)) if w is None else w; L.data[l].uv = w; T_.append((loin, w))
    if abs(c[1] / IN - 170.5) < .3: SUSPECTS.append((o.name, m, c.copy(), T_))
    return True


from mathutils import Vector
SUSPECTS = []; G["BORNE"] = BORNE; IN = .0254; exec(compile(avant, f, "exec"), G)'''),
('G["toles"](); cam = G["cam"]', '''G["toles"]()
def bilan_bord():
    import numpy as np
    C = {}; n = pire = 0
    for nom, m, c, T_ in SUSPECTS:
        if m.name not in C:
            x = next((x for x in m.node_tree.nodes if x.type == "TEX_IMAGE" and x.image and "ALBD" in x.image.name + x.image.filepath), None); im = x and x.image; C[m.name] = im and np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], -1)
        A = C[m.name]
        if A is None: continue
        g = lambda u: float(A[int(u[1] % 1 * A.shape[0]) % A.shape[0], int(u[0] % 1 * A.shape[1]) % A.shape[1], :3].mean()); e = max(g(w) - g(l) for l, w in T_); n += 1
        if e > .15:
            pire += 1
            if pire < 9: print("bord -170.5 :", nom, m.name, "x %.1f y %.1f" % (c[0] / IN, c[2] / IN), "prolonge", [round(g(l), 2) for l, _ in T_], "borne", [round(g(w), 2) for _, w in T_])
    print("bord -170.5 : %d faces, %d lisaient le fond de la planche" % (n, pire), flush=True)
bilan_bord() if SUSPECTS else None
cam = G["cam"]''')]
