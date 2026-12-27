# -*- coding: utf-8 -*-
"""Part du demi-espace par laquelle chaque triangle garde d'un essai se voit de loin (0 a 1), au mieux des etats du mecanisme.
bl ouverture.py <train1.blend> <sortie.npz> [rayons=300] [etats=0,1,4,7]      puis bilan par piece."""
import sys, os, subprocess, time
sys.dont_write_bytecode = True
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte"; sys.path.insert(0, R + "/avion/src")
import bpy, numpy as np
import cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A[2:]); IN = .0254; T0 = time.time(); bpy.ops.wm.open_mainfile(filepath=A[0])
P = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)]; T = []
for o in P:
    me = o.data; me.calc_loop_triangles(); c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); T.append((np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN)[t.reshape(-1, 3)])
E = np.load(R + "/train_avant/ecrans.npz")["P"].astype(float); deb = np.cumsum([0] + [len(t) for t in T]); n1 = int(O.get("rayons", 300))
drap = np.concatenate([np.full(len(t), 0 if o.name.startswith("CACHE_") else 2 if o.name.startswith(("PHARE_GLACE", "PHARE_MARQUAGE", "ETIQUETTE_")) else 4, np.uint8) for o, t in zip(P, T)] + [np.zeros(len(E), np.uint8)]); H = np.zeros(deb[-1]); tmp = A[1][:-4] + "_tmp"
ETATS = [(1, 0, 0, 0), (1, None, 0, 40), (.75, None, 0, 120), (.5, None, 0, 160), (.25, None, 0, 200), (0, None, 0, 240), (1, 0, 28, 280), (1, 0, -28, 320)]
for k in [int(q) for q in O.get("etats", "0,3,6,7").split(",")]:
    M = K.etat(*ETATS[k]); W = np.concatenate([(t @ M[o["os"]][:3, :3].T + M[o["os"]][:3, 3]) for o, t in zip(P, T)] + [E]) * IN; open(tmp + ".tri", "wb").write(np.int32(len(W)).tobytes() + W.astype(np.float32).tobytes()); drap.tofile(tmp + ".drap")
    r = subprocess.run([R + "/train_avant/outils/vus_train.exe", "fuite", tmp + ".tri", tmp + ".drap", tmp + ".oct", str(n1), "0", "8"], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr
    q = np.fromfile(tmp + ".oct", np.uint16).reshape(-1, 2)[:deb[-1], 0] / n1; H = np.maximum(H, q); print(ETATS[k], "%.0f s" % (time.time() - T0), r.stdout.strip().splitlines()[-1], flush=True)
for x in (".tri", ".drap", ".oct"): os.remove(tmp + x)
L = np.concatenate(T); aire = np.linalg.norm(np.cross(L[:, 1] - L[:, 0], L[:, 2] - L[:, 0]), axis=1) / 2 * 645.16; no = np.concatenate([np.full(len(t), o.name) for o, t in zip(P, T)]); osn = np.concatenate([np.full(len(t), o["os"]) for o, t in zip(P, T)]); np.savez_compressed(A[1], ouv=H.astype(np.float32), aire=aire.astype(np.float32), nom=no, os_=osn, cen=L.mean(1).astype(np.float32))
g = drap[:deb[-1]] == 4
for s in (.0034, .005, .01, .02, .04): print("ouverture < %.4f : %d triangles sur %d ; de moins de 5 mm2 : %d" % (s, (g & (H < s)).sum(), g.sum(), (g & (H < s) & (aire < 5)).sum()))
