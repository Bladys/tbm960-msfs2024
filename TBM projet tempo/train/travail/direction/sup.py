"""sup.py <calage> [k] : cale la camera d'une photo sur des points connus de la piece, puis superpose le modele du banc d'essai. Sortie : photo / modele / contours, empiles."""
from trace import *
X, Z_, Y0 = K.DIR_ARBRE["x"], K.DIR_ARBRE["z"], K.DIR_ARBRE["y"][0]; YL = K.DIR_LIAISON["y"]
def G(x, z, y): return (X + x, y, Z_ + z)
def V(x, z, y): return (-X + x, y, Z_ + z)
a2 = np.radians(90 + K.DIR_V2["angle"]); d2 = np.array([np.cos(a2), np.sin(a2)]); y2 = K.DIR_V2["y"]
CAL = {
 "steer3_00": dict(npz="bas.npz", noms=["DIR_LEVIER_BAS_G", "DIR_VISSERIE_BAS_G"], vue=(0, 1, 0), rou=range(0, 360, 45), cadre=(40, 190, 930, 490),
    pts=[(G(.74, -.75, Y0 + 1.28), (65.9, 235.9)), (G(.74, .75, Y0 + 1.28), (280.7, 236.7)), (G(-.74, -.75, Y0 + 1.28), (66.4, 444.1)), (G(-.74, .75, Y0 + 1.28), (280.7, 449.9)), (G(0, 0, Y0 + 1.28), (172.5, 339)), (G(0, 4.5, YL + .19), (799.9, 348.3)), (G(0, 5.2, YL + .1), (902.6, 349))]),
 "steer3_01": dict(npz="bas.npz", noms=["DIR_LEVIER_BAS_G", "DIR_VISSERIE_BAS_G"], vue=(0, -1, 0), rou=range(0, 360, 45), cadre=(50, 190, 930, 490),
    pts=[(G(-.74, -.75, Y0), (78.7, 260.9)), (G(-.74, .80, Y0), (249.6, 260.9)), (G(.74, -.75, Y0), (91, 457.1)), (G(.74, .80, Y0), (246.7, 450.5)), (G(0, 0, Y0), (201.5, 358)), (G(0, 4.5, YL - .19), (807.5, 377)), (G(0, 5.2, YL - .1), (895.2, 384))]),
}
def cale_photo(n):
    c = CAL[n]; P3, P2 = zip(*c["pts"]); q, e = cale(P3, P2, [depart(c["vue"], 8, r) + np.r_[0, 0, 0, 0, 0, 0] if False else decale(c["vue"], np.mean(P3, 0), 8, r) for r in c["rou"]]); return q, e
def decale(vue, m, dist, r):
    q = np.array(depart(vue, dist, r), float); q[3:6] -= Ro.from_rotvec(q[:3]).apply(m); return q
if __name__ == "__main__":
    n = sys.argv[1]; k = float(sys.argv[2]) if len(sys.argv) > 2 else 1.6; c = CAL[n]; q, e = cale_photo(n); np.savez(D + "pose_" + n + ".npz", q=q); print(n, "camera", np.round(centre(q), 2), "ecarts px", np.round(e, 1))
    if len(sys.argv) > 3: c = dict(c, cadre=tuple(float(v) for v in sys.argv[3].split(",")))
    planche(n, charge(c["npz"], c["noms"]), q, "tmp_%s.jpg" % n, k, c["cadre"]); i = Image.open(D + "photo/tmp_%s.jpg" % n).copy(); w = (i.width - 20) // 3; s = sys.argv[4] if len(sys.argv) > 4 else "s_%s.jpg" % n
    W = Image.new("RGB", (w, 3 * i.height + 12), "white")
    for j in range(3): W.paste(i.crop((j * (w + 10), 0, j * (w + 10) + w, i.height)), (0, j * (i.height + 6)))
    W.save(D + "photo/" + s, quality=88); print(W.size)
