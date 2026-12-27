# rayons qui traversent le cone : entrent par une decoupe et ressortent sans rien toucher, avant et apres les voiles ; et jeux des voiles
import sys, math, os
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; D = W + "corr/train/"
sys.path.insert(0, W + "src"); sys.path.insert(0, D + "essai")
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes as C
from geo import *
import pieces_cone as PC
print("module", PC.__file__)
bpy.ops.wm.open_mainfile(filepath=D + "avant/TBM960_HELICE.blend"); SC = bpy.context.scene; B = np.array(VERS_BLENDER)[:3, :3]
def tris(P, F): return P, [tuple(f) for f in F]
vo = PC.voiles(); print("voiles : %d sommets, %d faces" % (len(vo.v), len(vo.f)))
VV = (vo.v @ B.T)                      # pouces, axes blender
import collections
ar = collections.Counter(tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in vo.f for i in range(len(f))); print("aretes non partagees par deux faces :", sum(v != 2 for v in ar.values()))
def vol(V, F): return sum(np.dot(V[f[0]], np.cross(V[f[i]], V[f[i + 1]])) for f in F for i in range(1, len(f) - 1)) / 6
print("volume %.3f in3" % vol(vo.v, vo.f))
arbre_v = BVHTree.FromPolygons([Vector(p) for p in VV], vo.f)
def scene(b):
    x = 90 - b; SC.frame_set(int(math.floor(x)), subframe=x % 1); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); V, F, n, nom = [], [], 0, []
    for o in bpy.data.objects:
        if o.type != "MESH" or o["groupe"] == "INTERNE": continue
        e = o.evaluated_get(dg); me = e.to_mesh(); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); M = np.array(e.matrix_world); co = (co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / IN
        for p in me.polygons: F.append(tuple(i + n for i in p.vertices)); nom.append(o.name)
        V.append(co); n += len(co); e.to_mesh_clear()
    return np.vstack(V), F, nom
rng = np.random.default_rng(4); th0 = C.THETA_PALES[0] * RAD; R0, L0 = C.R_DECOUPE, C.L_DECOUPE
# points de l'ouverture de la pale 1
P0 = []
while len(P0) < 1500:
    t, a = rng.uniform(-R0, R0), rng.uniform(C.A_CONE_AR, R0)
    if a > 0 and t * t + a * a > (R0 - .03) ** 2 or abs(t) > (R0 if a > 0 else L0) - .03: continue
    R = float(C.rayon_cone(a)); w = th0 + math.asin(t / R); P0.append((R * math.cos(w), R * math.sin(w), a, w))
for b in (-9.3, 5.0, 19.5, 38.0, 60.0, 86.1):
    V, F, nom = scene(b); T = BVHTree.FromPolygons([Vector(p) for p in V], F); vus = av = ap = 0; ex = []; sortie = collections.Counter(); mn = {}
    for (x, y, a, w) in P0:
        p = Vector(B @ np.array([x, y, a])); n = np.array([math.cos(w), math.sin(w), .1])
        for _ in range(60):
            d = rng.normal(size=3); d /= np.linalg.norm(d)
            if d @ n > 0: d = -d
            if d @ n > -.05: continue
            dv = Vector(B @ d)
            if T.ray_cast(p, -dv, 60)[0] is not None: continue
            vus += 1; h = T.ray_cast(p, dv, 60)
            if h[0] is None:
                if d[2] < 0:
                    k = (-4.62 - a) / d[2]
                    if math.hypot(x + k * d[0], y + k * d[1]) < 10.6: continue            # arrete par le devant du capot, absent de ce fichier
                q = np.array([x, y, a]) + d * np.arange(.2, 22, .05)[:, None]; m = np.hypot(q[:, 0], q[:, 1]) < np.asarray(C.rayon_cone(np.clip(q[:, 2], C.A_CONE_AR, C.A_CONE_AV - .01))); i = np.nonzero(~m)[0]; u = q[i[0]] if len(i) else q[-1]
                if abs((math.degrees(math.atan2(u[1], u[0])) - C.THETA_PALES[0] + 180) % 360 - 180) < 30: continue            # ressort par la meme decoupe : simple rasant sur le bord
                av += 1; k = arbre_v.ray_cast(p, dv, 60)
                if k[0] is None: ap += 1; ex.append((round(x, 2), round(y, 2), round(a, 2), *(d.round(2).tolist())))
    # jeux : distance des voiles aux autres pieces, sommets et milieux des deux cotes
    cr = T.overlap(arbre_v)
    if b < 0:
        for n in ("CONE_HELICE", "CLOISON_AR"):
            c = np.array([V[list(F[i])].mean(0) for i, _ in cr if nom[i] == n]); c2 = np.array([VV[list(vo.f[j])].mean(0) for i, j in cr if nom[i] == n])
            if len(c): h = c @ B; h2 = c2 @ B; print("   touche", n, sorted({(round(float(np.hypot(*x[:2])), 1), round(float(x[2]), 1), round(float((math.degrees(math.atan2(x[1], x[0])) - 90) % 72), 0)) for x in h})[:24], "voile :", sorted({(round(float(np.hypot(*x[:2])), 1), round(float(x[2]), 1)) for x in h2})[:12])
    touche = collections.Counter(nom[i] for i, _ in cr)
    pts = np.vstack([VV] + [VV[list(f)].mean(0)[None] for f in vo.f]); 
    dens = [VV[f[0]] * (1 - u - v) + VV[f[1]] * u + VV[f[2]] * v for f in vo.f if len(f) == 3 for u in np.linspace(0, 1, 9) for v in np.linspace(0, 1, 9) if u + v <= 1]; pts = np.vstack([pts, np.array(dens)])
    for q in pts:
        h = T.find_nearest(Vector(q))
        if h[0] is not None and h[3] < mn.get(nom[h[2]], 9): mn[nom[h[2]]] = h[3]
    print("pas %5.1f : %d rayons, traversent avant %d (%.2f %%), apres %d ; voiles touchent %s ; jeux %s" % (b, vus, av, 100 * av / max(vus, 1), ap, dict(touche), {k: round(v, 3) for k, v in sorted(mn.items(), key=lambda t: t[1])[:7]}), flush=True)
    if ex: print("      restent :", ex[:4])
