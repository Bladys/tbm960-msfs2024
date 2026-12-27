from trace import *
f = sys.argv[1] if len(sys.argv) > 1 else "came_reelle.npz"; z = np.load(D + "pnp_came.npz"); L = [(a, V - [0, 29.97, 0], T, N, c) for a, V, T, N, c in charge(f, None)]; T_ = []
for n, k, cad in (("steer1_10", "pa", (0, 230, 950, 430)), ("steer1_11", "pb", (0, 230, 950, 430))):
    planche(n, L, z[k], "tmp.jpg", 2.0, cad, f=float(z["f"])); i = Image.open(D + "photo/tmp.jpg").copy(); w = (i.width - 20) // 3
    for j in range(3): T_.append(i.crop((j * (w + 10), 0, j * (w + 10) + w, i.height)))
W = Image.new("RGB", (T_[0].width, sum(i.height for i in T_) + 40), "white"); y = 0
for i in T_: W.paste(i, (0, y)); y += i.height + 6
W.save(D + "photo/s_came2.jpg", quality=86); print(W.size)
