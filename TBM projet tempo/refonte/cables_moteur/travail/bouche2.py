"""dessine sur les deux images un conduit parametre : bouche2.py <sortie.jpg>  (points lus dans C)"""
from base_cm import *
from proj import *
from PIL import Image, ImageDraw, ImageEnhance
V = lambda x, y, s: np.array([x, y, -3.85 - s], float)
def cercle(c, n, R, k=48):
    n = np.asarray(n, float); n = n / np.linalg.norm(n); u = np.cross(n, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); a = np.linspace(0, 2 * np.pi, k + 1); return c + R * (np.outer(np.cos(a), u) + np.outer(np.sin(a), v))
def planche(sortie, jeux, vues=(("906", (560, 1020, 860, 1290)), ("877", (140, 1090, 440, 1330))), z=4):
    I = []
    for v, b in vues:
        im = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/outils/video_moteur/v%s.png" % v).convert("RGB").crop(b); im = im.resize((im.width * z, im.height * z), Image.LANCZOS); im = ImageEnhance.Brightness(im).enhance(1.5); d = ImageDraw.Draw(im)
        for P, coul in jeux: q = np.array(png(v, P)); d.line([((x - b[0]) * z, (y - b[1]) * z) for x, y in q], fill=coul, width=2)
        I.append(im)
    S_ = Image.new("RGB", (sum(i.width for i in I) + 10, max(i.height for i in I)), "white"); x = 0
    for i in I: S_.paste(i, (x, 0)); x += i.width + 10
    S_.save(sortie, quality=90); print(sortie, S_.size)
if __name__ == "__main__":
    from formes import souple
    c = V(13.51, -4.76, 40.71); J = []
    for n, coul in (((-.05, .40, .91), (0, 255, 0)), ((-.1, .75, .65), (255, 255, 0)), ((-.35, .55, .75), (0, 255, 255)), ((.35, .55, .75), (255, 0, 255))): J.append((cercle(c, n, .72), coul))
    P = np.array(souple(PA.NAPPE, .3)); J.append((P[:40], (255, 128, 0)))
    planche(sys.argv[1], J)
