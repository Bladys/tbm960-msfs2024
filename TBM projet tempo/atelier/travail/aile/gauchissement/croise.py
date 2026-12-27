# surfaces de mon module qui TRAVERSENT vraiment celles des autres pieces (triangles qui se coupent), dans plusieurs etats ; marche aussi pour les coques ouvertes
import sys, os
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path[:0] = [CO, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, mouvement as K
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[1:]); IN = .0254; MOD = Q.get("module", "gauchissement"); COTE = Q.get("cote", "g"); P = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o or o["os"] in K.CHAINES or o.get("cote", "") not in ("", COTE): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if len(t): P.append(dict(nom=o.name, os=o["os"] if o["os"] in K.GROUPES else FA.RACINE, mod=o.get("module", ""), co=c, tri=t))
E = [("repos", {})] + [("aileron %g" % v, {"aileron": v}) for v in (-20, -14, -7, 5, 10, 15)] + [("tab %g" % v, {"tab": v}) for v in (-14, 14)] + [("ail -20 tab -14", {"aileron": -20, "tab": -14}), ("ail 15 tab 14", {"aileron": 15, "tab": 14})] + [("volet %g" % v, {"volet": v}) for v in (.3, .6, 1.0)] + [("volet 1 ail -20", {"volet": 1, "aileron": -20}), ("volet 1 ail 15", {"volet": 1, "aileron": 15})]
vus = {}; T = {}
for nom, et in E:
    M = K.etat(**et); H = {}
    for i, p in enumerate(P):
        m = M[p["os"]]; c = p["co"] @ m[:3, :3].T + m[:3, 3]; H[i] = (c, c.min(0), c.max(0))
    arb = {}
    def arbre(i):
        if i not in arb: arb[i] = BVHTree.FromPolygons(H[i][0].tolist(), P[i]["tri"].tolist())
        return arb[i]
    for i, p in enumerate(P):
        for j in range(i + 1, len(P)):
            q = P[j]
            if MOD not in (p["mod"], q["mod"]): continue
            if p["os"] == q["os"] and nom != "repos": continue
            if p["os"] == q["os"] and p["mod"] == q["mod"]: continue
            if np.any(H[i][1] > H[j][2]) or np.any(H[j][1] > H[i][2]): continue
            r = arbre(i).overlap(arbre(j))
            if not r: continue
            a = np.array([H[i][0][p["tri"][x]] for x, _ in r]); b = np.array([H[j][0][q["tri"][y]] for _, y in r]); lo = np.maximum(a.min(1), b.min(1)); hi = np.minimum(a.max(1), b.max(1)); k = tuple(sorted((p["nom"], q["nom"]))); vus.setdefault(k, []).append((len(r), nom, lo.min(0), hi.max(0)))
sans = [x for x in Q.get("sans", "").split(",") if x]
for k, L in sorted(vus.items()):
    if any(s in k[0] or s in k[1] for s in sans): continue
    w = max(L, key=lambda x: x[0]); print("CROISE %-27s %-27s %4d paires a %-15s x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f | %d etats : %s" % (*k, w[0], w[1], w[2][0], w[3][0], w[2][1], w[3][1], w[2][2], w[3][2], len(L), ", ".join(x[1] for x in L[:5])))
print("RESULTAT croise :", len(vus))
sys.stdout.flush(); os._exit(0)
