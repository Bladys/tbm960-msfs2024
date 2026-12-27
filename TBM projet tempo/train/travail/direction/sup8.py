"""sup8.py <npz> <k> : oreilles de la came sur les vues de derriere (steer1_10) et de face (steer1_11)."""
from trace import *
f0 = sys.argv[1]; k = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0; so = sys.argv[3] if len(sys.argv) > 3 else "s8.jpg"
Z = np.load(D + "pnp_came.npz"); f, pa, pb = float(Z["f"]), Z["pa"], Z["pb"]; y0 = K.DIR_CAME["y"][0]; T_ = []
for ph, q, cad in (("steer1_10", pa, (0, 255, 130, 415)), ("steer1_10", pa, (805, 255, 935, 415)), ("steer1_11", pb, (25, 260, 155, 420)), ("steer1_11", pb, (800, 260, 930, 420))):
    L = [(n, V - np.array([0, y0, 0]), T, N, c) for n, V, T, N, c in charge(f0, None)]; planche(ph, L, q, "tmp8.jpg", k, cad, f=f); T_.append(Image.open(D + "photo/tmp8.jpg").copy())
W = Image.new("RGB", (2 * T_[0].width + 20, 2 * T_[0].height + 20), "white")
for i, t in enumerate(T_): W.paste(t, ((i % 2) * (t.width + 20), (i // 2) * (t.height + 20)))
s = 1950 / W.width; W = W.resize((1950, round(W.height * s)), Image.LANCZOS); W.save(D + "photo/" + so, quality=90); print(W.size)
