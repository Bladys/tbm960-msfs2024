"""Banc d'essai : construit les pieces choisies du module et exporte leurs maillages (pouces, repere H) sans passer par l'atlas.
blender ... --python essai.py -- <sortie.npz> [nom,nom,...]"""
import sys, time, traceback
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); sys.dont_write_bytecode = True
import bpy, bmesh, numpy as np
from collections import Counter
a = sys.argv[sys.argv.index("--") + 1:]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]      # jamais read_factory_settings : il vide les paquets des extensions du profil
import os
import cotes_train as K
if os.environ.get('REEL'):                                              # variante en memoire : cotes reelles de la came
    K.DIR_CAME = dict(K.DIR_CAME, z_ar=-.50)
if os.environ.get('AMORT'):
    K.AMORT = dict(K.AMORT, fixe=(1.77, 30.66, 1.94), mobile=(-1.25, 31.01, .26))
if os.environ.get('BASR'):                                              # cotes reelles des leviers bas (leviers_bas6)
    K.DIR_LIAISON = dict(K.DIR_LIAISON, y=K.DIR_ARBRE['y'][0] + .15 - .427); K.DIR_V2 = dict(K.DIR_V2, y=K.DIR_ARBRE['y'][0] + .15 + 2.068, bras=4.80, angle=118.3)
import pieces_train_direction as D
from geo import objet, IN, VERS_BLENDER
if os.environ.get("LONG"): D.A_FIN_TUBE = K.PEDALES_LOIN[2]                      # tube a ressort a sa longueur reelle, pour la photo
if os.environ.get("MARCHE"): D.H_MARCHE = float(os.environ["MARCHE"])
D.CHOIX = a[1].split(",") if len(a) > 1 else None
W = np.linalg.inv(np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER); S = {}; tot = 0; t0 = time.time()
for d in D.pieces():
    o = d["p"]; o = o if hasattr(o, "data") else objet(o, d["nom"]); me = o.data; bm = bmesh.new(); bm.from_mesh(me); ouv = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    me.calc_loop_triangles(); n = len(me.loop_triangles); T = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("vertices", T); m = np.empty(n, np.int32); me.loop_triangles.foreach_get("material_index", m); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
    L = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("loops", L); N = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", N); N = (N.reshape(-1, 3) @ W[:3, :3].T)[L]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    S[d["nom"] + "|V"] = V; S[d["nom"] + "|F"] = T.reshape(-1, 3); S[d["nom"] + "|N"] = N.reshape(-1, 3, 3).astype(np.float32); S[d["nom"] + "|m"] = m; S[d["nom"] + "|noms"] = np.array([x.name for x in me.materials]); S[d["nom"] + "|os"] = np.array(d["os_"]); tot += n
    print("%-28s %-18s %6d tri  %4d aretes ouvertes   %s .. %s" % (d["nom"], d["os_"], n, ouv, np.round(V.min(0), 2).tolist(), np.round(V.max(0), 2).tolist()), flush=True)
np.savez_compressed(a[0], **S); print("TOTAL %d triangles, %d pieces, %.0f s" % (tot, len(S) // 6, time.time() - t0))
