from trace import *
D = TR + "/travail/corps/ref/"
V = Vue("6prd11", 2.4); print(V.v, V.k)
b = (150, 150, 985, 640); im = V.im.crop([int(q * V.e) for q in b]); d = ImageDraw.Draw(im)
for x in range(b[0], b[2], 25):
    d.line([((x - b[0]) * V.e, 0), ((x - b[0]) * V.e, im.height)], fill=(0, 170, 200) if x % 100 else (255, 0, 255), width=1)
    if x % 50 == 0: d.text(((x - b[0]) * V.e + 2, 2), str(x), fill=(255, 0, 0))
for y in range(b[1], b[3], 25):
    d.line([(0, (y - b[1]) * V.e), (im.width, (y - b[1]) * V.e)], fill=(0, 170, 200) if y % 100 else (255, 0, 255), width=1)
    if y % 50 == 0: d.text((2, (y - b[1]) * V.e + 2), str(y), fill=(255, 0, 0))
im.save(D + "t_6.jpg", quality=92); print(im.size)
