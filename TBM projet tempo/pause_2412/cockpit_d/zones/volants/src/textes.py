# -*- coding: utf-8 -*-
"""Gravures des deux volants : lettres posees une a une sur les cones, les platines et la peau."""
import json, math
import numpy as np
from atelier import *
import gravures as G, repere as R
from cotes import *
CH = {**dict(A=.722, B=.722, C=.722, D=.722, E=.667, F=.611, G=.778, H=.722, I=.278, K=.722, L=.611, M=.833, N=.722, O=.778, P=.667, R=.722, S=.667, T=.611, U=.722, W=.944, Y=.667), "/": .278, "2": .556}      # chasses d'Arial gras (part du corps) ; les photos du 960 montrent cette largeur sur les platines
def chasse(c, h, style): return CH[c] * h / .716 * (1. if "large" in style else .82)
def peau_basse(k):
    """triangles de la forme basse du volant (mm, repere local) : dans Blender la vraie maille, sinon celle de l'essai a sec"""
    from construit import Ml, Vd
    n = "VOL_001" if k > 0 else "VOL_012"
    try:
        import bpy
        o = bpy.data.objects[n]; me = o.data; me.calc_loop_triangles(); v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", v); W = np.array(o.matrix_world); v = v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; t = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); v = R.blender_vers_h(v); I = np.linalg.inv(np.asarray(Ml[k], float)); v = v @ I[:3, :3].T + I[:3, 3]; return v[t.reshape(-1, 3)]
    except Exception:
        import pickle
        v, F = pickle.load(open(Vd + "travail/sec.pkl", "rb"))[("BAS", "VOL_001")][:2]; v = np.asarray(v, float); t = np.array([(v[f[0]], v[f[i]], v[f[i + 1]]) for f in F for i in range(1, len(f) - 1)]) * [k, 1, 1]; return t[:, ::k]
MESURES = []
def cale(T, o, x, z, l, h):
    """repose une lettre (largeur l, hauteur h) a plat sur les triangles T de la forme basse : aucun coin ne passe dessous"""
    y = np.cross(z, x); c = T.mean(1); q = T[np.linalg.norm(c - o, axis=1) < 16]; A, B, C = q[:, 0], q[:, 1], q[:, 2]; n = np.cross(B - A, C - A); g = n @ z > 0; A, B, C, n = A[g], B[g], C[g], n[g]; P, H = [], []
    for u in np.linspace(-l / 2, l / 2, 5):
        for w in np.linspace(-h / 2, h / 2, 5):
            p = o + u * x + w * y; t = ((A - p) * n).sum(1) / (n @ z); X = p + t[:, None] * z; d = [(np.cross(b - a, X - a) * n).sum(1) >= -1e-6 * (n * n).sum(1) for a, b in ((A, B), (B, C), (C, A))]; m = d[0] & d[1] & d[2] & (np.abs(t) < 3)
            if m.any(): P.append((u, w, 1.)); H.append(t[m][np.abs(t[m]).argmin()])
    if len(P) < 6: print("lettre sans peau dessous", o.round(1)); return o, x, z
    P, H = np.array(P), np.array(H); (a, b, c0), *_ = np.linalg.lstsq(P, H, rcond=None); r = H - P @ [a, b, c0]; z2 = z - a * x - b * y; z2 /= np.linalg.norm(z2); x2 = x + a * z; x2 -= (x2 @ z2) * z2; x2 /= np.linalg.norm(x2); MESURES.append((float(H.min()), float(H.max()), float(r.max()))); return o + z * (c0 + float(r.max())), x2, z2
def lot():
    from construit import loc, Ml, Vd, tr
    g = G.Lot("volants")
    def lettre(M, o, x, y, z, t, h, v, style):
        """une lettre dans un repere donne par ses axes (dans le repere de M)"""
        L = np.eye(4); L[:3, 0], L[:3, 1], L[:3, 2], L[:3, 3] = x, y, z, o; g.texte(M @ L, 0, 0, t, h, style=style, noeud=v, n=.05, nuit=False)
    def arc(M, txt, h, r, z, pente, milieu, v, bas=False, style="large_gras", espace=.0):
        """texte en arc : milieu en degres (0 en haut, horaire) ; bas : lu a l'endroit sous le centre. pente : descente du cone vers l'exterieur"""
        w = [chasse(c, h, style) if c != " " else h * .36 for c in txt]; W = sum(w) + espace * (len(txt) - 1); s = -W / 2; p = math.radians(pente)
        for c, l in zip(txt, w):
            m = s + l / 2; s += l + espace
            if c == " ": continue
            a = math.radians(milieu) + (-m / r if bas else m / r); d = np.array([math.sin(a), math.cos(a), 0]); t = np.array([math.cos(a), -math.sin(a), 0]); e = d * math.cos(p) - np.array([0, 0, 1.]) * math.sin(p); nz = d * math.sin(p) + np.array([0, 0, 1.]) * math.cos(p); lettre(M, d * r + np.array([0, 0, z]), -t if bas else t, -e if bas else e, nz, c, h, v, style)
    for k, v in ((1, "VOL_001"), (-1, "VOL_012")):
        f = lambda pl, s: Ml[k] @ loc(pl[0] * [k * s, 1, 1], pl[1] * np.array([k * s, 1, 1])); co = lambda r: 1.0 + (10.6 - r) / 3.25 * 1.6          # hauteur du cone au rayon r
        M = f(DISC, 1); arc(M, "AP / TRIM", 1.9, 8.6, co(8.6), 26.2, 0, v); arc(M, "DISC", 2.0, 8.75, co(8.75), 26.2, 180, v, True)
        arc(f(CHECK, -1), "CHECK", 2.35, 8.8, co(8.8), 26.2, 0, v); arc(f(DISC, -1), "IDENT", 2.1, 8.8, co(8.8), 26.2, 0, v)
        arc(f(CWS, 1), "CWS", 2.3, 6.4, .62, 0, 0, v); arc(f(CWS, -1), "TIMER", 2.45, 6.5, .62, 0, 0, v, espace=.08)
        M = f(TRIM, 1); arc(M, "NOSE DOWN", 1.85, 13.5, .9, 0, 0, v, style="gras", espace=.05); arc(M, "NOSE UP", 1.85, 13.5, .9, 0, 180, v, True, style="gras", espace=.05)
        for s, t in ((-1, "L"), (1, "R")):
            for c, a in (("Y", 266), (t, 254)): q = math.radians(a if s < 0 else 360 - a); g.texte(M @ tr(13.5 * math.sin(q), 13.5 * math.cos(q), .9), 0, 0, c, 1.9, style="gras", noeud=v, n=.05, nuit=False)
        E = json.load(open(Vd + "travail/etiquettes.json"))
        PB = peau_basse(k)
        for nom in ("COM2", "PTT"):
            L = [(np.array(l["o"]), np.array(l["x"]), np.array(l["z"]), l["t"]) for l in E[nom]["lettres" if (k > 0) == (nom == "COM2") else "droite"]]          # sommet des lettres toujours cote nez : lu vers le haut a gauche du moyeu, vers le bas a droite
            if nom == "PTT": L = [(o * [-1, 1, 1], x * [-1, 1, 1], z * [-1, 1, 1], t) for o, x, z, t in L]
            for o, x, z, t in L:
                o, x, z = cale(PB, o, x, z, chasse(t, E[nom]["h"], "gras"), E[nom]["h"]); lettre(Ml[k], o, x, np.cross(z, x), z, t, E[nom]["h"], v, "gras")
        F = E["COM2"]["fleche"]; P_ = [(np.array(q["o"]) * [k, 1, 1], np.array(q["x"]) * [k, 1, 1], np.array(q["z"]) * [k, 1, 1]) for q in F]
        for i in (0, 2, 4, 6, 8):                           # double fleche decoupee en cinq morceaux courts
            o, x, z = cale(PB, *P_[i], 1.6, 1.7 if i in (0, 8) else .4); L_ = np.eye(4); L_[:3, 0], L_[:3, 1], L_[:3, 2], L_[:3, 3] = x, np.cross(z, x), z, o; tr_ = [dict(poly=[(-.95 if i else -.95, 0), (.75, .85), (.75, -.85)] if i == 0 else [(.95, 0), (-.75, -.85), (-.75, .85)], couleur="blanc")] if i in (0, 8) else [dict(poly=[(-.78, -.16), (.78, -.16), (.78, .16), (-.78, .16)], couleur="blanc")]; g.dessin(Ml[k] @ L_, 0, 0, tr_, noeud=v, n=.05, nuit=False)
    if MESURES: m = np.array(MESURES); print("etiquettes sur la peau : ecart avant calage %.2f a %.2f mm ; lettre la plus soulevee %.2f mm" % (m[:, 0].min(), m[:, 1].max(), m[:, 2].max()))
    return g
