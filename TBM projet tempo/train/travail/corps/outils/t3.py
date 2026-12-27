from trace import *
D = TR + "/travail/corps/ref/"
def fait(nom, e, b, f, traits=True, s=-1):
    V = Vue(nom, e)
    if traits:
        for y, c in ((14.2, (0, 255, 60)), (14.5, (255, 220, 0)), (14.8, (0, 200, 255))): V.cercle(y, 2.37, c)
        V.cercle(14.05, 1.47, (255, 0, 255)); V.cercle(16.4, 2.1, (255, 120, 0))
        for y, z in ((16.40, 2.60), (17.92, 2.60)): V.cercle_x(s * .8, y, z, .16, (255, 0, 0))
        for y, z in ((16.45, -2.55), (17.95, -2.55)): V.cercle_x(s * .6, y, z, .16, (255, 0, 0))
        V.cercle_x(s * 1.9, 13.25, 2.15, .3, (255, 0, 0)); V.cercle_x(-1.2, 14.55, 1.4 + 1.2, .12, (0, 0, 255))
    V.sauve(f, b)
b = (230, 270, 640, 520); fait("lksn93", 4.5, b, D + "u1.jpg"); fait("lksn93", 4.5, b, D + "u2.jpg", False)
b = (440, 100, 780, 420); fait("ydy4d3", 4, b, D + "u3.jpg", True, 1); fait("ydy4d3", 4, b, D + "u4.jpg", False)
L = [Image.open(D + "u%d.jpg" % i) for i in (1, 2, 3, 4)]; w = 960; L = [q.resize((w, int(q.height * w / q.width))) for q in L]; h1 = L[0].height; h2 = L[2].height
im = Image.new("RGB", (2 * w + 8, h1 + h2 + 8)); im.paste(L[0], (0, 0)); im.paste(L[1], (w + 8, 0)); im.paste(L[2], (0, h1 + 8)); im.paste(L[3], (w + 8, h1 + 8)); im.save(D + "t_deux.jpg", quality=90); print(im.size)
