# -*- coding: utf-8 -*-
"""bl bouts_bc.py <moteur1.blend construit> : chaque bout de tube de mes pieces touche-t-il quelque chose ? (methode de refonte/moteur/travail/bouts.py)
Les tubes sont pris a leur source (tous les appels de balaye, revolution creuse exceptee) ; pour chacun de ses deux bouts : distance de l'anneau du bout a la surface la plus proche d'un AUTRE morceau, part du tour couverte (< 0,06 in), obstacle devant le bout (< 0,25 in).
Porte ouverte : la barre et ses pieces sont ramenees accrochees (image 100) ; le reste ne bouge pas."""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(ICI)), "avion", "src"))
import vue_bc, bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import geo, formes, pieces_alentour, pieces_bati as B, pieces_capot as P
IN = .0254; f0 = sys.argv[sys.argv.index("--") + 1]; TUBES = []; EN = [None]


def espion(m):
    vrai = m.balaye
    def g(P_, r, *a, **k):
        q = vrai(P_, r, *a, **k); fin = a[1] if len(a) > 1 else k.get("fin", "?"); TUBES.append((EN[0], np.asarray(P_, float).copy(), r, fin, sum(len(x) - 2 for x in q.f))); return q
    m.balaye = g


vus = set()
for m in (B, P):
    if m.balaye not in vus: espion(m); vus.add(m.balaye)
EN[0] = "BATI"; B.bati_moteur(); EN[0] = "RUBANS_BATI"; B.rubans_bati()
for c, k in ((1, "G"), (-1, "D")): EN[0] = "TIGE_" + k; P.tirant_porte(c); EN[0] = "FERRURE_TIRANT_" + k; P.ferrures_tirant(c); EN[0] = "PORTE_%s_INT" % k; P.raidisseurs(c)
EN[0] = "JOINT_ROUGE"; P.cadre_joints()
bpy.ops.wm.open_mainfile(filepath=f0); X, T, N = [], [], []; k0 = 0; MOB = {}
for o in bpy.data.objects:
    if o.type != "MESH": continue
    n = o.name.split(".")[0]; s = "G" if "_G" in n else "D"; os_ = n if n.startswith(("TIRANT_", "TIGE_")) else "PORTE_" + s if n.startswith(("PORTE_", "FERRURE_TIRANT", "VIS_PORTE")) else None
    M = np.array(vue_bc.pose_os(os_, 100) @ o.matrix_world if os_ else o.matrix_world); me = o.data; me.calc_loop_triangles(); x = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", x); x = x.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    pere = np.arange(len(x))                                       # morceaux : sommets confondus puis faces reliees
    _, inv = np.unique((x / IN * 2000).round().astype(int), axis=0, return_inverse=True); inv = inv.ravel(); u = np.full(inv.max() + 1, -1)
    lab = inv.copy()
    while True:
        m_ = lab[t].min(1); nl = lab.copy(); np.minimum.at(nl, t.ravel(), np.repeat(m_, 3)); g_ = np.full(inv.max() + 1, 10 ** 9); np.minimum.at(g_, inv, nl); nl = g_[inv]
        if (nl == lab).all(): break
        lab = nl
    X.append(x / IN); T.append(t + k0); N += [(n, int(q)) for q in lab[t[:, 0]]]; k0 += len(x)
X, T = np.concatenate(X), np.concatenate(T); arbre = BVHTree.FromPolygons([tuple(v) for v in X], [tuple(q) for q in T], epsilon=0.0); libres = 0
BL = lambda q: np.array([q[0], -q[2], q[1]])
print("%d tubes a leur source" % len(TUBES))
for nom, P_, r_, fin, tri in TUBES:
    if np.linalg.norm(P_[0] - P_[-1]) < 1e-6: continue              # anneau ferme
    k = nom[-1]; os_ = nom if nom.startswith("TIGE_") else "PORTE_" + ("G" if "_G" in nom else "D") if nom.startswith(("PORTE_", "FERRURE")) else None; W = np.array(vue_bc.pose_os(os_, 100)) if os_ else np.eye(4)
    if nom.startswith("TIGE_"): P_ = P._tirant(1 if k == "G" else -1)["range_"](P_)
    Q = np.array([BL(q) for q in P_]) * IN @ W[:3, :3].T + W[:3, 3]; Q = Q / IN; R = []
    for a, b in ((0, 1), (-1, -2)):
        r = float(np.atleast_1d(r_)[a if np.size(r_) > 1 else 0]); c = Q[a]; v = Q[a] - Q[b]; v = v / np.linalg.norm(v); e = np.cross(v, (0, 0, 1) if abs(v[2]) < .9 else (1, 0, 0)); e /= np.linalg.norm(e); f = np.cross(v, e); an = [c + r * (np.cos(w) * e + np.sin(w) * f) for w in np.linspace(0, 2 * np.pi, 17)[:-1]]
        pr = {}
        for _, _, i, d in arbre.find_nearest_range(Vector(c + v * .002), r * 1.25): pr[N[i]] = pr.get(N[i], 0) + 1
        # le morceau du tube lui-meme : celui dont le plus de faces passent par l'anneau
        soi = {}
        for q in an:
            for _, _, i, d in arbre.find_nearest_range(Vector(q), .012): soi[N[i]] = soi.get(N[i], 0) + 1
        moi = max(soi, key=soi.get) if soi else None; dmin, tour, voisin = 9, 0, "rien"
        for q in an:
            h = [(d, N[i]) for _, _, i, d in arbre.find_nearest_range(Vector(q), .5) if N[i] != moi]
            if h:
                d, w = min(h); tour += d < .06
                if d < dmin: dmin, voisin = d, w[0]
        devant = 9; o_ = Vector(c + v * .004); dd = .004
        h = arbre.ray_cast(o_, Vector(v), 1.0)
        if h[0] is not None: devant = h[3]
        # noye : depuis le bout, dans 26 directions, une autre surface est a moins de 1,6 in presque partout (bout enferme dans un manchon, un te, un raccord)
        dirs = [Vector((i_, j_, k_)).normalized() for i_ in (-1, 0, 1) for j_ in (-1, 0, 1) for k_ in (-1, 0, 1) if (i_, j_, k_) != (0, 0, 0)]; dirs = [w for w in dirs if w.dot(Vector(v)) > -.1]; ferme = 0
        for w in dirs:
            o2, reste = Vector(c + v * .004), 1.6
            while reste > 0:
                g2 = arbre.ray_cast(o2, w, reste)
                if g2[0] is None: break
                if N[g2[2]] != moi: ferme += 1; break
                reste -= g2[3] + .001; o2 = g2[0] + w * .001
        # anneau brise, crochet referme : le bout s'appuie sur son propre fil, plus loin sur l'axe
        l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; l_ = l_ if a == 0 else l_[-1] - l_; loin = l_ > 8 * r; propre = float(np.linalg.norm(Q[loin] - c, axis=1).min()) - 2 * r if loin.any() else 9
        etat = "soude" if sum(soi.values()) < 8 else "noye" if ferme >= .8 * len(dirs) and dmin > .10 else "sur lui" if propre < .03 and dmin > .10 else "LIBRE" if dmin > .10 and devant > .25 else "effleure" if tour < 6 and devant > .25 else "ok"; R.append((etat, dmin, tour, devant, voisin, c))
    for bout, (etat, dmin, tour, devant, voisin, c) in zip(("debut", "fin"), R):
        r = float(np.atleast_1d(r_)[0]); libres += etat == "LIBRE"
        print("%-9s %-18s Ø %.3f %-13s %-5s (%.2f, %.2f, s %.2f)  au plus pres %.3f  tour %2d/16  devant %.2f  voisin %s" % (etat, nom, 2 * r, fin, bout, c[0], c[2], c[1] - 3.85, dmin, tour, devant, voisin))
print("RESULTAT : %d bout(s) libre(s)" % libres)
