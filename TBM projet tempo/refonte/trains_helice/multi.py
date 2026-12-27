# -*- coding: utf-8 -*-
"""plusieurs cameras d'un coup, sur des triangles donnes : lance_multi(tri, [cameras], L, H) -> (n, H, L, 4) : numero de triangle, u, v, distance"""
from outils_rendu import *
def lance_multi(tri, Ks, L, H, fils="3"):
    t = scene.ICI + "tmp_m_%d" % os.getpid(); open(t + ".tri", "wb").write(np.int32(len(tri)).tobytes() + tri.reshape(-1, 9).astype(np.float32).tobytes()); np.zeros(len(tri), np.uint8).tofile(t + ".drap"); open(t + ".cam", "wb").write(np.int32(len(Ks)).tobytes() + np.array(Ks, np.float32).tobytes())
    place = file_attente.prend("rayon", 2, 300)
    try:
        p = subprocess.run([EXE, "image", t + ".tri", t + ".drap", t + ".im", t + ".cam", "%dx%d" % (L, H), fils, "0"], capture_output=True, text=True, encoding="cp850", creationflags=0x4000); assert p.returncode == 0, p.stderr + p.stdout; X = np.fromfile(t + ".im", np.float32)
    finally:
        file_attente.rend(place)
        for e in (".tri", ".drap", ".cam", ".im"):
            if os.path.exists(t + e): os.remove(t + e)
    return X.reshape(len(Ks), H, L, 4)
if __name__ == "__main__":
    import time
    S = charge(["TRAIN_GAUCHE"], FERME); tri = np.concatenate([s["V"] for s in S]); K = [regarde((3, -.5, -4), (2, -.8, -4), .5), regarde((1, -.5, -4), (2, -.8, -4), .5)]
    t = time.time(); X = lance_multi(tri, K, 320, 240); print(X.shape, time.time() - t, [(X[i, ..., 0] >= 0).mean() for i in (0, 1)])
    for i in (0, 1): Y = lance(tri, K[i], 320, 240, "t"); print(np.abs(Y - X[i]).max())
