from trace import *
D = TR + "/travail/corps/ref/"
V = Vue("28kemb", 3.0)
for y, c in ((23.825, (0, 255, 60)), (24.175, (0, 255, 60)), (24.15, (255, 0, 255)), (24.45, (255, 0, 255))): V.cercle(y, 1.865, c)
V.cercle_x(-1.55, 21.95, 2.55, .49, (255, 0, 0)); V.cercle_x(-2.90, 21.95, 2.55, 1.25, (0, 0, 255)); V.cercle_x(-1.50, 21.95, 2.55, 1.25, (0, 200, 255))
V.sauve(D + "v1.jpg", (170, 420, 640, 800))
V = Vue("28kemb", 3.0); V.sauve(D + "v2.jpg", (30, 420, 500, 800))
L = [Image.open(D + "v%d.jpg" % i) for i in (1, 2)]; im = Image.new("RGB", (L[0].width + L[1].width + 8, L[0].height)); im.paste(L[0], (0, 0)); im.paste(L[1], (L[0].width + 8, 0)); im.save(D + "t_9.jpg", quality=90); print(im.size)
