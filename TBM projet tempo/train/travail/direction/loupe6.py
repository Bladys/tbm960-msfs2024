"""loupe6.py <nom> <sortie> <npz> <k> x0,y0,x1,y1 [x0,y0,x1,y1 ...] : details d'une superposition deja calee (pose_<nom>.npz)."""
from sup6 import *
n, so, f, k = sys.argv[1:5]; k = float(k); c = CAL[n]; q = np.load(D + "pose_" + n + ".npz")["q"]; L = charge(f, c["noms"], c["repere"]); T = []
for a in sys.argv[5:]:
    planche(c["photo"], L, q, "tmp6.jpg", k, tuple(float(v) for v in a.split(","))); T.append(Image.open(D + "photo/tmp6.jpg").copy())
W = Image.new("RGB", (max(i.width for i in T), sum(i.height + 8 for i in T)), "white"); y = 0
for i in T: W.paste(i, (0, y)); y += i.height + 8
W.save(D + "photo/" + so, quality=90); print(W.size)
