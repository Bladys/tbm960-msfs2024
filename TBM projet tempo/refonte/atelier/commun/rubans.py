# -*- coding: utf-8 -*-
"""Pose des bandes raccordables (planche commun/bandes) : coutures, sangles, joints de porte, charnieres a piano, passepoils, rangs de rivets.

  ruban(P, N, "joint_perfore", section=demi_rond(.52), ferme=True)      # Piece : bande qui suit la ligne P (pouces, repere H), N = normale de la surface en chaque point ou une seule
  sur_maillage(objet, P)                                                # ligne P plaquee sur un objet deja construit : rend (P, N)
  dict_ruban("SIEGE_COUTURE_1", "FUSELAGE", ruban(...), "couture_claire", "Couture de l'assise")      # pret pour pieces() : bonne planche et bon dernier niveau
  pastille([(p, n), ...], "vis_doree")                                  # tetes de vis ou rivets isoles, en decalcomanie
Toles peintes (planche commun/tole) : joint_tole, mastic_peint, vis_peinte_4, vis_peinte_8, rivets_peau_16, _19, _28 (lettre H : relief seul, la couleur est celle de la peinture dessous) ; joint_noir (lettre N). A plaquer sur la peau avec sur_maillage et leve=.004.
Les UV sont posees ici et ne passent jamais par le rangement des planches. Longueur le long de la bande = longueur reelle : le pas des points et des trous est le vrai, partout.
Bandes : lisere (ruban de 5 mm entre deux rangs de points), couture_lisere, couture_claire, couture_claire_double, couture_sombre, rivets, vis_doree, vis_inox (transparentes, planche U) ; sangle_sombre, sangle_claire, joint_perfore, joint_lisse, charniere, passepoil_sombre, passepoil_clair, metal_brosse, antiderapant, bord_moquette, tresse (opaques, planche R)."""
import json, math, os
import numpy as np
from geo import Piece

ICI = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(os.path.join(ICI, "bandes.json"), encoding="utf-8")); _T = os.path.join(ICI, "tole.json"); B.update(json.load(open(_T, encoding="utf-8")) if os.path.exists(_T) else {}); FIN = dict(H="tole", N="tole_noire"); MM = 1 / 25.4


def _n(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def longueurs(P, ferme=False):
    Q = np.vstack([P, P[:1]]) if ferme else P; return np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]


def repartit(P, pas, ferme=False):
    """meme ligne, points a intervalles egaux d'au plus `pas` pouces."""
    P = np.asarray(P, float); Q = np.vstack([P, P[:1]]) if ferme else P; L = longueurs(P, ferme); k = max(2, int(math.ceil(L[-1] / pas))); s = np.linspace(0, L[-1], k + 1); s = s[:-1] if ferme else s; return np.stack([np.interp(s, L, Q[:, i]) for i in range(P.shape[1])], 1)


def plat(l, n=1): return [(x, 0.0) for x in np.linspace(-l / 2, l / 2, n + 1)]
def bombe(l, h, n=6): return [(x, h * (1 - (2 * x / l) ** 2)) for x in np.linspace(-l / 2, l / 2, n + 1)]
def demi_rond(r, n=8, a=180.0): return [(-r * math.cos(t), r * math.sin(t)) for t in np.radians(np.linspace(90 - a / 2, 90 + a / 2, n + 1))]


def ruban(P, N, bande, section=None, largeur=None, ferme=False, u0=0.0, leve=0.0, fin=None):
    """section : [(x en travers, h suivant la normale), ...] en pouces, de gauche a droite quand on avance le long de P, la normale vers soi ; par defaut une bande plate de la vraie largeur. leve : decollement (.004 pour une couture posee sur un cuir)."""
    b = B[bande]; haut = b["haut_mm"] * MM; P = np.asarray(P, float); m = len(P); N = np.broadcast_to(np.asarray(N, float), P.shape); S = np.array(section if section is not None else plat(largeur or haut), float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]
    if d[-1] > haut * 1.02: raise SystemExit("ruban %s : la section developpe %.2f mm, la bande n'en couvre que %.2f" % (bande, d[-1] / MM, b["haut_mm"]))
    G, D = (np.roll(P, 1, 0), np.roll(P, -1, 0)) if ferme else (np.vstack([P[:1], P[:-1]]), np.vstack([P[1:], P[-1:]])); a, c = _n(P - G), _n(D - P)
    if not ferme: a[0], c[-1] = c[0], a[-1]
    T = _n(a + c); N = _n(N - (N * T).sum(1, keepdims=True) * T); E = np.cross(N, T); k = 1 / np.maximum((T * c).sum(1), .6)      # onglet : la largeur reste vraie dans les angles
    V = (P[:, None] + (N[:, None] * (S[None, :, 1:2] + leve)) + E[:, None] * S[None, :, :1] * k[:, None, None]).reshape(-1, 3); L = longueurs(P, ferme) / MM / b["tuile_mm"]; q = b.get("motifs", 32); L = L * (max(1, round(L[-1] * q)) / q / L[-1]) if ferme else L; v = b["v0"] + (b["v1"] - b["v0"]) * np.clip(.5 + (d - d[-1] / 2) / haut, 0, 1); n = len(S); F, UV = [], []
    for i in range(m if ferme else m - 1):
        j = (i + 1) % m; x0, x1 = u0 + L[i], u0 + L[i + 1]
        for t in range(n - 1): F.append((i * n + t, j * n + t, j * n + t + 1, i * n + t + 1)); UV.append([(x0, v[t]), (x1, v[t]), (x1, v[t + 1]), (x0, v[t + 1])])
    p = Piece().ajoute(V, F, UV, fin or FIN.get(b.get("lettre")) or ("couture" if b["decal"] else "bande")); p.sens = True; return p


def pastille(poses, bande, cote=None, leve=.003):
    """[(point, normale) ou (point, normale, tour en degres)] : un motif isole par pose (tete de vis, rivet)."""
    b = B[bande]; pas = b["tuile_mm"] / b["motifs"]; c = (cote or b["haut_mm"]) / 2; V, F, UV = [], [], []; dv = (b["v1"] - b["v0"]) * c / b["haut_mm"]; vm = (b["v0"] + b["v1"]) / 2
    for i, q in enumerate(poses):
        p, n = np.asarray(q[0], float), _n(np.asarray(q[1], float)); x = np.array([0, 0, 1.0]) if abs(n[2]) < .9 else np.array([1.0, 0, 0]); x = _n(x - (x @ n) * n); y = np.cross(n, x); t = math.radians(q[2] if len(q) > 2 else (i * 137.5) % 360); x, y = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t); u = ((i % b["motifs"]) + .5) * pas / b["tuile_mm"]; du = c / b["tuile_mm"]; o = len(V); p = p + n * leve
        V += [p - (x + y) * c * MM, p + (x - y) * c * MM, p + (x + y) * c * MM, p - (x - y) * c * MM]; F.append((o, o + 1, o + 2, o + 3)); UV.append([(u - du, vm - dv), (u + du, vm - dv), (u + du, vm + dv), (u - du, vm + dv)])
    r = Piece().ajoute(np.array(V), F, UV, FIN.get(b.get("lettre")) or "couture"); r.sens = True; return r


def sur_maillage(o, P, pas=None, ferme=False, dehors=None):
    """plaque la ligne P sur l'objet Blender o (deja en metres) ; rend (points, normales) dans H. dehors : direction qui dit de quel cote est la face visible."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    IN = .0254; P = repartit(P, pas, ferme) if pas else np.asarray(P, float); me = o.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) / IN; H = np.c_[co[:, 0], co[:, 2], -co[:, 1]]; t = BVHTree.FromPolygons(H.tolist(), [tuple(f.vertices) for f in me.polygons]); Q, N = [], []
    for p in P: q, n, _, _ = t.find_nearest(Vector(p)); Q.append(q); N.append(n)
    Q, N = np.array(Q), np.array(N)
    if dehors is not None: N[(N @ np.asarray(dehors, float)) < 0] *= -1
    M = N + (np.roll(N, 1, 0) + np.roll(N, -1, 0)) * .5 if ferme else N + .5 * (np.vstack([N[:1], N[:-1]]) + np.vstack([N[1:], N[-1:]])); return Q, _n(M)


def dict_ruban(nom, os_, p, bande, libelle, ref="", **k):
    """entree prete pour pieces()."""
    d = dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, atlas=B[bande].get("lettre") or ("U" if B[bande]["decal"] else "R"), eclate=(0, 0, 0)); d.update(k); d.setdefault("niv", 2) if B[bande]["decal"] else None; return d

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
def tete_croix(d, fin="vis_peinte", h=.012, n=10, bas=.02, fond="fond_vis", pf=None):
    """tete de vis cruciforme, face a z = h, dessous ouvert a z = -bas (dans la tole) : 3 n + 24 triangles ; l'empreinte est un vrai creux qui descend en pointe. En pouces ; a semer avec T.seme(v, T.reperes(...)), objet a declarer ouvert"""
    from geo import tessellate_polygon
    from mathutils import Vector
    r = d / 2; t = np.linspace(0, 2 * math.pi, n, endpoint=False); C = np.stack([np.cos(t), np.sin(t)], 1); l, w = .58 * r, .17 * r; v = 1.12 * w; X = np.array([(l, -w), (l, w), (v, v), (w, l), (-w, l), (-v, v), (-l, w), (-l, -w), (-v, -v), (-w, -l), (w, -l), (v, -v)]); I = C * r * .94
    V = [(x, y, h) for x, y in I] + [(x, y, h) for x, y in X[::-1]] + [(x, y, -bas) for x, y in C * r] + [(0, 0, h - (pf or .32 * r))]; F, U = [], []; q = [a[:2] for a in V]
    for f in tessellate_polygon([[Vector((x, y, 0)) for x, y in I], [Vector((x, y, 0)) for x, y in X[::-1]]]):
        a, b, c = (q[i] for i in f); s = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(s) > 1e-12: f = f if s > 0 else f[::-1]; F.append(tuple(f)); U.append([q[i] for i in f])
    for i in range(n): j = (i + 1) % n; F.append((n + 12 + i, n + 12 + j, j, i)); x0, x1 = 5 + t[i] * r, 5 + (t[i] + 2 * math.pi / n) * r; U.append([(x0, 0), (x1, 0), (x1, h + bas), (x0, h + bas)])
    k = len(F)
    for i in range(12): j = (i + 1) % 12; F.append((n + j, n + i, 2 * n + 12)); U.append([(q[n + j][0] + 7, q[n + j][1]), (q[n + i][0] + 7, q[n + i][1]), (7.0, 0.0)])
    z = Piece().ajoute(np.array(V, float), F, U, [fin] * k + [fond] * 12); z.sens = True; return z
