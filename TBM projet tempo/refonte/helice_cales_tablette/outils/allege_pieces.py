# -*- coding: utf-8 -*-
"""Allege les pieces de l'helice hors de Blender, plusieurs a la fois, avec la fonction allege() de refonte/avion/src/construire.py.
python allege_pieces.py <dossier de travail> [fils=4]      lit <travail>/allege/*.a_faire.npz (ecrits par construire.py avec VUES=pieces), ecrit *.npz, que construire.py relit"""
import glob, math, os, sys, time
from multiprocessing import Pool
import numpy as np
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avion", "src", "construire.py"), encoding="utf-8").read(); exec(SRC[SRC.index("def allege("):SRC.index("# ------------------------------------------------------------------ allegement : fin")])


def une(f):
    t0 = time.time(); Z = np.load(f); P = Z["P"] if len(Z["P"]) else None; g, t, a, m = allege(Z["X"], Z["T"], Z["A"], Z["m"], Z["tol"], P=P); s = f.replace(".a_faire.npz", ".npz"); np.savez_compressed(s + ".tmp.npz", g=g, t=t, a=a, m=np.array(m)); os.replace(s + ".tmp.npz", s)
    return os.path.basename(f).split("_")[0:-1], len(Z["T"]), len(t), time.time() - t0


if __name__ == "__main__":
    O = dict(x.split("=", 1) for x in sys.argv[2:]); L = [f for f in glob.glob(os.path.join(sys.argv[1], "allege", "*.a_faire.npz")) if not os.path.exists(f.replace(".a_faire.npz", ".npz"))]; L.sort(key=lambda f: -os.path.getsize(f)); t0 = time.time(); a = b = 0
    with Pool(int(O.get("fils", 4))) as p:
        for n, x, y, s in p.imap_unordered(une, L): n = "_".join(n); k = 5 if n in ("PIED", "CONTREPOIDS") else 1; a += x * k; b += y * k; print("  %-22s x%d %6d -> %5d  %4.0f s" % (n, k, x, y, s), flush=True)
    print("%d pieces allegees : %d -> %d triangles, %.0f s" % (len(L), a, b, time.time() - t0))
