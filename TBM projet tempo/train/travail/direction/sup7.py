"""sup7.py : bout exterieur du levier en V vu de dessous (steer2_20) : photo | cotes reelles | superposition | cotes K vues par la meme camera."""
from trace import *
v = np.load(D + "leviers_bas6.npz")["v"]; YB0 = K.DIR_ARBRE["y"][0] + .15; k = float(sys.argv[1]) if len(sys.argv) > 1 else 4.0; T_ = []
for i, ph, cad in ((2, "steer2_20", (620, 330, 920, 520)), (3, "steer2_21", (0, 370, 320, 570))):
    for f in ("vr.npz", "vk.npz"):
        L = [(n, V - np.array([-K.DIR_ARBRE["x"], YB0, K.DIR_ARBRE["z"]]), T, N, c) for n, V, T, N, c in charge(f, None)]; planche(ph, L, v[6 * i:6 * i + 6], "tmp7.jpg", k, cad); T_.append(Image.open(D + "photo/tmp7.jpg").copy())
W = Image.new("RGB", (max(i.width for i in T_), sum(i.height for i in T_) + 30), "white"); y = 0
for i in T_: W.paste(i, (0, y)); y += i.height + 10
W = W.resize((1900, round(W.height * 1900 / W.width)), Image.LANCZOS); W.save(D + "photo/s7_v.jpg", quality=90); print(W.size)
