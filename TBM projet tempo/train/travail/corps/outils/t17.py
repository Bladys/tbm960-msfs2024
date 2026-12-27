from trace import *
L = []
for n, sx, e in (("ydy4d3", 1, 8), ("lksn93", -1, 8), ("6prd11", 1, 3)):
    for tr in (0, 1):
        V = Vue(n, float(e)); c = V.px([(1.9, 15.6, -4.0)])[0] / e; s = np.linalg.norm(V.px([(1.9, 14, -4)])[0] - V.px([(1.9, 15, -4)])[0]) / e
        if tr:
            for x in (1.55, 2.4): V.cercle_x(x, K.GALET_T[1], K.GALET_T[2], .49)
            for _, y, z in K.BRAS_GALET_T: V.cercle_x(.66 * sx, y, z, .2, (255, 200, 0))
        q = 3.2 * s; b = (c[0] - q, c[1] - q, c[0] + q, c[1] + q); im = V.im.crop([int(a * e) for a in b]).resize((900, 900), Image.LANCZOS); L.append(im)
    print(n, "px/in", s)
im = Image.new("RGB", (1812, 2712))
for i, q in enumerate(L): im.paste(q, (i % 2 * 906, i // 2 * 906))
im.save(TR + "/travail/corps/ref/t_17.jpg", quality=90)
