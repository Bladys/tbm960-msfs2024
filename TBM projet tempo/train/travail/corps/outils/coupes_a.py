# -*- coding: utf-8 -*-
"""Coupes du champ par des demi-plans d'angle constant autour de l'axe : coupes_a.py -- module.py sortie.png y0 y1 r0 r1 a1,a2,... """
import sys, importlib.util
sys.dont_write_bytecode = True; SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"; sys.path.insert(0, SRC)
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; sp = importlib.util.spec_from_file_location("ce", A[0]); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C); f = C.champ_corps(perce=False)
y0, y1, r0, r1 = (float(v) for v in A[2:6]); L = [float(v) for v in A[6].split(",")]; h = 420; pas = (y1 - y0) / h; w = int((r1 - r0) / pas); G = []
for a in L:
    t = np.radians(a); R, Y = np.meshgrid(r0 + (np.arange(w) + .5) * pas, y1 - (np.arange(h) + .5) * pas); P = np.stack([R.ravel() * np.sin(t), Y.ravel(), R.ravel() * np.cos(t)], 1); d = C.fd._par_paquets(f, P).reshape(h, w)
    im = np.where(d < 0, 90, 235).astype(np.uint8); im = np.repeat(im[..., None], 3, 2); e = np.abs(d) < pas * .8; im[e] = (200, 0, 0); g = np.hypot(*np.gradient(d, pas)); im[(np.abs(d) < .12) & (g > 1.35)] = (0, 90, 255); im[:, -2:] = 0; G.append(im)
import bpy
I = np.concatenate(G, 1); H, Wd = I.shape[:2]; im = bpy.data.images.new("c", Wd, H); px = np.ones((H, Wd, 4), np.float32); px[..., :3] = I[::-1] / 255.0; im.pixels.foreach_set(px.ravel()); im.filepath_raw = A[1]; im.file_format = "PNG"; im.save(); print("COUPES", A[1], Wd, H)
