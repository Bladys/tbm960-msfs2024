# -*- coding: utf-8 -*-
"""Construction d'essai : garde en memoire disque la grille affinee de la fonderie tant que le code de la fonderie ne change pas. Memes arguments que construire_train.py."""
import sys, os, hashlib, time
sys.dont_write_bytecode = True; SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"; sys.path.insert(0, SRC); CACHE = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/cache"; os.makedirs(CACHE, exist_ok=True)
import numpy as np, fonte as fd, pieces_train_corps as C
s = open(C.__file__, encoding="utf-8").read(); seg = s[s.index("def _aretes"):s.index("def _ferme")] + s[s.index("# ================================================================== 1. fonderie"):s.index("def fut():")]; etat = {}
m0, a0 = fd.maille, C._aretes
def maille(f, lo, hi, pas=.05):
    etat.clear(); t = time.time()
    if tuple(lo)[0] > -6: return m0(f, lo, hi, pas)
    k = os.path.join(CACHE, hashlib.sha1((seg + repr((tuple(lo), tuple(hi), pas))).encode()).hexdigest()[:16] + ".npz"); etat["k"] = k
    if os.path.exists(k): z = np.load(k); etat["lu"] = 1; print("   grille relue"); return z["V"], z["F"]
    r = m0(f, lo, hi, pas); print("   grille %.1f s" % (time.time() - t)); return r
def aretes(f, V, F, pas, tours=3):
    if etat.get("lu"): return V
    t = time.time(); V = a0(f, V, F, pas, tours)
    if "k" in etat: np.savez(etat["k"], V=V, F=F); print("   aretes %.1f s" % (time.time() - t))
    return V
fd.maille = maille; C._aretes = aretes
p = os.path.join(SRC, "construire_train.py"); __file__ = p; exec(compile(open(p, encoding="utf-8").read(), p, "exec"))
