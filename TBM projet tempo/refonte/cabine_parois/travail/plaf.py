# lignes du plafond sur les photos calees : modele actuel (rouge), cotes des faits (vert, bleu), panneau d'essai (jaune)
import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from superpose import *
ipl = lambda a, t: np.interp(a, [q[0] for q in t], [q[1] for q in t])
plan_c = lambda a: ipl(a, [(-262.5, 29.21), (-240, 30.02), (-222, 30.95), (-215, 31.19), (-190, 31.70), (-170, 32.25), (-158, 32.45), (-146, 32.30)])
P_CAB = [(0, 0), (.35, -.111), (.70, -.443), (.93, -.783), (.975, -.848), (.993, -.79), (1.0, -.555)]
XB = lambda a: ipl(a, [(-262, 8.0), (-231, 8.4), (-217, 9.0), (-184, 9.4), (-170, 9.4)])
def y_toit(x, a, d):
    x, a = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.asarray(a, float)); u = x.copy()
    for _ in range(6): P = np.asarray(S.toit(u, a, d)); u = u + x - P[:, 0]
    return np.asarray(S.toit(u, a, d))[:, 1]
box = {"04": (0, 0, 1000, 420), "05": (0, 0, 1000, 330), "07": (0, 0, 1000, 330), "06": (0, 0, 1000, 330), "02": (0, 0, 6720, 1800), "01": (0, 0, 4480, 3000), "03": (0, 0, 4480, 3000)}
for ph in sys.argv[3].split(","):
    n, cam, w = PHO[ph]; im = Image.open(P0 + "images/" + n).convert("RGB"); k0 = im.width / w; e = 2400 / im.width; im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS); brut = im.copy(); d = ImageDraw.Draw(im); k0 *= e
    def trace(P, coul, ep=2, ferme=False):
        uv, z = proj(cam, P); uv = uv * k0; q = [tuple(x) for x in uv]; q = q + q[:1] if ferme else q; zz = np.r_[z, z[:1]]
        for i in range(len(q) - 1):
            if zz[i] > 3 and zz[i + 1] > 3 and all(-3000 < v < 9000 for v in q[i] + q[i + 1]): d.line([q[i], q[i + 1]], fill=coul, width=ep)
    a = np.linspace(-240, -171, 60)
    for s in (-1, 1):
        trace(np.stack([s * XB(a), plan_c(a) - .848, a], 1), (255, 0, 0))                      # bord du panneau a la hauteur du modele
        trace(np.stack([s * XB(a), y_toit(XB(a), a, -2.6), a], 1), (0, 200, 255))              # garniture a l'aplomb du bord
        for x, y, aa, r in ((7.25, 32.1, -184.4, 1.93), (7.1, 30.9, -217.2, 1.93), (6.35, 29.9, -233, 1.575), (7.3, 32.7, -164.5, 2.0)):
            t = np.linspace(0, 2 * np.pi, 40); trace(np.stack([s * x + r * np.cos(t), y - s * r * np.cos(t) * s * .15, aa + r * np.sin(t)], 1), (0, 255, 0))
    x = np.linspace(-9.4, 9.4, 30); trace(np.stack([x, np.full(30, 31.9), np.full(30, -170.9)], 1), (0, 255, 0)); u = np.abs(x) / 9.4; trace(np.stack([x, plan_c(-170.9) + ipl(u, P_CAB), np.full(30, -170.9)], 1), (255, 0, 0))
    b = [int(v * k0) for v in box[ph]]; b[2], b[3] = min(b[2], im.width), min(b[3], im.height); o = Image.new("RGB", (b[2] - b[0], 2 * (b[3] - b[1]))); o.paste(brut.crop(b), (0, 0)); o.paste(im.crop(b), (0, b[3] - b[1])); f = os.path.join(sys.argv[2], "plaf%s.jpg" % ph); o.save(f, quality=93); print(f, o.size)
