# -*- coding: utf-8 -*-
"""Tour 1 : les bandes sont taillees dans les faces MEMES de la peau (contact exact, .13 mm de decollement, quelle que soit la maille) ; colonnes plus serrees la ou l'intrados se tord ; cadre autour du bouchon et du puits."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "aile"); essai = "essai" in sys.argv

BANDES = '''def faces_carte(o, j=None):
    """triangles de la face visible d'une tole T.tole : coordonnees de la carte (n, 3, 2) et points (n, 3, 3) dans H ; j : abscisse ou coupe_uv a decale l'ilot"""
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); T_, L = np.zeros(3 * n, int), np.zeros(3 * n, int); me.loop_triangles.foreach_get("vertices", T_); me.loop_triangles.foreach_get("loops", L); U = np.zeros(2 * len(me.loops), np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", U); U = U.reshape(-1, 2)[L.reshape(-1, 3)].astype(float); X = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); X = np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1)[T_.reshape(-1, 3)] / .0254
    if j is not None: U[U[..., 0].mean(1) < -j - 200, :, 0] += 400.0
    g = np.abs(U).max((1, 2)) < 1000; return U[g], X[g]


def bandes(nom, faces, lignes, vis=(), carte=PEAU, leve=.005):
    """joints, rivets et vis en bandes de la planche TOLE (rubans.py), taillees dans les faces memes de la tole (faces_carte) et levees de leve : le contact est exact partout. lignes : [(points (n, 2) de la carte, bande, ferme)] ; vis : [(points (n, 2), bande)], un motif isole par point. Normales de la surface lisse"""
    U, X = faces; lo, hi = U.min(1), U.max(1); V, F, NC, UV, M = [], [], [], [], []

    def pose(Q, S, fin):      # Q : quadrilatere convexe de la carte ; S : ses coordonnees d'image
        if T.aire(Q) < 0: Q, S = Q[::-1], S[::-1]
        K = np.linalg.lstsq(np.c_[Q - Q[0], np.ones(4)], S, rcond=None)[0]; pris = 0.0
        for k in np.nonzero(((hi > Q.min(0)) & (lo < Q.max(0))).all(1))[0]:
            q = U[k]
            for a, b in zip(Q, np.roll(Q, -1, 0)):
                s = (b[0] - a[0]) * (q[:, 1] - a[1]) - (b[1] - a[1]) * (q[:, 0] - a[0]); r = []
                for i in range(len(q)):
                    l = (i + 1) % len(q)
                    if s[i] >= 0: r.append(q[i])
                    if (s[i] >= 0) != (s[l] >= 0): r.append(q[i] + s[i] / (s[i] - s[l]) * (q[l] - q[i]))
                q = np.array(r).reshape(-1, 2)
                if len(q) < 3: break
            if len(q) < 3 or abs(T.aire(q)) < 2e-5: continue
            q = T.propre(q, 1e-4)
            if len(q) < 3: continue
            e1, e2 = U[k, 1] - U[k, 0], U[k, 2] - U[k, 0]; d = e1[0] * e2[1] - e1[1] * e2[0]; w = q - U[k, 0]; b1, b2 = (w[:, 0] * e2[1] - w[:, 1] * e2[0]) / d, (e1[0] * w[:, 1] - e1[1] * w[:, 0]) / d; n = carte.normale(q); P = X[k, 0] + b1[:, None] * (X[k, 1] - X[k, 0]) + b2[:, None] * (X[k, 2] - X[k, 0]) + leve * n; s = np.c_[q - Q[0], np.ones(len(q))] @ K
            if np.cross(P[1] - P[0], P[-1] - P[0]) @ n[0] < 0: P, n, s = P[::-1], n[::-1], s[::-1]
            o = len(V); V.extend(P); F.append(tuple(range(o, o + len(q)))); NC.extend(n); UV.extend(s); M.append(fin); pris += abs(T.aire(q))
        if pris < .97 * abs(T.aire(Q)): raise ValueError("%s : une bande sort de la tole vers %s (%.0f %%)" % (nom, np.round(Q.mean(0), 1), 100 * pris / abs(T.aire(Q))))
    for C, b, ferme in lignes:
        C = np.asarray(C, float); g = RB.B[b]; h = g["haut_mm"] / 50.8; W = T._dehors(C, ferme) * h; l = T.longueur(C, ferme) * 25.4 / g["tuile_mm"]; m = g.get("motifs", 32); l = l * (max(1, round(l[-1] * m)) / m / l[-1]) if ferme else l; n = len(C)
        for i in range(n if ferme else n - 1): k = (i + 1) % n; pose(np.array([C[i] - W[i], C[k] - W[k], C[k] + W[k], C[i] + W[i]]), np.array([(l[i], g["v0"]), (l[i + 1], g["v0"]), (l[i + 1], g["v1"]), (l[i], g["v1"])]), RB.FIN[g["lettre"]])
    for C, b in vis:
        g = RB.B[b]; h = g["haut_mm"] / 50.8; pas = 1.0 / g["motifs"]; du = g["haut_mm"] / 2 / g["tuile_mm"]
        for i, c in enumerate(np.asarray(C, float)): t = math.radians(i * 137.5); x, y = np.array([math.cos(t), math.sin(t)]) * h, np.array([-math.sin(t), math.cos(t)]) * h; u = (i % g["motifs"] + .5) * pas; pose(np.array([c - x - y, c + x - y, c + x + y, c - x + y]), np.array([(u - du, g["v0"]), (u + du, g["v0"]), (u + du, g["v1"]), (u - du, g["v1"])]), RB.FIN[g["lettre"]])
    o = T._objet(nom, np.array(V), F, np.array(NC), np.array(UV), M); o["ouvert"] = 1; return o
'''
s = open(A + "/pieces_aile_peau.py", encoding="utf-8").read(); i = s.index("def tole_peinte():"); j = s.index("# ================================================================== 4. BOUDINS DE DEGIVRAGE"); tp = s[i:j]
tp = tp.replace('def add(nom, lig, vis, l, e, **o): L.append(dict(p=bandes(nom, lig, vis), nom=nom,', 'pe = {"h": faces_carte(T.bpy.data.objects["AILE_EXTRADOS"], G.X_JOINT_PEAU), "b": faces_carte(T.bpy.data.objects["AILE_INTRADOS"], 109.0)}\n    def add(nom, lig, vis, l, e, **o): L.append(dict(p=bandes(nom, pe["h" if e > 0 else "b"], lig, vis), nom=nom,')
assert tp.count("faces_carte") == 2
change(A + "/pieces_aile_peau.py", neufs={"bandes": BANDES, "tole_peinte": tp,
 "COLS_H": "COLS_H = (31.7, 34.0, 36.7, 39.9, 43.6, 48.0, 53.0, 58.5, 64.5, 71.0, 78.0, 85.5, 93.5, 102.0, G.X_JOINT_PEAU, 119.5, 129.0, 138.0, 146.0, 154.5, 163.0, 171.5, 180.0, 188.5, 198.2, 206.2, 214.0, 222.0, 229.2, 231.7, 233.4, 235.0, 236.4)",
 "COLS_B": "COLS_B = (31.7, 34.0, 36.7, 39.9, 43.4, 47.0, 51.0, 55.0, 59.0, 63.0, 67.0, 71.0, 75.5, 80.7, 86.0, 91.5, 97.0, 103.0, 109.0, 118.5, 128.0, 137.0, 146.0, 154.5, 163.0, 171.5, 180.0, 188.5, 198.2, 206.2, 214.0, 222.0, 229.2, 231.7, 233.4, 235.0, 236.4)"},
 essai=essai)
