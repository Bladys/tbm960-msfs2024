import time; from ras import *
t = time.time(); f = M("TBM960_FUSELAGE_LOD0.gltf"); mo = M("TBM960_MOTEUR_LOD0.gltf"); c = M("TBM960_CAPOT_LOD0.gltf"); ps = mo.pieces() + c.pieces() + f.pieces()
import glob, os
try: tr = M([os.path.basename(x) for x in glob.glob(D + "*TRAIN*LOD0.gltf")][0]); ps += tr.pieces()
except Exception as e: print("train", e)
rendu(ps, (10, -52, -30), (0, -8, -56), 62, 1200, 900, "r6_dessous.png", "cache", up=(0, 0, 1)); print(time.time() - t)
