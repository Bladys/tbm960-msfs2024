# -*- coding: utf-8 -*-
"""Trappes fermees : quelles faces du train voit-on de dehors, par les joints ? python vu_ferme.py <dossier de l'essai> [photos 600]      (sans Blender)"""
import sys, os, subprocess
sys.dont_write_bytecode = True
MOI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(MOI, "..", "..", "avion", "src"))
import numpy as np
for _m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"):
    if _m not in sys.modules:
        from unittest.mock import MagicMock
        sys.modules[_m] = MagicMock()
import cotes_train as K
D = sys.argv[1]; NB = int(sys.argv[2]) if len(sys.argv) > 2 else 600; h = np.random.default_rng(3); IN = .0254; EXE = os.path.join(MOI, "vus_train.exe"); Z = np.load(os.path.join(D, "cachees_tout.npz")); T, n, g, noms, os_ = Z["tri"].astype(float), Z["n"], Z["garde"], Z["noms"], Z["os"]; piece = np.repeat(np.arange(len(n)), n); E = np.load(os.path.join(MOI, "..", "ecrans.npz"))["P"].astype(float); nt = len(T)
M = K.etat(0, None, 0, 0); W = np.concatenate([T[piece == k] @ M[str(os_[k])][:3, :3].T + M[str(os_[k])][:3, 3] for k in range(len(n))] + [E]); tmp = os.path.join(D, "ferme_tmp"); open(tmp + ".tri", "wb").write(np.int32(len(W)).tobytes() + (W * IN).astype(np.float32).tobytes()); np.r_[np.where(g, 0, 8), np.zeros(len(E), int)].astype(np.uint8).tofile(tmp + ".drap")
p = np.array([str(x).startswith("TRAPPE_PORTE") for x in noms])[piece]; Y = W[:nt][p].mean(1); bas = np.array([Y[np.abs(Y[:, 2] - a) < 3][:, 1].min() for a in np.linspace(-92, -46, 24)]); C = []
for _ in range(NB):
    a = h.uniform(-93, -44.5); y = np.interp(a, np.linspace(-92, -46, 24), bas); c = np.array([h.choice([h.uniform(-6.6, -5.6), h.uniform(5.6, 6.6), h.uniform(-.4, .4), h.uniform(-6, 6)], p=[.35, .35, .15, .15]), y + .3, a]) * IN; v = h.normal(size=3) * .55; v[1] = -1; v /= np.linalg.norm(v); r = np.cross(-v, (0, 0, 1.)); r /= np.linalg.norm(r); C.append(np.r_[c + v * h.uniform(.4, 1.2), -v, r, .16])
open(tmp + ".cam", "wb").write(np.int32(len(C)).tobytes() + np.array(C, np.float32).tobytes()); q = subprocess.run([EXE, "vues", tmp + ".tri", tmp + ".drap", tmp + ".v", tmp + ".cam", "500", "6"], capture_output=True, text=True, encoding="cp850"); assert q.returncode == 0, q.stdout + q.stderr
V = np.fromfile(tmp + ".v", np.int32)[:nt]
for x in (".tri", ".drap", ".cam", ".v", ".v.cam", ".v.trou"): os.remove(tmp + x)
N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1) / 2; N /= 2 * np.maximum(A, 1e-9)[:, None]; dehors = np.array([str(x).startswith(("TRAPPE_PORTE", "VENTRE")) for x in noms])[piece]; print("pixels du train", V.sum(), "hors peau", V[~dehors].sum())
for k in np.argsort(-np.bincount(piece, V, len(noms)))[:22]:
    s = np.nonzero((piece == k) & (V > 0))[0]
    if len(s): print("%-26s %8d px %4d t" % (noms[k], V[s].sum(), len(s)), "" if dehors[s[0]] else " ".join("[%d px %.2f in2 a%.1f %s]" % (V[i], A[i], T[i].mean(0)[2], np.round(N[i], 1).tolist()) for i in s[np.argsort(-V[s])][:5]))
np.savez_compressed(os.path.join(D, "vu_ferme.npz"), pixels=V)
