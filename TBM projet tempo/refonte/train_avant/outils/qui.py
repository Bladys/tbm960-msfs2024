# -*- coding: utf-8 -*-
"""Quelle piece est sous ce pixel ? python qui.py <essai> "x,y,a;dx,dy,da;large;focale" "sortie,compr,braq,roue" x,y [x,y ...]   (image 1200 x 900, ou 4e chiffre haut=...)"""
import sys, os, subprocess
MOI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(MOI, "..", "..", "avion", "src"))
import numpy as np
from unittest.mock import MagicMock
for _m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[_m] = MagicMock()
import cotes_train as K
D = sys.argv[1]; a, b, l, f = sys.argv[2].split(";"); C = np.array(eval("(" + a + ")"), float); d = np.array(eval("(" + b + ")"), float); d /= np.linalg.norm(d); l, f = float(l), float(f); st = [None if x == "air" else float(x) for x in sys.argv[3].split(",")]; L, H = 1200, 900; px = []
for x in sys.argv[4:]:
    if x.startswith("haut="): H = int(x[5:])
    else: px.append(tuple(map(int, x.split(","))))
IN = .0254; EXE = MOI + "/vus_train.exe"; Z = np.load(D + "/cachees_tout.npz"); T, n, g, noms, os_ = Z["tri"].astype(float), Z["n"], Z["garde"], Z["noms"], Z["os"]; pc = np.repeat(np.arange(len(n)), n); E = np.load(MOI + "/../ecrans.npz")["P"].astype(float); M = K.etat(*st)
W = np.concatenate([T[pc == k] @ M[str(os_[k])][:3, :3].T + M[str(os_[k])][:3, 3] for k in range(len(n))] + [E]) * IN; tmp = D + "/qui_tmp"; open(tmp + ".tri", "wb").write(np.int32(len(W)).tobytes() + W.astype(np.float32).tobytes()); np.r_[np.where(g, 0, 8), np.zeros(len(E), int)].astype(np.uint8).tofile(tmp + ".drap")
o = (C + d * l * f / 36) * IN; r = np.cross((0, 1, 0), d); r /= np.linalg.norm(r); open(tmp + ".cam", "wb").write(np.int32(1).tobytes() + np.r_[o, -d, r, 18 / f * H / L].astype(np.float32).tobytes())
p = subprocess.run([EXE, "image", tmp + ".tri", tmp + ".drap", tmp + ".im", tmp + ".cam", "%dx%d" % (L, H), "4", "1"], capture_output=True, text=True, encoding="cp850"); assert p.returncode == 0, p.stdout
X = np.fromfile(tmp + ".im", np.float32).reshape(H, L, 4)
for x in (".tri", ".drap", ".cam", ".im"): os.remove(tmp + x)
for x, y in px:
    t = int(X[y, x, 0]); 
    if t < 0: print(x, y, "fond"); continue
    if t >= len(T): print(x, y, "ecran (fuselage)", np.round(W[t].mean(0) / IN, 1)); continue
    N = np.cross(T[t][1] - T[t][0], T[t][2] - T[t][0]); print(x, y, noms[pc[t]], "centre", np.round(T[t].mean(0), 2), "normale", np.round(N / np.linalg.norm(N), 1), "distance %.1f in" % (X[y, x, 3] / IN))
