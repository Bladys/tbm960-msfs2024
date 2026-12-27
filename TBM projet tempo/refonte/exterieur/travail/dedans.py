"""dedans.py : triangles du fuselage vus par des yeux places dans la cabine et au poste (portes fermees et ouvertes)"""
from fuite import *
def yeux(n, g):
    o = np.c_[g.uniform(-.38, .38, n), g.uniform(-.15, .62, n), g.uniform(-5.9, -2.95, n)]; a = g.normal(size=(n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; h = np.tile([0., 1, 0], (n, 1)); h[np.abs(a[:, 1]) > .98] = (0, 0, 1); r = np.cross(a, h); r /= np.linalg.norm(r, axis=1)[:, None]; return np.c_[o, a, r, g.uniform(.4, 1., n)].astype(np.float32)
V = 0
for nom, temps in (("ferme", FERME), ("ouvert", TOUT_OUVERT)):
    S = Scene(["FUSELAGE", "COCKPIT", "AILE_GAUCHE", "AILE_DROITE", "CAPOT"], temps, livree=None, q=64, saute=("GPU_CABLE",)); g2 = (S.C == 0); ids = np.flatnonzero(g2); f = np.array([p["deux"] for p in S.pieces], np.uint8)[S.M][g2]; t = W + "tmp_d_%d" % os.getpid(); tri = S.P[g2]; open(t + ".tri", "wb").write(np.int32(len(tri)).tobytes() + tri.reshape(-1, 9).astype(np.float32).tobytes()); f.tofile(t + ".drap"); K = yeux(500, np.random.default_rng(5)); open(t + ".cam", "wb").write(np.int32(len(K)).tobytes() + K.tobytes())
    place = file_attente.prend("rayon", 2, 600)
    try: r = subprocess.run([EXE, "vues", t + ".tri", t + ".drap", t + ".vu", t + ".cam", "320", "3"], capture_output=True, text=True, encoding="cp850", creationflags=0x4000); print(nom, r.stdout[-300:], r.stderr[-300:], flush=True); v = np.fromfile(t + ".vu", np.int32)
    finally:
        file_attente.rend(place)
        for e in (".tri", ".drap", ".cam", ".vu", ".vu.cam", ".vu.trou"):
            if os.path.exists(t + e): os.remove(t + e)
    k = np.zeros(len(S.M), np.int64); k[ids] = v; m = np.array([p["module"] == "FUSELAGE" for p in S.pieces])[S.M]; V = V + k[m]
np.save(W + "dedans.npy", V); print("fuselage :", len(V), "triangles, vus du dedans :", int((V > 0).sum()))
