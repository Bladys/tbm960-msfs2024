from trace import *
z = np.load(D + "pose_galet.npz"); L = [(a, V - [7.2, 31.30, -.75], T, N, c) for a, V, T, N, c in charge("galet.npz", ["DIR_LEVIER_GALET_G", "DIR_GALET_G", "DIR_VISSERIE_GALET_G"])]; T_ = []
for n, cad in (("steer2_00", (100, 180, 900, 620)), ("steer2_01", (60, 240, 860, 680))):
    planche(n, L, z[n], "tmp.jpg", 1.2, cad); i = Image.open(D + "photo/tmp.jpg").copy(); w = (i.width - 20) // 3; T_.append([i.crop((j * (w + 10), 0, j * (w + 10) + w, i.height)) for j in range(3)])
w, h = T_[0][0].size; W = Image.new("RGB", (2 * w + 10, 3 * h + 20), "white")
for a in range(2):
    for b in range(3): W.paste(T_[a][b], (a * (w + 10), b * (h + 10)))
W.save(D + "photo/s_galet.jpg", quality=88); print(W.size)
