"""Pose de steer2_10 (levier gauche vu de dessus) et de steer2_11 (levier droit vu de l'arriere) ; repere : axe du moyeu, niveau du dessus, x = +X, y haut, z avant."""
from pose import *
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/"
A = np.linspace(0, 2 * np.pi, 145)
def cercle3(c, r, y): return np.stack([c[0] + r * np.cos(A), np.full(len(A), y), c[1] + r * np.sin(A)], 1)
def ext(c, r, y, q, d):
    p = proj(cercle3(c, r, y), q); return (p @ np.asarray(d, float)).max()
G = (-3.64, .17); J = -.026; H = 1.88
def dist(p, a, b): a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); return (p[0] - a[0]) * -u[1] + (p[1] - a[1]) * u[0]
def res10(q):
    r = list(proj([0, 0, 0], q)[0] - [205.5, 338.5]) + [ext((0, 0), .317, 0, q, (1, 0)) - 250.5, -ext((0, 0), .317, 0, q, (-1, 0)) - 160, -ext((0, 0), .317, 0, q, (0, -1)) - 294, ext((0, 0), .317, 0, q, (0, 1)) - 384]
    r += [-ext(G, .375, J, q, (0, -1)) - 338, -ext(G, .375, J, q, (-1, 0)) - 681]
    for y in (J - .0, .6, 1.2, 1.7):
        r += [dist(silhouette(G, .375, y, q, -1)[1], (682, 395.8), (740.4, 539.6)), dist(silhouette(G, .375, y, q, 1)[1], (791.7, 354), (934, 543.8))]
    return np.array(r)
b = None
for ro in range(0, 360, 30):
    for inc in (0, .3):
        q0 = depart((-.2, 1, -inc), 7.7, ro); s = least_squares(res10, q0, loss="soft_l1", f_scale=2, max_nfev=300)
        if b is None or s.cost < b.cost: b = s
print("steer2_10 cout %.1f" % b.cost, "camera", np.round(centre(b.x), 2)); print(np.round(res10(b.x), 1).tolist()); q10 = b.x
def plan10(p, y):                                                            # pixel -> (x, z) au niveau y
    R = Ro.from_rotvec(q10[:3]).as_matrix(); d = R.T @ np.array([(p[0] - CX) / F, (p[1] - CY) / F, 1.0]); o = centre(q10); t = (y - o[1]) / d[1]; return o + t * d
a = np.arctan2(.17, 3.64) + np.arctan2(.30, 3.63); U = np.array([-np.cos(a), 0, np.sin(a)]); V_ = np.array([-np.sin(a), 0, -np.cos(a)]); uv = lambda p, y: tuple(np.round([plan10(p, y) @ U, plan10(p, y) @ V_], 3))
if __name__ == "__main__":
    print("dessus moyeu :", [uv(p, 0) for p in [(130, 270), (118, 308), (105, 350), (112, 365), (140, 390), (170, 410), (181, 415), (200, 421), (225, 422), (250, 420), (270, 405), (275, 395), (302, 368), (307, 350), (305, 330), (295, 300), (280, 281), (255, 262), (230, 250), (200, 249), (175, 252), (150, 258)]])
    print("fente :", uv((170, 410), 0), uv((185, 372), 0), uv((181, 415), 0), uv((195, 378), 0))
    print("bord avant du bras (niveau -.40) :", [uv(p, -.40) for p in [(300, 224.5), (360, 223), (420, 222), (480, 220.5), (520, 219.5), (560, 219.5), (600, 224), (640, 232), (680, 247), (700, 258), (740, 290), (760, 308), (780, 332), (793, 353)]])
    print("arete du dessus, avant (niveau -.175) :", [uv(p, -.175) for p in [(340, 244), (420, 243), (500, 240), (560, 239), (600, 243), (640, 252), (680, 268), (720, 297)]])
    print("bord arriere (niveau -.40 / -.175) :", [(uv(p, -.40), uv(p, -.175)) for p in [(330, 353), (360, 351), (420, 349), (480, 346.5), (540, 345), (580, 347), (600, 352), (620, 360), (640, 370), (660, 385), (680, 408)]])
    print("texte :", [uv(p, -.175) for p in [(358, 268), (490, 268), (574, 268), (614, 268), (366, 325), (458, 325)]], "hauteur", uv((400, 258), -.175), uv((400, 280), -.175))
    print("boulon (niveau -.37) : tete", uv((91, 322), -.37), "ecrou", uv((300, 400), -.37))
    np.savez(D + "pose_galet10.npz", q=q10)
    from trace import *
    L = [(a, V - [7.2, 31.30, -.75], T, N, c) for a, V, T, N, c in charge("galet.npz", ["DIR_LEVIER_GALET_G", "DIR_GALET_G", "DIR_VISSERIE_GALET_G"])]
    planche("steer2_10", L, q10, "s_galet10.jpg", 1.3, (60, 180, 950, 470)); planche("steer2_10", L, q10, "s_galet10b.jpg", 3.0, (70, 190, 400, 450))
    i = Image.open(D + "photo/s_galet10.jpg").copy(); w = (i.width - 20) // 3; W = Image.new("RGB", (w, 3 * i.height + 20), "white")
    for j in range(3): W.paste(i.crop((j * (w + 10), 0, j * (w + 10) + w, i.height)), (0, j * (i.height + 10)))
    W.save(D + "photo/s_galet10.jpg", quality=88); print(W.size)
