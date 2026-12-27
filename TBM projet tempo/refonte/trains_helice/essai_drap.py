from outils_rendu import *
def lance_d(tri, K, L, H, drap):
    t = scene.ICI + "tmp_d_%d" % os.getpid(); open(t + ".tri", "wb").write(np.int32(len(tri)).tobytes() + tri.reshape(-1, 9).astype(np.float32).tobytes()); np.full(len(tri), drap, np.uint8).tofile(t + ".drap"); open(t + ".cam", "wb").write(np.int32(1).tobytes() + K.astype(np.float32).tobytes())
    p = subprocess.run([EXE, "image", t + ".tri", t + ".drap", t + ".im", t + ".cam", "%dx%d" % (L, H), "3", "0"], capture_output=True, text=True, encoding="cp850", creationflags=0x4000); X = np.fromfile(t + ".im", np.float32)
    for e in (".tri", ".drap", ".cam", ".im"):
        if os.path.exists(t + e): os.remove(t + e)
    return X.reshape(H, L, 4) if p.returncode == 0 else (p.returncode, p.stderr, p.stdout)
# deux carres : le premier vu de dos (z=1), le second vu de face (z=2) ; camera a l'origine, regarde +z
a = np.array([[(-1, -1, 1), (1, -1, 1), (1, 1, 1)], [(-1, -1, 1), (1, 1, 1), (-1, 1, 1)]], float); n = np.cross(a[0, 1] - a[0, 0], a[0, 2] - a[0, 0]); print("normale", n)      # +z : vue de dos
b = a[:, ::-1] + (0, 0, 1.); tri = np.concatenate([a, b]); K = camera((0, 0, 0), (0, 0, 1.), (1., 0, 0), .3)
for d in range(0, 9):
    X = lance_d(tri, K, 32, 24, d); print(d, X if isinstance(X, tuple) else (np.unique(X[..., 0]), X[12, 16]))
