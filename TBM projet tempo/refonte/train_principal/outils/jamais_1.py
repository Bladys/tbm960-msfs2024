# -*- coding: utf-8 -*-
"""jamais_1.py <TBM960_AILES.blend> <visibles_aile.npz ou -> <dossier> : pose l'aile et le train gauches dans tous les etats du train (0, .15, .28, .45, .65, .82, 1, amortisseur 0, .5, 1, roue tournee, volet sorti) et ecrit les triangles (metres, repere du modele). Suite dans jamais_2.py, sans Blender."""
import sys, os, re, json, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.environ["CO"]); import chemin, bpy, numpy as np, famille as FA, mouvement as K, msfs
from exportation import A_, IN, lis
from niveaux import tris
A = sys.argv[sys.argv.index("--") + 1:]; BL, VIS, D = A[:3]; os.makedirs(D, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=BL); T0 = time.time(); z = np.load(VIS) if VIS != "-" else None
MIENS = ("JAMBE_", "ROUEP_", "PORTE_", "PUITS_"); N, P, T, POL, V, G, NF = [], [], [], [], [], [], []
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not o.get("os") or o.name.endswith("_D") or o.get("cote") == "d" or o.get("atlas", "") in tuple("VELHN"): continue
    for m in list(o.modifiers): o.modifiers.remove(m)
    me = o.data; me.calc_loop_triangles(); t = lis(me.loops, "vertex_index", 1, np.int32)[tris(me)]; pol = lis(me.loop_triangles, "polygon_index", 1, np.int32); v = z[o.name] if z is not None and o.name in z.files and len(z[o.name]) == len(me.polygons) else np.ones(len(me.polygons), bool)
    N.append(o.name); P.append((lis(me.vertices, "co", 3) @ np.array(A_)[:3, :3]) / IN ** 2); T.append(t); POL.append(pol); V.append(v[pol]); G.append(o["os"]); NF.append(len(me.polygons))
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src"); from gltf_np import Modele
fus = np.concatenate([X[I] for n, _, ma, X, I in Modele("H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/projet/model/TBM960_FUSELAGE_LOD0.gltf").morceaux() if ma.get("alphaMode", "OPAQUE") == "OPAQUE" and "COL" not in n[:12] and "ZONE" not in n]); c = fus.mean(1); fus = fus[(np.abs(c[:, 2] + 4.0) < 2.6) & (c[:, 1] < .7)]
ETATS = [dict(), dict(amorti=.5, roue=.7), dict(amorti=.64, roue=.33), dict(amorti=1.0), dict(volet=1.0), dict(train=.15), dict(train=.28), dict(train=.45), dict(train=.65), dict(train=.82), dict(train=1.0)]; nt = [len(t) for t in T]; mien = np.concatenate([np.full(k, n.startswith(MIENS)) for n, k in zip(N, nt)])
for k, e in enumerate(ETATS):
    M = K.etat(**{**K.CLES, **e}); L = []
    for n, p, t, g in zip(N, P, T, G):
        w = K.deforme(g, e.get(K.CHAINES[g]["cle"], K.CLES[K.CHAINES[g]["cle"]]), p, M) if g in K.CHAINES else p @ M[g][:3, :3].T + M[g][:3, 3]; L.append((w * IN)[t])
    X = np.concatenate(L + [fus]).astype(np.float32); open(D + "/etat_%02d.tri" % k, "wb").write(np.int32(len(X)).tobytes() + X.tobytes()); print("etat", k, e, len(X), "triangles, %.0f s" % (time.time() - T0), flush=True)
np.savez_compressed(D + "/pieces.npz", noms=np.array(N), os=np.array(G), nt=np.array(nt), vis=np.concatenate(V), pol=np.concatenate(POL), mien=mien, fus=len(fus)); json.dump(ETATS, open(D + "/etats.json", "w")); print(len(N), "pieces", int(mien.sum()), "triangles a moi,", int((mien & np.concatenate(V)).sum()), "gardes par l'exporteur")
