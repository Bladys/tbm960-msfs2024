# Essai du lanceur de rayons sur des formes dont on connait la reponse.
import numpy as np, os, subprocess, scene as S
def cube(c, r, dedans=False, sans=()):
    T = []
    for k in range(3):
        for s in (-1, 1):
            if (k, s) in sans: continue
            a, b = (k + 1) % 3, (k + 2) % 3; q = np.zeros((4, 3)); q[:, k] = s; q[:, a] = (-1, 1, 1, -1); q[:, b] = (-1, -1, 1, 1)
            if (s < 0) ^ dedans: q = q[::-1]
            q = q * r + c; T += [q[[0, 1, 2]], q[[0, 2, 3]]]
    return np.array(T).reshape(-1, 9).astype(np.float32)
def fait(liste):
    s = S.Scene()
    for p, c in liste: s.P.append(p); s.F.append(np.full(len(p), c, np.uint8)); s.n += len(p)
    return S.fuite("essai", s, 256, 2048, 4)
z = np.zeros(3)
x = fait([(cube(z, .1), 4), (cube(z, 1), 4)]); print("petit cube enferme :", x[:12].sum(), "(attendu 0) ; grand cube :", x[12:, 0].min(), "(attendu 256)")
x = fait([(cube(z, .1), 4), (cube(z, 1, sans=((2, 1),)), 0)]); print("boite ouverte en haut, parois vues de dos transparentes : dessus", x[8:12, 0], "cotes", x[:8, 0], "dessous", x[6:8, 0], x[4:6, 0])
x = fait([(cube(z, .1), 4), (cube(z, 1, sans=((2, 1),)), 0), (cube(z, .99, True, sans=((2, 1),)), 4)]); print("boite a deux parois ouverte en haut : dessus", x[10:12, 0], "dessous", x[8:10])
# camera devant le cube : aire vue
c = np.float32([[0, 0, 5, 0, 0, -1, 1, 0, 0, .5]]); s = S.Scene(); s.P = [cube(z, 1)]; s.F = [np.full(12, 4, np.uint8)]; t, d = s.ecrit("cam"); f = os.path.join(S.TRAVAIL, "cam.bin"); open(f, "wb").write(np.int32(1).tobytes() + c.tobytes()); o = os.path.join(S.TRAVAIL, "cam.vu")
print(subprocess.run([os.path.join(S.ICI, "rayons.exe"), "vues", t, d, o, f, "400", "2"], capture_output=True, text=True, encoding="cp850").stdout); v = np.fromfile(o, np.int32); print("part vue du dessus : %.4f, attendu %.4f ; autres faces %d" % (v[10:12].sum() / 160000, (1 / (4 * .5)) ** 2, v[:10].sum()))
for q in (t, d, o, o + ".cam", f): os.remove(q)
