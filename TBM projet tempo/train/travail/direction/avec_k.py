"""Lance un outil commun (construire, collisions, voir) avec des cotes K changees EN MEMOIRE seulement, pour prouver une correction proposee, et avec des etats de collision supplementaires.
KMOD=amort,liaison,peigne blender ... --python avec_k.py -- <outil.py> <arguments de l'outil>"""
import sys, os
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"; sys.path.insert(0, W)
import cotes_train as K
M = [m for m in os.environ.get("KMOD", "").split(",") if m]
if "amort" in M: K.AMORT = dict(K.AMORT, fixe=(1.77, 30.66, 1.94), mobile=(-1.25, 31.01, .26))
if "bride" in M: K.Y_BRIDE = 28.85; K.AMORT = dict(K.AMORT, fixe=(1.77, 30.36, 1.94), mobile=(-1.25, 31.01, .26))
if "liaison" in M: K.DIR_LIAISON = dict(K.DIR_LIAISON, y=24.77)
for m in M:
    if m.startswith("liaison@"): K.DIR_LIAISON = dict(K.DIR_LIAISON, y=float(m[8:]))
if "v2" in M: K.DIR_V2 = dict(K.DIR_V2, bras=4.80, angle=118.3, y=27.27); K.BIELLE_DIR_AV = K.bout_v2()
a = sys.argv[sys.argv.index("--") + 1:]; f = os.path.join(W, a[0]); sys.argv = sys.argv[:sys.argv.index("--") + 1] + a[1:]; t = open(f, encoding="utf-8").read()
if a[0].startswith("collisions"):
    x = "E = dict(retrait=RETRAIT"; assert t.count(x) == 1
    t = t.replace(x, 'SOL = SOL + [("braquage %+d" % b, (1, 0, b, 0)) for b in (-24, -20, -16, -12, -8, -4, 4, 8, 12, 16, 20, 24)]; RETRAIT = RETRAIT + [("sortie %.3f" % k, (k, None, 0, 0)) for k in (.03, .01, .005)]\n' + x)
print("K change en memoire :", M or "rien"); exec(compile(t, f, "exec"), dict(__name__="__main__", __file__=f))
