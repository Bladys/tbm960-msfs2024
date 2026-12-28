# -*- coding: utf-8 -*-
"""convertit.py plafond|plafond_haut|coque|mouvements  [ecrit]   (28/12/2026) : passe les pieces du panneau superieur du montage en biais (BombeAncienne) au montage d'equerre (Bombe).
Repart TOUJOURS des sauvegardes de retours_copie8/sauve : relancable sans cumuler. Chaque piece tourne en bloc autour de son ancrage ; la tole suit la grille, ses trous restent a l'equerre de leurs pieces ; la coque suit le bord du panneau, voir deplace()."""
import sys, os, json, math, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0] = [T + "cockpit_d/socle"]; import repere as R
D = T + "refonte/retours_copie8/"; A, N = R.BombeAncienne(), R.PLANS["superieur"]; MM = R.MM
SUP = {1: (268.5, 32.1), 2: (236.6, 33.6), 3: (206.7, 34.4), 4: (191.4, 34.4), 5: (176.1, 34.4), 6: (140.8, 34.5), 7: (108.2, 34.4), 8: (92.9, 34.4), 9: (70.6, 49.9), 10: (55.6, 49.9), 12: (19.6, 27.6), 13: (-14.1, 27.6), 14: (-71.6, 30.6), 16: (-87.4, 32.4), 17: (-115.0, 31.4), 18: (-130.4, 32.7), 19: (-146.3, 32.7), 20: (-172.9, 32.6), 21: (-209.6, 31.8)}
ELT, BARRE = (-250.6, 29.3), (-.8, 14.5)


def ancre(nom):
    """(arc, s) de l'ancrage de la piece, ou None si elle n'est pas sur la tole"""
    if nom.startswith("SUP_ELT"): return ELT
    if not (nom.startswith("SUP_") and nom[4:7].isdigit()): return None
    k = int(nom[4:7]); return ELT if k in (22, 23) else BARRE if k == 11 else SUP[14] if k == 15 else SUP.get(k)


def T_(anc): return N.M(-anc[0], anc[1]) @ np.linalg.inv(A.M(-anc[0], anc[1]))
def app(M, P): return np.asarray(P) @ M[:3, :3].T + M[:3, 3]
def mp(P): return N.p(*A.uv(P))                                                       # la grille : memes (u, v, n)


def bl():
    import bpy; return bpy
def lit(me): V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", V); return R.h_depuis_blender(V.reshape(-1, 3)) if hasattr(R, "h_depuis_blender") else np.stack([V[0::3], V[2::3], -V[1::3]], 1) / .0254
def met(me, H): me.vertices.foreach_set("co", R.h_vers_blender(H).astype(np.float32).ravel()); me.update()


def pieces(src, dst, ecrit):
    bpy = bl(); bpy.ops.wm.open_mainfile(filepath=src, load_ui=False); C = np.array(R.B4, float); from mathutils import Matrix; n = 0; pire = 0
    for o in list(bpy.data.objects):
        if o.type != "MESH": continue
        if o.name.endswith("_GRAVURES"): continue                                     # refaites a l'export depuis gravures.json
        if o.name.startswith("SUP_PANNEAU"): panneau(o); continue
        if o.name.startswith("SUP_FONDS"): H = lit(o.data); met(o.data, np.array([mp(p) for p in H])); continue
        a = ancre(o.name)
        if a is None: continue
        TB = C @ T_(a) @ np.linalg.inv(C); M0 = np.array(o.matrix_world); M1 = TB @ M0; M1[:3, :3] /= np.linalg.norm(M1[:3, :3], axis=0) / np.linalg.norm(M0[:3, :3], axis=0); o.matrix_world = Matrix(M1); pire = max(pire, float(np.linalg.norm(M1[:3, 3] - M0[:3, 3]) * 1000)); n += 1
    print("BILAN", os.path.basename(src), n, "pieces tournees, origine deplacee de", round(pire, 2), "mm au plus")
    if ecrit: bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True); print("BILAN ecrit", dst)


def panneau(o):
    """bord des trous : en bloc avec la piece qui les occupe ; le reste : la grille"""
    me = o.data; H = lit(me); Q = np.array([mp(p) for p in H]); L = [(SUP[k], 4.5, 4.5, 1) for k in (1, 9, 10, 16, 18, 19)] + [(SUP[k], 6.4, 9.6, 0) for k in (3, 4, 5, 7, 8)] + [(ELT, 14.0, 23.0, 0)] + [((s * 41.2 - .8, 29.9), 4.0, 14.0, 2) for s in (1, -1)]; pris = 0
    for a, hx, hy, g in L:
        q = app(np.linalg.inv(A.M(-a[0], a[1])), H)
        if g == 1: i = np.abs(np.hypot(q[:, 0], q[:, 1]) - hx) < .5
        elif g == 0: i = (np.maximum(np.abs(q[:, 0]) - hx, np.abs(q[:, 1]) - hy) < .4) & (np.minimum(hx - np.abs(q[:, 0]), hy - np.abs(q[:, 1])) < .4)
        else: i = np.abs(np.hypot(q[:, 0], np.maximum(np.abs(q[:, 1]) - 10, 0)) - 4.0) < .6
        i &= np.abs(q[:, 2]) < 4; Q[i] = app(T_(BARRE if g == 2 else a), H[i]); pris += int(i.sum()); assert i.sum() >= 4, (a, i.sum())
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); u0 = np.array([A.uv(p) for p in H]); u1 = np.array([N.uv(p) for p in Q]); ar = lambda u: np.cross(u[t[:, 1], :2] - u[t[:, 0], :2], u[t[:, 2], :2] - u[t[:, 0], :2]); a0, a1 = ar(u0), ar(u1)
    print("BILAN tole :", len(H), "points dont", pris, "au bord des trous ; triangles", len(t), "retournes", int((a0 * a1 < 0).sum()), "aire min mm2", round(float(np.abs(a1).min()), 2), "hors tole au plus", round(float(np.abs(u1[:, 2]).max()), 3)); met(me, Q)


def uv_vite(P):
    """BombeAncienne.uv pour beaucoup de points a la fois (axe v commun)"""
    P = np.asarray(P, float); u = -np.interp(P[:, 0], A._X, A._A)
    for k in range(5):
        x = np.interp(-u, A._A, A._X); d = np.stack([np.ones_like(x), -2 * .00883 * x, -2 * .01798 * x], 1); d -= (d @ A.v)[:, None] * A.v; d /= np.linalg.norm(d, axis=1)[:, None]; r = P - np.stack([x, 30.209 - .00883 * x * x, -130.913 - .01798 * x * x], 1)
        if k < 4: u = u - (r * d).sum(1) / MM
    return np.stack([u, r @ A.v / MM, (r * np.cross(-d, A.v)).sum(1) / MM], 1)


def deplace(H, g):
    """points de la coque g : suivent le bord du panneau. Le glissement s'eteint avant les trous des pieces voisines (molettes a 12 mm du bord, liseuses a 42 mm), plus loin aux deux bouts ou il n'y a rien"""
    Q = H.copy(); u, v, n = uv_vite(H[g]).T; U = np.linspace(-290, 290, 581); DV = np.array([N.axes(x, 0)[1] - A.v for x in U]) * MM; k = np.abs(u); e0 = np.interp(k, [90, 130], [3, 14]); e1 = np.interp(k, [0, 90, 130, 245, 285], [14, 14, 42, 42, 110])
    e = np.hypot(np.maximum(np.maximum(-284.7 - u, u - 284.7), 0), np.maximum(np.maximum(-3.4 - v, v - 60.8), 0)); w = np.clip((e - e0) / (e1 - e0), 0, 1); w = 1 - w * w * (3 - 2 * w); uc = np.clip(u, -290, 290); D_ = np.stack([np.interp(uc, U, DV[:, c]) for c in range(3)], 1) * np.clip(v, -3.4, 57.5)[:, None] * w[:, None]; Q[g] += D_; return Q, D_, w


def bord_libre(me, H):
    """points (pas 2 mm) du bord exterieur de la coque : la plus grande boucle de bord ; il touche les habillages voisins et ne doit pas bouger"""
    _, w = np.unique(np.round(H * 2e3).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); P = np.zeros((w.max() + 1, 3)); P[w] = H; E = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", E); L = np.zeros(len(me.loops), int); me.loops.foreach_get("edge_index", L); n = np.bincount(L, minlength=len(me.edges)); e = np.sort(w[E.reshape(-1, 2)], 1); k, inv = np.unique(e, axis=0, return_inverse=True); c = np.bincount(inv.ravel(), weights=n); b = k[(c == 1) & (k[:, 0] != k[:, 1])]
    p = {int(x): int(x) for x in np.unique(b)}
    def tete(x):
        while p[x] != x: p[x] = p[p[x]]; x = p[x]
        return x
    for i, j in b.tolist(): p[tete(i)] = tete(j)
    h = np.array([tete(i) for i in b[:, 0].tolist()]); T_ = [(float(np.ptp(P[b[h == u]].reshape(-1, 3), axis=0).sum()), u) for u in np.unique(h)]; q = b[h == max(T_)[1]]; S = [P[i] + (P[j] - P[i]) * s for i, j in q for s in np.linspace(0, 1, max(2, int(np.linalg.norm(P[j] - P[i]) / MM / 2) + 1))]; print("BILAN bord libre :", len(q), "aretes sur", len(b), "boucles", len(T_), "etendue po", np.ptp(np.array(S), axis=0).round(1).tolist()); return np.array(S)


def coque(src, dst, ecrit):
    bpy = bl(); bpy.ops.wm.open_mainfile(filepath=src, load_ui=False)
    for nom in [o.name for o in bpy.data.objects if o.type == "MESH" and o.name.split("__")[0] == "COQ_PLAFOND"]:
        o = bpy.data.objects[nom]; assert np.allclose(np.array(o.matrix_world), np.eye(4)); me = o.data; H = lit(me); g = np.flatnonzero((abs(H[:, 0]) < 14) & (H[:, 1] > 26) & (H[:, 2] < -126) & (H[:, 2] > -140)); Q, D_, w = deplace(H, g); S = bord_libre(me, H); S = S[(abs(S[:, 0]) < 17) & (S[:, 1] > 24) & (S[:, 2] < -122) & (S[:, 2] > -144)]; d = np.concatenate([np.sqrt(((H[g][i:i + 4000, None] - S[None]) ** 2).sum(2)).min(1) for i in range(0, len(g), 4000)]) / MM; z = np.clip(d / 38, 0, 1); z = z * z * (3 - 2 * z); print("BILAN bord du panneau a", round(float(d[w > .999].min()), 1), "mm du bord libre ; suivi du panneau perdu au plus", round(float((np.linalg.norm(D_, axis=1) * (1 - z))[w > .999].max() / MM), 2), "mm"); D_ = D_ * z[:, None]; w = w * z; Q = H.copy(); Q[g] += D_; m = float(np.linalg.norm(D_, axis=1).max() / MM); k = int((w > 0).sum())
        me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); f = lambda P: np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); n0, n1 = f(H), f(Q); c = (n0 * n1).sum(1) / np.maximum(np.linalg.norm(n0, axis=1) * np.linalg.norm(n1, axis=1), 1e-12); gr = np.linalg.norm(n0, axis=1) * 645.16 / 2 > .05
        print("BILAN", nom, k, "points deplaces, au plus", round(m, 2), "mm ; faces tournees de plus de 15 deg :", int((c[gr] < .966).sum()), "retournees :", int((c[gr] < 0).sum())); met(me, Q)
    if ecrit: bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True); print("BILAN ecrit", dst)


def mouvements(ecrit):
    f = "plafond/sortie/mouvements.json"; L = json.load(open(D + "sauve/" + f, encoding="utf-8")); n = 0
    for m in L:
        a = ancre(m["noeud"])
        if a is None: continue
        M = T_(a); m["axe"] = [round(float(x), 6) for x in M[:3, :3] @ np.array(m["axe"], float)]; m["pivot"] = [round(float(x), 5) for x in app(M, np.array(m["pivot"], float))]; n += 1
    print("BILAN mouvements", n, "sur", len(L))
    if ecrit: g = T + "cockpit_d/zones/" + f; open(g + ".neuf", "w", encoding="utf-8").write(json.dumps(L, ensure_ascii=False, indent=1)); os.replace(g + ".neuf", g); print("BILAN ecrit", g)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; e = "ecrit" in a; S, Z = D + "sauve/", T + "cockpit_d/zones/"
    if a[0] == "plafond": pieces(S + "plafond/sortie/plafond_bas.blend", Z + "plafond/sortie/plafond_bas.blend", e)
    elif a[0] == "plafond_haut": pieces(S + "plafond/sortie/plafond_haut.blend", Z + "plafond/sortie/plafond_haut.blend", e)
    elif a[0] in ("coque", "coque_haut"): x = "coque_bas" if a[0] == "coque" else "coque_haut"; coque(S + "coque/%s.blend" % x, Z + "coque/sortie/%s.blend" % x, e)
    elif a[0] == "mouvements": mouvements(e)
