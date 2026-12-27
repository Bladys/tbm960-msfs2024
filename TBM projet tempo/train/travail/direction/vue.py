"""vue.py <npz> <sortie> <noms,ou *> <direction x,y,z> <rotation> [largeur en pouces] [centre X,Y,Z] : vue libre du banc d'essai (repere T) ; plusieurs directions separees par ';'."""
from trace import *
def vue(L, d, rou, large, c, t=(900, 760), f=4000):
    q = np.array(depart(d, 1, rou), float); R = Ro.from_rotvec(q[:3]); dist = f * large / t[0]; q[3:6] = -R.apply(c) + np.array([0, 0, dist]); I, Z, A = rend(L, q, t=t, f=f); im = Image.fromarray(np.where((Z < 1e8)[..., None], I, 60).astype(np.uint8)); return aretes(im, A, Z, 1.0, eps=.05) if len(sys.argv) > 8 else im
if __name__ == "__main__":
    L = charge(sys.argv[1], None if sys.argv[3] == "*" else sys.argv[3].split(",")); P = np.concatenate([l[1] for l in L]); c = (P.min(0) + P.max(0)) / 2; e = float(np.linalg.norm(P.max(0) - P.min(0)))
    large = float(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6] != "-" else e * .95; c = np.array([float(v) for v in sys.argv[7].split(",")]) if len(sys.argv) > 7 and sys.argv[7] != "-" else c; R = sys.argv[5].split(";"); T = [vue(L, tuple(float(v) for v in d.split(",")), float(R[min(i, len(R) - 1)]), large, c) for i, d in enumerate(sys.argv[4].split(";"))]
    n = 2 if len(T) > 1 else 1; W = Image.new("RGB", (n * T[0].width + (n - 1) * 8, ((len(T) + n - 1) // n) * (T[0].height + 8) - 8), "white")
    for i, im in enumerate(T): W.paste(im, ((i % n) * (T[0].width + 8), (i // n) * (T[0].height + 8)))
    W.save(D + "photo/" + sys.argv[2], quality=90); print(W.size)
