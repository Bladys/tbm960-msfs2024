# -*- coding: utf-8 -*-
"""rubans.py : ajout de la pose des bandes sur la maille meme d'une tole (peau de l'aile, volet, winglet, gouvernes) ; pieces_aile_peau.py l'utilise."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
from remplace import remplace
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
AJOUT = '''

# ================================================================== bandes posees sur la MAILLE d'une tole deja construite, dont les UV sont la carte de la surface (T.tole, ou tout objet fait de meme)
def faces_carte(o, tri=None):
    """triangles d'un objet : coordonnees de la carte (n, 3, 2) et points (n, 3, 3) dans H, en pouces. tri(U) rend (U remis en place, garde) quand l'image est coupee en plusieurs ilots ou contient aussi des chants"""
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); T_, L = np.zeros(3 * n, int), np.zeros(3 * n, int); me.loop_triangles.foreach_get("vertices", T_); me.loop_triangles.foreach_get("loops", L); U = np.zeros(2 * len(me.loops), np.float32); me.uv_layers[0].data.foreach_get("uv", U); U = U.reshape(-1, 2)[L.reshape(-1, 3)].astype(float); X = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); X = np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1)[T_.reshape(-1, 3)] / .0254
    U, g = tri(U) if tri else (U, np.abs(U).max((1, 2)) < 1000); return U[g], X[g]


def sur_tole(faces, P):
    """points de la maille (faces_carte) aux places P (n, 2) de la carte ; arret si une place est hors de la tole"""
    U, X = faces; P = np.asarray(P, float); a, e1, e2 = U[:, 0], U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; d = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; d = np.where(np.abs(d) < 1e-12, 1e-12, d); R = np.zeros((len(P), 3))
    for k in range(0, len(P), 500):
        w = P[k:k + 500, None] - a[None]; b1, b2 = (w[..., 0] * e2[:, 1] - w[..., 1] * e2[:, 0]) / d, (e1[:, 0] * w[..., 1] - e1[:, 1] * w[..., 0]) / d; m = np.minimum(np.minimum(b1, b2), 1 - b1 - b2); j = m.argmax(1); i = np.arange(len(j))
        if m[i, j].min() < -.02: z = int(m[i, j].argmin()); raise ValueError("bande hors de la tole vers %.2f, %.2f" % tuple(P[k + z]))
        s, t = b1[i, j][:, None], b2[i, j][:, None]; R[k:k + 500] = X[j, 0] * (1 - s - t) + X[j, 1] * s + X[j, 2] * t
    return R


_GR = np.array([(s, t) for s in (0, .25, .5, .75, 1) for t in (0, .5, 1)])
def pose(nom, faces, carte, lignes, vis=(), leve=.005):
    """joints, rivets et vis de la planche TOLE poses sur la maille meme de la tole (faces_carte) : coins a leve au-dessus d'elle, et plus haut juste ce qu'il faut la ou une arete de la maille passe sous la bande ; normales de la surface lisse (carte.normale(P), P (n, 2)). lignes : [(points (n, 2) de la carte, bande, ferme)] ; vis : [(points (n, 2), bande)], un motif isole par point. Rend un objet pret pour pieces() (atlas = lettre de la bande, niv=2, ouvert=1)"""
    import tolerie as T
    V, F, NC, UV, M = [], [], [], [], []

    def exces(Q):      # Q (n, 4, 2) : combien la maille depasse le quadrilatere tendu entre ses coins
        w = np.stack([(1 - _GR[:, 0]) * (1 - _GR[:, 1]), _GR[:, 0] * (1 - _GR[:, 1]), _GR[:, 0] * _GR[:, 1], (1 - _GR[:, 0]) * _GR[:, 1]], 1); X = sur_tole(faces, Q.reshape(-1, 2)).reshape(-1, 4, 3); P = sur_tole(faces, np.einsum("gk,nkc->ngc", w, Q).reshape(-1, 2)).reshape(len(Q), -1, 3); n = carte.normale(Q.mean(1)); return np.maximum(((P - np.einsum("gk,nkc->ngc", w, X)) * n[:, None]).sum(2).max(1), 0)

    def met(Q, S, H, fin):      # Q (n, 4, 2), S (n, 4, 2) image, H (n, 4) hauteurs
        X = sur_tole(faces, Q.reshape(-1, 2)); n = carte.normale(Q.reshape(-1, 2)); X = (X + H.reshape(-1, 1) * n).reshape(-1, 4, 3); n = n.reshape(-1, 4, 3)
        for x, m, s in zip(X, n, S):
            o = [0, 1, 2, 3] if np.cross(x[1] - x[0], x[3] - x[0]) @ m[0] > 0 else [3, 2, 1, 0]; k = len(V); V.extend(x[o]); F.append((k, k + 1, k + 2, k + 3)); NC.extend(m[o]); UV.extend(np.asarray(s)[o]); M.append(fin)
    for C, b, ferme in lignes:
        C = np.asarray(C, float); g = B[b]; h = g["haut_mm"] / 50.8
        for tour in range(5):
            W = T._dehors(C, ferme) * h; n = len(C); a = np.arange(n if ferme else n - 1); k = (a + 1) % n; Q = np.stack([C[a] - W[a], C[k] - W[k], C[k] + W[k], C[a] + W[a]], 1); e = exces(Q); z = np.nonzero(e > .006)[0]
            if ferme or not len(z) or tour == 4: break
            C = np.insert(C, z + 1, .5 * (C[z] + C[z + 1]), axis=0)
        l = T.longueur(C, ferme) * 25.4 / g["tuile_mm"]; m = g.get("motifs", 32); l = l * (max(1, round(l[-1] * m)) / m / l[-1]) if ferme else l; H = np.zeros(n); np.maximum.at(H, a, e); np.maximum.at(H, k, e); H = leve + H; u0, u1 = l[a], l[a + 1]; v0, v1 = np.full(len(a), g["v0"]), np.full(len(a), g["v1"]); met(Q, np.stack([np.stack([u0, v0], 1), np.stack([u1, v0], 1), np.stack([u1, v1], 1), np.stack([u0, v1], 1)], 1), np.stack([H[a], H[k], H[k], H[a]], 1), FIN[g["lettre"]])
    for C, b in vis:
        g = B[b]; C = np.asarray(C, float); i = np.arange(len(C)); h = g["haut_mm"] / 50.8; pas = 1.0 / g["motifs"]; du = g["haut_mm"] / 2 / g["tuile_mm"]; t = np.radians(i * 137.5); x, y = np.stack([np.cos(t), np.sin(t)], 1) * h, np.stack([-np.sin(t), np.cos(t)], 1) * h; u = (i % g["motifs"] + .5) * pas; Q = np.stack([C - x - y, C + x - y, C + x + y, C - x + y], 1); v0, v1 = np.full(len(C), g["v0"]), np.full(len(C), g["v1"]); met(Q, np.stack([np.stack([u - du, v0], 1), np.stack([u + du, v0], 1), np.stack([u + du, v1], 1), np.stack([u - du, v1], 1)], 1), np.repeat((leve + exces(Q))[:, None], 4, 1), FIN[g["lettre"]])
    o = T._objet(nom, np.array(V), F, np.array(NC), np.array(UV), M); o["ouvert"] = 1; return o
'''
p = R + "/commun/rubans.py"; s = open(p, encoding="utf-8").read(); fin = s.rstrip("\r\n").split("\n")[-1]
if "def faces_carte(" not in s: remplace(p, [(fin, fin + AJOUT.rstrip("\n"))], essai)
change(R + "/aile/pieces_aile_peau.py", neufs={"faces_carte": '''def faces_carte(o, j):
    """triangles de la face visible d'une peau, dans la carte et dans H (RB.faces_carte) ; j : abscisse ou coupe_uv a decale l'ilot"""
    def tri(U): U[U[..., 0].mean(1) < -j - 200, :, 0] += 400.0; return U, np.abs(U).max((1, 2)) < 1000
    return RB.faces_carte(o, tri)
''', "sur_tole": "", "_GR": "", "bandes": ""}, textes=[('p=bandes(nom, pe["h" if e > 0 else "b"], lig, vis)', 'p=RB.pose(nom, pe["h" if e > 0 else "b"], PEAU, lig, vis)')], essai=essai)
