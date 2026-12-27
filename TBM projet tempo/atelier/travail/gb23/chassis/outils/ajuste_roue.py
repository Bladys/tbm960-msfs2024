# proportions de la roue arriere de la photo : cercles de meme axe (parallele a x) ajustes aux traits releves, sous la camera calee ; rayon de la jante rapporte a celui du pneu
import json, numpy as np; from PIL import Image; from scipy.optimize import least_squares
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; c = json.load(open(W + "travail/gb23/carrosserie/camera_photo.json")); R, t = np.array(c["R"]), np.array(c["t"]); P = np.asarray(Image.open(W + "gb23/refs/photo_gb23.png").convert("RGB")).astype(int)
bl = P.min(2) > 225; bas = []
for x in range(330, 632, 6):
    y = 1000
    if bl[y, x]: 
        y = 960
    while y < 1140 and not bl[y, x]: y += 1
    if 965 < y < 1100: bas.append((x, y - .5))
gau = []
for y in range(880, 960, 6):
    x = 400
    while x > 250 and not bl[y, x]: x -= 1
    gau.append((x + .5, y))
print("bas", bas[::6], "gauche", gau[::4])
loin = [(540, 757), (556, 771), (580, 789), (600, 805), (616, 829), (628, 849), (638, 869), (644, 885), (648, 905)]
r1 = [(400, 779), (420, 777), (444, 778), (480, 781), (500, 788), (520, 798), (540, 809), (560, 823), (578, 838), (588, 853), (598, 873)]
r2 = [(420, 799), (450, 797), (480, 800), (500, 806), (520, 818), (540, 831), (556, 843), (570, 858), (580, 873), (400, 937), (408, 953), (424, 967), (440, 983), (460, 995), (480, 1003), (490, 1005)]
r3 = [(372, 957), (386, 969), (400, 977), (414, 988), (432, 999), (460, 1010), (480, 1016)]
def proj(X): X = X @ R.T + t; return np.stack([c["f"] * X[:, 0] / X[:, 2] + c["cx"], c["f"] * X[:, 1] / X[:, 2] + c["cy"]], 1)
g = np.linspace(0, 2 * np.pi, 720, endpoint=False)
def dist(p, x, h, a, r): q = proj(np.stack([np.full(720, x), h + r * np.cos(g), a + r * np.sin(g)], 1)); d = np.linalg.norm(np.asarray(p, float)[:, None] - q[None], axis=2); return d.min(1)
for XN in (-284.0, -294.0, -304.0):
    def f(v): h, a, Rp, l, z1, q1, z2, q2 = v; return np.r_[dist(bas, XN, h, a, Rp), dist(loin, XN + l, h, a, Rp), dist(r1, XN + z1, h, a, q1), dist(r2, XN + z2, h, a, q2), .02 * (h - Rp), .05 * z1, .05 * (z2 - 5)]
    s = least_squares(f, [155, -270, 155, 50, 0, 145, 5, 115]); h, a, Rp, l, z1, q1, z2, q2 = s.x; e = f(s.x); n = np.cumsum([len(bas), len(loin), len(r1), len(r2)])
    print("face exterieure x %.0f : centre h %.1f a %.1f ; pneu R %.1f largeur %.1f ; trait 1 a %.1f mm de la face, r/R %.3f ; trait 2 a %.1f mm, r/R %.3f  (r ramene a 148 : %.1f et %.1f) ; ecarts moyens px %s" % (XN, h, a, Rp, l, z1, q1 / Rp, z2, q2 / Rp, 148 * q1 / Rp, 148 * q2 / Rp, [round(float(np.abs(k).mean()), 2) for k in np.split(e, n)[:4]]))
print("--- axe de la roue libre (carrossage, pincement), traits pres de la face exterieure")
def cercle(o, n, r):
    n = n / np.linalg.norm(n); u = np.cross(n, [0, 1.0, 0]); u /= np.linalg.norm(u); w = np.cross(n, u); return o + r * (np.cos(g)[:, None] * u + np.sin(g)[:, None] * w)
def dist2(p, o, n, r): q = proj(cercle(o, n, r)); return np.linalg.norm(np.asarray(p, float)[:, None] - q[None], axis=2).min(1)
XN = -294.0
for haut, bas_r2 in ((r2[:9], r2[9:]), (r2[:9], r3)):
    def f(v):
        h, a, Rp, l, cb, pc, z1, q1, z2, q2 = v; n = np.array([1.0, cb, pc]); n /= np.linalg.norm(n); o = np.array([XN, h, a]); return np.r_[dist2(bas, o, n, Rp), dist2(loin, o + l * n, n, Rp), dist2(r1, o + z1 * n, n, q1), dist2(haut + bas_r2, o + z2 * n, n, q2), .05 * (h - Rp), 20 * cb, 20 * pc]
    s = least_squares(f, [160, -284, 160, 60, 0, 0, 3, 140, 6, 118], bounds=([100, -340, 120, 30, -.5, -.5, -5, 60, -5, 60], [220, -220, 200, 90, .5, .5, 15, 170, 25, 170])); h, a, Rp, l, cb, pc, z1, q1, z2, q2 = s.x; e = f(s.x); n = np.cumsum([len(bas), len(loin), len(r1), len(haut) + len(bas_r2)])
    print("centre h %.1f a %.1f ; R %.1f largeur %.1f ; carrossage %.1f deg pincement %.1f deg ; trait 1 prof. %.1f r/R %.3f (%.1f) ; trait 2 prof. %.1f r/R %.3f (%.1f) ; ecarts px %s" % (h, a, Rp, l, np.degrees(np.arctan(cb)), np.degrees(np.arctan(pc)), z1, q1 / Rp, 148 * q1 / Rp, z2, q2 / Rp, 148 * q2 / Rp, [round(float(np.abs(k).mean()), 2) for k in np.split(e, n)[:4]]))
