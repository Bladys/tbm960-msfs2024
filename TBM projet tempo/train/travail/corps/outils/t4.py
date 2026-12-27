from trace import *
D = TR + "/travail/corps/ref/"; L = []
for nom in ("6prd11", "q49cpv", "3l95vt", "gar_jambe"):
    try: V = Vue(nom, 1.0)
    except Exception as e: print(nom, e); continue
    p = V.px([(0, 15, 0)])[0]; q = V.px([(1, 15, 0)])[0]; s = np.linalg.norm(q - p); print(nom, V.im.size, p, "px/in", s)
    e = 150 / s; V = Vue(nom, e)
    for y, r, c in ((14.2, 2.14, (0, 255, 60)), (14.7, 2.14, (255, 60, 255)), (16.6, 2.28, (0, 200, 255))): V.cercle(y, r, c)
    for y in (16.40, 17.92): V.cercle_x(-.3, y, 2.6, .14, (255, 0, 0))
    for s in (1, -1): b = [(s * x, y, 2.85) for x, y in ((1.75, 14.45), (1.98, 14.45), (1.98, 15.2), (1.75, 15.2), (1.75, 14.45))]; V.ligne(b, (0, 0, 255))
    c = V.px([(0, 15.2, 1)])[0]; x, y = max(0, c[0] - 480), max(0, c[1] - 480); im = V.im.crop((int(x), int(y), int(x) + 960, int(y) + 760)); L.append(im)
im = Image.new("RGB", (1928, 1528))
for i, q in enumerate(L): im.paste(q, ((i % 2) * 968, (i // 2) * 768))
im.save(D + "t_4.jpg", quality=90)
