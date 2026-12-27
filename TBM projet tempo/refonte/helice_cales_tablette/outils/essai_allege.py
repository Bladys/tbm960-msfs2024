# -*- coding: utf-8 -*-
"""Combien de triangles selon l'ecart permis : python essai_allege.py <dossier de travail> piece[,piece]"""
import glob, math, os, sys, time
from multiprocessing import Pool
import numpy as np
SRC = open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/construire.py", encoding="utf-8").read(); exec(SRC[SRC.index("def allege("):SRC.index("# ------------------------------------------------------------------ allegement : fin")])
CAS = [(1, 15, .5, 1.2), (1, 30, .5, 1.2), (1, 30, 2.0, 1.2), (2, 30, 2.0, 1.5), (3, 40, 3.0, 2.0)]


def une(a):
    f, (k, ang, tuv, bord) = a; Z = np.load(f); P = Z["P"] if len(Z["P"]) else None; g, t, a_, m = allege(Z["X"], Z["T"], Z["A"], Z["m"], Z["tol"] * k, bord=bord, ang=float(ang), tuv=tuv, P=P); return os.path.basename(f)[:22], (k, ang, tuv, bord), len(Z["T"]), len(t)


if __name__ == "__main__":
    L = [f for n in sys.argv[2].split(",") for f in glob.glob(os.path.join(sys.argv[1], "allege", n + "*.a_faire.npz"))]
    with Pool(4) as p:
        R = p.map(une, [(f, c) for f in L for c in CAS], 1)
    for f in L:
        n = os.path.basename(f)[:22]; q = [r for r in R if r[0] == n]; print("%-24s %5d : %s" % (n, q[0][2], "   ".join("x%g %d° uv%g -> %d" % (*r[1][:3], r[3]) for r in q)), flush=True)
