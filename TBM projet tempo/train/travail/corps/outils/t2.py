from trace import *
def fait(nom, e, b, f):
    V = Vue(nom, e)
    for y, c in ((14.2, (0, 255, 60)), (14.5, (255, 220, 0)), (14.8, (0, 200, 255))): V.cercle(y, 2.37, c)
    V.cercle(14.05, 1.47, (255, 0, 255))
    for y, z in ((16.40, 2.60), (17.92, 2.60)): V.cercle_x(-.8 if nom != "ydy4d3" else .8, y, z, .16, (255, 0, 0))
    for y, z in ((16.45, -2.55), (17.95, -2.55)): V.cercle_x(-.6 if nom != "ydy4d3" else .6, y, z, .16, (255, 0, 0))
    V.ligne([(0, 10, 0), (0, 29, 0)], (0, 120, 255), 1); V.sauve(f, b); return V
D = TR + "/travail/corps/ref/"
fait("lksn93", 2.6, (330, 200, 900, 700), D + "t_lk.jpg"); fait("ydy4d3", 2.6, (200, 100, 900, 700), D + "t_yd.jpg"); fait("gar_jambe", 2.6, (380, 430, 900, 850), D + "t_ga.jpg")
L = [Image.open(D + n) for n in ("t_lk.jpg", "t_yd.jpg", "t_ga.jpg")]; h = 1000; L = [q.resize((int(q.width * h / q.height), h)) for q in L]; im = Image.new("RGB", (sum(q.width for q in L) + 16, h)); x = 0
for q in L: im.paste(q, (x, 0)); x += q.width + 8
im.save(D + "t_trois.jpg", quality=90); print(im.size)
