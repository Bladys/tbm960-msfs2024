"""Distance entre des points releves sur les oreilles (steer1_10, steer1_11) et le modele aux cotes reelles : contour exterieur contre la silhouette, bord interieur des faces contre les aretes visibles."""
from trace import *
from scipy.ndimage import binary_erosion, distance_transform_edt
Z = np.load(D + "pnp_came.npz"); f, pa, pb = float(Z["f"]), Z["pa"], Z["pb"]; y0 = K.DIR_CAME["y"][0]; k = 4
L = [(n, V - np.array([0, y0, 0]), T, N, c) for n, V, T, N, c in charge("cr.npz", ["DIR_CAME"])]
S = {"steer1_10": (pa, dict(droite=[(12, 290), (17, 395), (33, 274.5)], gauche=[(880, 277), (901, 350), (906, 400)]), dict(droite=[(57, 290), (70, 330), (80, 358)], gauche=[(861, 300), (834, 358)])),
     "steer1_11": (pb, dict(gauche=[(61, 281), (40, 300), (41, 340), (45, 390)], droite=[(885, 277.5), (906, 350), (908, 340)]), dict(gauche=[(86, 310), (103, 358)], droite=[(862, 300), (847, 354)]))}
for ph, (q, E, I) in S.items():
    _, z, A = rend(L, q, k=k, f=f); m = z < 1e8; b = m & ~binary_erosion(m); d1 = distance_transform_edt(~b) / k
    im = aretes(Image.new("RGB", (m.shape[1], m.shape[0])), A, z, 1); d2 = distance_transform_edt(~(np.asarray(im).sum(2) > 60)) / k
    for nom, G, d in (("silhouette", E, d1), ("arete de face", I, d2)):
        for n, P in G.items():
            e = [d[int(round(v * k)), int(round(u * k))] for u, v in P]; print(ph, "oreille", n, nom, "ecarts px", np.round(e, 1), "max %.1f" % max(e))
