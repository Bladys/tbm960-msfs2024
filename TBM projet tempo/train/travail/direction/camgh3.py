"""camera de gar_haut recalee sur le haut de la jambe ; projette le reste du mecanisme et le trace sur la photo eclaircie, pour les deux jeux de cotes."""
from camgh2 import *
from PIL import Image, ImageDraw
s = least_squares(lambda q: np.r_[((pj(P, *cam(q)) - M) * w[:, None]).ravel() / 3, q[6] / .1], np.zeros(7), x_scale=[.05] * 3 + [1] * 3 + [.1]); montre(s.x); R, t, f = cam(s.x); np.savez(D_ + "cam_gh.npz", R=R, t=t, f=f) if (D_ := "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/") else 0
def cyl(a, b, r, n=24):
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.linalg.norm(b - a); e = np.cross(u, [0, 0, 1.0]); e = e / np.linalg.norm(e) if np.linalg.norm(e) > 1e-3 else np.array([1.0, 0, 0]); g = np.cross(u, e); return np.array([[T(*(p + r * (math.cos(x) * e + math.sin(x) * g))) for x in np.linspace(0, 2 * math.pi, n)] for p in (a, b)])
ph = Image.open(TR + Q["fichier"]).convert("RGB"); a = np.asarray(ph, float) / 255; ph = Image.fromarray((np.clip(a * 1.6, 0, 1) ** .5 * 255).astype(np.uint8)); L = []
for nom, y1, v2 in (("K", 25.55, (4.35, 120.0, 26.10)), ("piece", 24.77, (4.80, 118.3, 27.27))):
    im = ph.resize((ph.width * 2, ph.height * 2), Image.BICUBIC); d = ImageDraw.Draw(im)
    def trace(c, col):
        u = pj(c.reshape(-1, 3), R, t, f).reshape(c.shape[0], -1, 2) * 2
        for q in u: d.line([tuple(x) for x in q], fill=col, width=2)
        for i in (0, 6, 12, 18): d.line([tuple(u[0][i]), tuple(u[1][i])], fill=col, width=1)
    trace(cyl((7.2, y1, 3.75), (-7.2, y1, 3.75), .31), (0, 255, 60)); trace(cyl((7.2, y1 - .3, 3.75), (7.2, y1 + .3, 3.75), .72), (0, 255, 255)); trace(cyl((-7.2, y1 - .3, 3.75), (-7.2, y1 + .3, 3.75), .72), (0, 255, 255))
    for x in (7.2, -7.2): trace(cyl((x, 25.05, -.75), (x, 31.45, -.75), .31), (255, 255, 0)); trace(cyl((x, 25.2, -.75), (x, 26.16, -.75), .74), (255, 160, 0))
    b, g, y2 = v2; g = math.radians(g); trace(cyl((-7.2 - b * math.sin(g), y2 - .2, -.75 + b * math.cos(g)), (-7.2 - b * math.sin(g), y2 + .2, -.75 + b * math.cos(g)), .74), (255, 80, 255)); trace(cyl((0, 27.3, 1.75), (5.95, 27.3, 1.75), 1.0), (120, 120, 255)); trace(cyl((0, 27.3, 1.75), (-5.95, 27.3, 1.75), 1.0), (120, 120, 255))
    L.append(im.crop((250, 0, 2344, 760)))
W = Image.new("RGB", (L[0].width, 2 * L[0].height + 8)); W.paste(L[0], (0, 0)); W.paste(L[1], (0, L[0].height + 8)); W.save(D_ + "vues/gh_barre.jpg", quality=88); print(W.size)
