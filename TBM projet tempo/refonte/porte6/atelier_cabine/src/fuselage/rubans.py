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
