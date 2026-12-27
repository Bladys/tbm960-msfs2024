# coupe des pieces par un plan x = constante (repere H), dans un etat ; dessin colore par piece. arguments : <blend> <sortie.png> x=170 cadre=a0,a1,y0,y1 [etat=aileron:10] [cote=g] [ech=1400]
import sys, os
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path[:0] = [CO, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, famille as FA, bpy, numpy as np, mouvement as K, colorsys
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; coupes = [a for a in A[1:] if a.startswith("png=")]
Q = dict(a.split("=", 1) for a in A[1:] if not a.startswith("png=")); COTE = Q.get("cote", "g"); P = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o or o["os"] in K.CHAINES or o.get("cote", "") not in ("", COTE): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); P.append((o.name, o["os"] if o["os"] in K.GROUPES else FA.RACINE, c, t.reshape(-1, 3)))
W = int(Q.get("ech", 1500)); lignes = []
import json
sorties = []
for spec in coupes:      # png=chemin;x;a0,a1,y0,y1;etat
    png, x0, cadre, etat = spec[4:].split(";"); axe = 0; plan = float(x0); a0, a1, y0, y1 = [float(v) for v in cadre.split(",")]; T = K.etat(**K.lit(etat)); segs = []
    for n, os_, c, t in P:
        m = T[os_]; q = c @ m[:3, :3].T + m[:3, 3]; d = q[:, 0] - plan
        if d.min() > 0 or d.max() < 0: continue
        for tri in t[(np.sign(d[t]).min(1) < 0) & (np.sign(d[t]).max(1) > 0)]:
            pts = []
            for i, j in ((0, 1), (1, 2), (2, 0)):
                p0, p1 = tri[i], tri[j]
                if d[p0] * d[p1] < 0: s = d[p0] / (d[p0] - d[p1]); pts.append(q[p0] + (q[p1] - q[p0]) * s)
            if len(pts) == 2: segs.append((n, float(pts[0][2]), float(pts[0][1]), float(pts[1][2]), float(pts[1][1])))
    json.dump(dict(cadre=[a0, a1, y0, y1], W=W, segs=segs, titre="x = %g  %s" % (plan, etat)), open(png + ".json", "w")); print("COUPE", png, len(segs))
sys.stdout.flush(); os._exit(0)
