from trace import *
f = sys.argv[1] if len(sys.argv) > 1 else "came_reelle.npz"; L = [(a, V - [0, 30, 0], T, N, c) for a, V, T, N, c in charge(f, None)]; T_ = []
for n, cad in (("steer1_00", (15, 330, 150, 460)), ("steer1_00", (770, 260, 900, 330))):
    q = np.load(D + "pose_%s.npz" % n)["q"]; planche(n, L, q, "tmp.jpg", 5.0, cad); T_.append(Image.open(D + "photo/tmp.jpg").copy())
W = Image.new("RGB", (max(i.width for i in T_), sum(i.height for i in T_) + 10), "white"); y = 0
for i in T_: W.paste(i, (0, y)); y += i.height + 10
W.save(D + "photo/s_oreille.jpg", quality=88); print(W.size)
